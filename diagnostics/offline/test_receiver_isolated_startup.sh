#!/usr/bin/env bash
set -euxo pipefail
: "${GITHUB_WORKSPACE:?}"
OUT="$GITHUB_WORKSPACE/out"
DISC=/tmp/frank-discovery-sysroot
RECEIVER=/tmp/frank-shairport-integrated/shairport-sync
# Fail closed: never run against the host network or host D-Bus.
test "$(id -u)" = 0
test "$(readlink /proc/self/ns/net)" != "$(readlink /proc/1/ns/net)"
test "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)"
test -x "$RECEIVER"
LAB="$(mktemp -d /tmp/frank-runtime.XXXXXX)"
pids=()
mounts=()
capture_receiver_crash() {
    local core replay_pid
    local -a cores
    shopt -s nullglob
    cores=("$LAB"/qemu_*.core)
    shopt -u nullglob
    if (( ${#cores[@]} > 0 )); then
        for core in "${cores[@]}"; do
            timeout 20 gdb-multiarch -nx -batch -iex 'set auto-load off' \
                -ex 'set pagination off' -ex 'info threads' \
                -ex 'thread apply all bt' -ex 'info registers' \
                -ex 'x/12i $pc-16' -ex 'info symbol $pc' \
                "$RECEIVER" "$core" >>"$OUT/runtime-crash-backtrace.txt" 2>&1
        done
    else
        # If qemu did not leave a guest core, make a bounded diagnostic
        # replay of the same executable/config with its private GDB stub.
        # This is not a replacement acceptance test.
        if (( ${#pids[@]} == 3 )) && ! kill -0 "${pids[2]}" 2>/dev/null &&
            kill -0 "${pids[0]}" && kill -0 "${pids[1]}"; then
            (
                cd "$LAB"
                ulimit -c 0
                exec qemu-arm -cpu arm1136 -g 23456 "$RECEIVER" -c "$LAB/shairport.conf" -v
            ) >"$LAB/replay-pcm.bin" 2>"$OUT/runtime-crash-replay.log" &
            replay_pid=$!
            pids+=("$replay_pid")
            sleep 0.3
            timeout 20 gdb-multiarch -nx -batch -iex 'set auto-load off' \
                -ex 'set pagination off' -ex 'set architecture arm' \
                -ex 'target remote 127.0.0.1:23456' \
                -ex 'handle SIGPIPE nostop noprint pass' -ex 'continue' \
                -ex 'info threads' -ex 'thread apply all bt' \
                -ex 'info registers' -ex 'x/12i $pc-16' -ex 'info symbol $pc' \
                "$RECEIVER" >"$OUT/runtime-crash-backtrace.txt" 2>&1
            kill "$replay_pid" 2>/dev/null || true
            wait "$replay_pid" 2>/dev/null || true
        fi
    fi
    if test -f "$OUT/runtime-crash-backtrace.txt"; then
        tail -n 120 "$OUT/runtime-crash-backtrace.txt"
    fi
}
cleanup() {
    local rc=$? i
    if (( rc != 0 )); then
        # Diagnostics cannot mask the original failing acceptance result.
        set +e
        capture_receiver_crash
        for log in runtime-dbus.log runtime-avahi.log runtime-avahi-dbus.txt runtime-shairport.log runtime-browse-errors.txt runtime-avahi-restart.log runtime-avahi-restart-dbus.txt runtime-reconnect-browse-errors.txt; do
            if test -f "$OUT/$log"; then echo "=== $log ==="; tail -n 80 "$OUT/$log"; fi
        done
    fi
    for ((i=${#pids[@]}-1; i>=0; i--)); do kill "${pids[i]}" 2>/dev/null || true; done
    for ((i=${#pids[@]}-1; i>=0; i--)); do wait "${pids[i]}" 2>/dev/null || true; done
    for ((i=${#mounts[@]}-1; i>=0; i--)); do umount "${mounts[i]}"; done
    rm -rf "$LAB"
    return "$rc"
}
trap cleanup EXIT
export HOME="$LAB" XDG_RUNTIME_DIR="$LAB" FRANK_LAB_DIR="$LAB"
export DBUS_SYSTEM_BUS_ADDRESS="unix:path=$LAB/bus.sock"
unset DBUS_SESSION_BUS_ADDRESS
# Avahi make_runtime_dir() resolves AVAHI_USER/GROUP even with
# --no-drop-root. Supply laboratory identities in private bind mounts,
# never edit the runner's account files or include them in artifacts.
cp /etc/passwd "$LAB/passwd"
cp /etc/group "$LAB/group"
if ! grep -q '^avahi:' "$LAB/group"; then
    gid=29999
    while awk -F: -v n="$gid" '$3 == n {found=1} END {exit !found}' "$LAB/group"; do gid=$((gid-1)); done
    printf 'avahi:x:%s:\n' "$gid" >>"$LAB/group"
fi
gid="$(awk -F: '$1 == "avahi" {print $3}' "$LAB/group")"
if ! grep -q '^avahi:' "$LAB/passwd"; then
    uid=29999
    while awk -F: -v n="$uid" '$3 == n {found=1} END {exit !found}' "$LAB/passwd"; do uid=$((uid-1)); done
    printf 'avahi:x:%s:%s:Avahi lab account:/nonexistent:/usr/sbin/nologin\n' "$uid" "$gid" >>"$LAB/passwd"
fi
mount --bind "$LAB/passwd" /etc/passwd
mounts+=(/etc/passwd)
mount --bind "$LAB/group" /etc/group
mounts+=(/etc/group)
getent passwd avahi >/dev/null
getent group avahi >/dev/null
echo 'PASS: private Avahi account lookup prerequisites' | tee "$OUT/runtime-account-prereq.txt"
# Both ends of the veth are inside this private namespace. No uplink.
ip link set lo up
ip link add franklab0 type veth peer name frankpeer0
ip addr add 192.0.2.1/24 dev franklab0
ip link set frankpeer0 up
ip link set franklab0 up
ip -br addr | tee "$OUT/runtime-interfaces.txt"
ip route | tee "$OUT/runtime-routes.txt"
if ip route show default | grep -q .; then exit 1; fi
cat >"$LAB/bus.conf" <<EOF
<busconfig>
  <type>system</type>
  <listen>$DBUS_SYSTEM_BUS_ADDRESS</listen>
  <auth>EXTERNAL</auth>
  <policy user="root">
    <allow own="*"/>
    <allow send_destination="*"/>
    <allow receive_sender="*"/>
  </policy>
</busconfig>
EOF
qemu-arm -cpu arm1136 "$DISC/bin/dbus-daemon" --nofork --config-file="$LAB/bus.conf" >"$OUT/runtime-dbus.log" 2>&1 &
pids+=("$!")
for i in $(seq 1 100); do
    kill -0 "${pids[0]}"
    if test -S "$LAB/bus.sock"; then break; fi
    sleep 0.1
done
test -S "$LAB/bus.sock"
cat >"$LAB/avahi.conf" <<'EOF'
[server]
host-name=frank-lab
use-ipv4=yes
use-ipv6=no
allow-interfaces=franklab0
enable-dbus=yes
[wide-area]
enable-wide-area=no
[publish]
publish-hinfo=no
publish-workstation=no
[reflector]
enable-reflector=no
EOF
# Explicitly laboratory-only policy: private namespace, no external LAN,
# no privilege drop/chroot/resource-limit qualification in this test.
mkdir -p "$DISC/run/avahi-daemon"
# ENABLE_CHROOT is off in the qualified Avahi build; its upstream
# option parser registers --no-chroot only when ENABLE_CHROOT is on.
grep -Eq 'Enable chroot\(\):[[:space:]]+no' "$OUT/avahi-configure.txt"
qemu-arm -cpu arm1136 "$DISC/sbin/avahi-daemon" --no-drop-root --no-rlimits -f "$LAB/avahi.conf" >"$OUT/runtime-avahi.log" 2>&1 &
pids+=("$!")
for i in $(seq 1 100); do
    for pid in "${pids[@]}"; do kill -0 "$pid" || exit 1; done
    if timeout 2 qemu-arm -cpu arm1136 "$DISC/bin/dbus-send" --system --print-reply --dest=org.freedesktop.Avahi / org.freedesktop.Avahi.Server.GetVersionString >"$OUT/runtime-avahi-dbus.txt" 2>&1; then break; fi
    sleep 0.1
done
grep -F 'avahi 0.9-rc5' "$OUT/runtime-avahi-dbus.txt"
cat >"$LAB/shairport.conf" <<'EOF'
general = {
    name = "Frank-Lab";
    output_backend = "stdout";
    mdns_backend = "avahi";
    interface = "franklab0";
    address = "192.0.2.1";
    port = 5000;
    alac_decoder = "ffmpeg";
    interpolation = "vernier";
};
metadata = {
    pipe_name = "${FRANK_LAB_DIR}/metadata";
};
sessioncontrol = {
    allow_session_interruption = "no";
    session_timeout = 60;
    active_state_timeout = 10.0;
};
EOF
# Retain guest cores only inside LAB; publish text diagnostics, not memory dumps.
(
    cd "$LAB"
    ulimit -c unlimited
    exec qemu-arm -cpu arm1136 -strace "$RECEIVER" -c "$LAB/shairport.conf" -v
) >"$LAB/runtime-pcm.bin" 2>"$OUT/runtime-shairport.log" &
pids+=("$!")
# Observe the actual RTSP endpoint, not just a process existence check.
probe_options() {
python3 - <<'PY'
import socket, time
deadline = time.monotonic() + 30
while True:
    try:
        s = socket.create_connection(("192.0.2.1", 5000), timeout=2)
        break
    except OSError:
        if time.monotonic() >= deadline:
            raise
        time.sleep(0.2)
with s:
    s.settimeout(5)
    s.sendall(b"OPTIONS * RTSP/1.0\r\nCSeq: 1\r\n\r\n")
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = s.recv(4096)
        if not chunk:
            raise RuntimeError("incomplete RTSP response")
        data += chunk
        if len(data) > 65536:
            raise RuntimeError("oversized response")
    header = data.split(b"\r\n\r\n", 1)[0].decode("ascii")
    print(header)
    lines = header.split("\r\n")
    assert lines[0] == "RTSP/1.0 200 OK", lines[0]
    fields = dict((k.lower(), v.strip()) for k, v in (line.split(":", 1) for line in lines[1:]))
    assert fields["cseq"] == "1"
    assert {"ANNOUNCE", "SETUP", "RECORD"} <= set(x.strip() for x in fields["public"].split(","))
print("PASS: Classic RTSP OPTIONS")
PY
}
probe_options | tee "$OUT/runtime-rtsp.txt"
# Browse and resolve via the private Avahi client/daemon. This proves
# local registration, not discovery by an independent peer over the wire.
for i in $(seq 1 12); do
    for pid in "${pids[@]}"; do kill -0 "$pid" || exit 1; done
    timeout 10 qemu-arm -cpu arm1136 "$DISC/bin/avahi-browse" -r -t -p _raop._tcp >"$OUT/runtime-browse.txt" 2>"$OUT/runtime-browse-errors.txt"
    if grep -Eq '^=;franklab0;IPv4;[^;]*\\064Frank-Lab;_raop\._tcp;local;[^;]+;192\.0\.2\.1;5000;' "$OUT/runtime-browse.txt"; then break; fi
    sleep 1
done
cat "$OUT/runtime-browse.txt"
grep -Eq '^=;franklab0;IPv4;[^;]*\\064Frank-Lab;_raop\._tcp;local;[^;]+;192\.0\.2\.1;5000;' "$OUT/runtime-browse.txt"
for pid in "${pids[@]}"; do kill -0 "$pid" || exit 1; done
wc -c <"$LAB/runtime-pcm.bin" | tee "$OUT/runtime-pcm-size.txt"
test ! -s "$LAB/runtime-pcm.bin"
echo 'PASS: isolated ARMv6 Classic registration and RTSP OPTIONS; zero PCM' | tee "$OUT/runtime-result.txt"
# Independent regression: stop only the private Avahi daemon while keeping
# the receiver and D-Bus alive. Direct RTSP must remain usable, then the
# same receiver process must publish again after Avahi restarts.
receiver_pid="${pids[2]}"
kill "${pids[1]}"
wait "${pids[1]}" || true
pids[1]=""
for i in $(seq 1 100); do
    kill -0 "$receiver_pid" "${pids[0]}"
    if timeout 2 qemu-arm -cpu arm1136 "$DISC/bin/dbus-send" --system --print-reply \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner \
        string:org.freedesktop.Avahi >"$OUT/runtime-reconnect-bus-down.txt" 2>&1 &&
        grep -q 'boolean false' "$OUT/runtime-reconnect-bus-down.txt" &&
        grep -Fq 'avahi client disconnected -- reconnection attempted.' "$OUT/runtime-shairport.log"; then
        break
    fi
    sleep 0.1
done
grep -q 'boolean false' "$OUT/runtime-reconnect-bus-down.txt"
grep -Fq 'avahi client disconnected -- reconnection attempted.' "$OUT/runtime-shairport.log"
kill -0 "$receiver_pid"
before="$(grep -Fc 'deferring primary TXT update until entry group exists.' "$OUT/runtime-shairport.log" || true)"
probe_options | tee "$OUT/runtime-reconnect-rtsp-while-down.txt"
for i in $(seq 1 100); do
    kill -0 "$receiver_pid"
    after="$(grep -Fc 'deferring primary TXT update until entry group exists.' "$OUT/runtime-shairport.log" || true)"
    if (( after > before )); then break; fi
    sleep 0.1
done
test "$after" -gt "$before"
printf 'TXT deferral count before=%s after=%s\n' "$before" "$after" | tee "$OUT/runtime-reconnect-deferral.txt"
qemu-arm -cpu arm1136 "$DISC/sbin/avahi-daemon" --no-drop-root --no-rlimits -f "$LAB/avahi.conf" >"$OUT/runtime-avahi-restart.log" 2>&1 &
pids[1]="$!"
for i in $(seq 1 100); do
    for pid in "${pids[@]}"; do kill -0 "$pid" || exit 1; done
    if timeout 2 qemu-arm -cpu arm1136 "$DISC/bin/dbus-send" --system --print-reply --dest=org.freedesktop.Avahi / org.freedesktop.Avahi.Server.GetVersionString >"$OUT/runtime-avahi-restart-dbus.txt" 2>&1; then break; fi
    sleep 0.1
done
grep -F 'avahi 0.9-rc5' "$OUT/runtime-avahi-restart-dbus.txt"
for i in $(seq 1 12); do
    for pid in "${pids[@]}"; do kill -0 "$pid" || exit 1; done
    if timeout 10 qemu-arm -cpu arm1136 "$DISC/bin/avahi-browse" -r -t -p _raop._tcp >"$OUT/runtime-reconnect-browse.txt" 2>"$OUT/runtime-reconnect-browse-errors.txt" &&
        grep -Eq '^=;franklab0;IPv4;[^;]*\\064Frank-Lab;_raop\._tcp;local;[^;]+;192\.0\.2\.1;5000;' "$OUT/runtime-reconnect-browse.txt"; then break; fi
    sleep 1
done
cat "$OUT/runtime-reconnect-browse.txt"
grep -Eq '^=;franklab0;IPv4;[^;]*\\064Frank-Lab;_raop\._tcp;local;[^;]+;192\.0\.2\.1;5000;' "$OUT/runtime-reconnect-browse.txt"
probe_options | tee "$OUT/runtime-reconnect-rtsp-after-restart.txt"
test "$receiver_pid" = "${pids[2]}"
for pid in "${pids[@]}"; do kill -0 "$pid" || exit 1; done
wc -c <"$LAB/runtime-pcm.bin" | tee "$OUT/runtime-reconnect-pcm-size.txt"
test ! -s "$LAB/runtime-pcm.bin"
echo 'PASS: same ARMv6 receiver survives Avahi outage and republishes; zero PCM' | tee "$OUT/runtime-reconnect-result.txt"
rm "$LAB/runtime-pcm.bin"
