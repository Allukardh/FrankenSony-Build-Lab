#!/usr/bin/env python3
"""Second RealView boot: isolated TAP link, independent host mDNS and RTSP."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

OUT = Path("out/legacy-wire")
OUT.mkdir(parents=True, exist_ok=True)
CONSOLE = OUT / "guest-console.txt"
KERNEL = "/tmp/frank-linux-2635/arch/arm/boot/zImage"
INITRD = "/tmp/frank-legacy-wire-initramfs.cpio.gz"
PEER = "diagnostics/offline/legacy_wire_peer.py"

def ip(*args):
    return subprocess.check_output(["ip", *args], text=True)

def wait_for(proc, markers, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        log = CONSOLE.read_text(errors="replace")
        assert not any(x in log for x in ("FRANK_LEGACY_RUNTIME_FAIL=", "FRANK_LEGACY_GUEST_PROBE_FAIL=",
                                         "Kernel panic", "Internal error:", "Unable to handle kernel", "Oops:")), log[-4000:]
        lines = log.splitlines()
        if all(m in lines for m in markers):
            return lines
        if proc.poll() is not None:
            raise RuntimeError("guest exited before required markers")
        time.sleep(0.1)
    raise RuntimeError("guest markers missing: " + repr([m for m in markers if m not in lines]))

def quit_qmp(path):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(5)
        sock.connect(path)
        with sock.makefile("rwb") as stream:
            assert "QMP" in json.loads(stream.readline())
            for name in ("qmp_capabilities", "quit"):
                stream.write(json.dumps({"execute": name}).encode() + b"\n")
                stream.flush()
                while True:
                    line = stream.readline()
                    assert line, name
                    reply = json.loads(line)
                    if "return" in reply:
                        break
                    assert "error" not in reply, reply

assert os.geteuid() == 0
assert {x["ifname"] for x in json.loads(ip("-j", "link", "show"))} == {"lo"}, "not an isolated namespace"
ip("link", "set", "lo", "up")
ip("tuntap", "add", "dev", "franktap0", "mode", "tap")
ip("addr", "add", "192.0.2.2/24", "dev", "franktap0")
ip("link", "set", "franktap0", "up")
assert {x["ifname"] for x in json.loads(ip("-j", "link", "show"))} == {"lo", "franktap0"}
assert not ip("route", "show", "default").strip()
(OUT / "host-interfaces.txt").write_text(ip("-br", "addr"))
(OUT / "host-routes.txt").write_text(ip("route", "show"))

with tempfile.TemporaryDirectory(prefix="frank-wire-") as temp:
    qmp = str(Path(temp) / "qmp.sock")
    with CONSOLE.open("wb") as console:
        proc = subprocess.Popen(["qemu-system-arm", "-M", "realview-eb-mpcore", "-smp", "1",
            "-m", "256M", "-display", "none", "-serial", "stdio", "-monitor", "none",
            "-qmp", f"unix:{qmp},server=on,wait=off",
            "-nic", "tap,model=smc91c111,ifname=franktap0,script=no,downscript=no,mac=52:54:00:12:34:56",
            "-no-reboot", "-kernel", KERNEL, "-initrd", INITRD,
            "-append", "console=ttyAMA0 earlyprintk rdinit=/init panic=1"],
            stdin=subprocess.DEVNULL, stdout=console, stderr=subprocess.STDOUT)
        try:
            wait_for(proc, ["LEGACY_WIRE_READY"], 45)
            env = dict(os.environ)
            for key in ("DBUS_SYSTEM_BUS_ADDRESS", "DBUS_SESSION_BUS_ADDRESS"):
                env.pop(key, None)
            with (OUT / "peer-wire.txt").open("wb") as out:
                subprocess.run([sys.executable, PEER], env=env, stdout=out,
                               stderr=subprocess.STDOUT, timeout=40, check=True)
            peer_log = (OUT / "peer-wire.txt").read_text()
            print(peer_log, end="")
            assert "PASS: independent IPv4 multicast DNS resolution from peer" in peer_log.splitlines()
            assert "PASS: peer RTSP OPTIONS to discovered receiver" in peer_log.splitlines()
            assert "PASS: external peer completed legacy wire probe" in peer_log.splitlines()
            version = Path("out/shairport-version.txt").read_text().strip()
            required = ["Memory: 256MB = 256MB total",
                        "GUEST_KERNEL=2.6.35-frank-lab MACHINE=armv6l",
                        "PASS: representative libc operations on current emulated environment",
                        "PROBE_WAIT_STATUS=0", version, "RECEIVER_VERSION_WAIT_STATUS=0",
                        "FRANK_LEGACY_RECEIVER_VERSION_PASS",
                        "PASS: legacy native D-Bus and Avahi reply",
                        "PASS: legacy native RTSP OPTIONS", "LEGACY_WIRE_READY",
                        "PASS: legacy external peer acknowledged; receiver alive; zero PCM",
                        "LEGACY_RUNTIME_PCM_BYTES=0", "FRANK_LEGACY_RUNTIME_PASS",
                        "LEGACY_RUNTIME_WAIT_STATUS=0", "FRANK_LEGACY_GUEST_PROBE_PASS",
                        "Restarting system.", "Reboot failed -- System halted"]
            lines = wait_for(proc, required, 30)
            assert any(line.startswith("INTERFACE eth0 ") and line.endswith("address=192.0.2.1") for line in lines)
            positions = [lines.index(x) for x in required[6:]]
            assert positions == sorted(positions) and len(set(positions)) == len(positions)
            quit_qmp(qmp)
            assert proc.wait(timeout=10) == 0
            print("PASS: independent native legacy wire discovery and RTSP; zero PCM; controlled guest exit")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)
