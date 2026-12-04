#!/usr/bin/env bash
set -euxo pipefail
: "${PREFIX:?}" "${GITHUB_WORKSPACE:?}"
OUT="$GITHUB_WORKSPACE/out"
mkdir -p "$OUT" "$PREFIX"
CC=/tmp/frank-discovery-cc
CXX=/tmp/frank-discovery-cxx
AR="$(command -v llvm-ar)"
RANLIB="$(command -v llvm-ranlib)"
test -x "$AR"
test -x "$RANLIB"
cat >"$CC" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
case "$0" in
    *-cxx) driver=c++; ext=cc ;;
    *) driver=cc; ext=c ;;
esac
args=("$@")
preprocess=no
stdin_index=-1
for i in "${!args[@]}"; do
    case "${args[$i]}" in
        -E) preprocess=yes ;;
        -) stdin_index=$i ;;
    esac
done
# Meson 1.3.2 probes using -E -dM -. Materialize stdin to a named
# source, preserving actual input and all other arguments.
if test "$preprocess" = yes && test "$stdin_index" -ge 0; then
    tmp="$(mktemp --suffix=".$ext")"
    trap 'rm -f "$tmp"' EXIT
    cat >"$tmp"
    args[$stdin_index]="$tmp"
    zig "$driver" -target arm-linux-musleabi -mcpu=arm1136jf_s -marm -mfloat-abi=soft "${args[@]}"
else
    exec zig "$driver" -target arm-linux-musleabi -mcpu=arm1136jf_s -marm -mfloat-abi=soft "${args[@]}"
fi
EOF
cp "$CC" "$CXX"
chmod +x "$CC" "$CXX"
bash -n "$CC"
for compiler in "$CC" "$CXX"; do
    name="$(basename "$compiler")"
    # Same invocation as Meson's Clang detector, with a sentinel to
    # prove stdin is actually passed through, not fabricated output.
    printf '#define FRANK_STDIN_PROBE 563\n' | "$compiler" -E -dM - >"$OUT/$name-stdin-macros.txt"
    grep -Fx '#define FRANK_STDIN_PROBE 563' "$OUT/$name-stdin-macros.txt"
    grep -Fx '#define __ARM_ARCH 6' "$OUT/$name-stdin-macros.txt"
    if grep -q '^#define __ARM_PCS_VFP ' "$OUT/$name-stdin-macros.txt"; then exit 1; fi
done
# Ordinary cross-compile and execution must still work.
printf 'int main(void) { return 0; }\n' >/tmp/frank-discovery-smoke.c
"$CC" -static /tmp/frank-discovery-smoke.c -o /tmp/frank-discovery-smoke
timeout 30 qemu-arm -cpu arm1136 /tmp/frank-discovery-smoke
# Meson 1.12.1 can request thin archives for uninstalled static libraries.
# Use ordinary self-contained archives for this Zig cross-build.
cat >/tmp/frank-meson-ar <<EOF
#!/bin/sh
case "\$1" in
    csrDT) shift; set -- csrD "\$@" ;;
    csrT) shift; set -- csr "\$@" ;;
esac
exec "$AR" "\$@"
EOF
chmod +x /tmp/frank-meson-ar
export PKG_CONFIG_LIBDIR="$PREFIX/lib/pkgconfig"
unset PKG_CONFIG_PATH
git init /tmp/frank-expat-src
git -C /tmp/frank-expat-src remote add origin https://github.com/libexpat/libexpat.git
git -C /tmp/frank-expat-src fetch --depth 1 origin refs/tags/R_2_11_0:refs/tags/R_2_11_0
git -C /tmp/frank-expat-src checkout --detach refs/tags/R_2_11_0
test "$(git -C /tmp/frank-expat-src rev-parse HEAD)" = bbdb35e85b68284cb20ad8876c56e9b80175babb
git -C /tmp/frank-expat-src rev-parse HEAD >"$OUT/expat-source.txt"
cmake -S /tmp/frank-expat-src/expat -B /tmp/frank-expat-build -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=arm -DCMAKE_C_COMPILER="$CC" -DCMAKE_CXX_COMPILER="$CXX" -DCMAKE_AR:FILEPATH="$AR" -DCMAKE_RANLIB:FILEPATH="$RANLIB" -DCMAKE_INSTALL_PREFIX="$PREFIX" -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_BUILD_TYPE=Release -DEXPAT_SHARED_LIBS=OFF -DEXPAT_BUILD_TOOLS=OFF -DEXPAT_BUILD_EXAMPLES=OFF -DEXPAT_BUILD_TESTS=OFF -DEXPAT_BUILD_DOCS=OFF -DEXPAT_BUILD_PKGCONFIG=ON 2>&1 | tee "$OUT/expat-configure.txt"
cmake --build /tmp/frank-expat-build -j2 --verbose 2>&1 | tee "$OUT/expat-build.txt"
cmake --install /tmp/frank-expat-build
test -f "$PREFIX/lib/libexpat.a"
pkg-config --modversion expat | tee "$OUT/expat-version.txt"
grep -Fx 2.11.0 "$OUT/expat-version.txt"
curl --fail --show-error --silent --location --retry 3 --max-time 180 https://dbus.freedesktop.org/releases/dbus/dbus-1.16.4.tar.xz -o /tmp/dbus-1.16.4.tar.xz
echo 'd08b05526c2cb7966a5fb79210d6112b1aca3d135f315c1b302e14b4b0297dac  /tmp/dbus-1.16.4.tar.xz' | sha256sum -c -
sha256sum /tmp/dbus-1.16.4.tar.xz >"$OUT/dbus-source.sha256"
tar -xJf /tmp/dbus-1.16.4.tar.xz -C /tmp
cp /tmp/dbus-1.16.4/meson_options.txt "$OUT/dbus-meson-options.txt"
# Record actual pinned-release options in CI log before configuration.
cat "$OUT/dbus-meson-options.txt"
cat >/tmp/frank-discovery-cross.ini <<EOF
[binaries]
c = '$CC'
cpp = '$CXX'
ar = '/tmp/frank-meson-ar'
strip = '/usr/bin/llvm-strip'
pkg-config = '/usr/bin/pkg-config'

[host_machine]
system = 'linux'
cpu_family = 'arm'
cpu = 'arm1136jf-s'
endian = 'little'

[properties]
needs_exe_wrapper = true
pkg_config_libdir = '$PREFIX/lib/pkgconfig'

[built-in options]
c_link_args = ['-static']
cpp_link_args = ['-static']
EOF
# Verify the actual Meson/Zig linker, including an internal static archive,
# before configuring D-Bus. No synthetic version strings or fake probes.
mkdir -p /tmp/frank-meson-smoke-src
cat >/tmp/frank-meson-smoke-src/meson.build <<'EOF'
project('frank-meson-smoke', 'c')
lib = static_library('probe', 'probe.c', install: false)
executable('probe-run', 'main.c', link_with: lib)
EOF
printf 'int probe(void) { return 563; }\n' >/tmp/frank-meson-smoke-src/probe.c
printf 'int probe(void); int main(void) { return probe() != 563; }\n' >/tmp/frank-meson-smoke-src/main.c
meson setup /tmp/frank-meson-smoke-build /tmp/frank-meson-smoke-src --cross-file /tmp/frank-discovery-cross.ini 2>&1 | tee "$OUT/meson-smoke-configure.txt"
meson compile -C /tmp/frank-meson-smoke-build -v 2>&1 | tee "$OUT/meson-smoke-build.txt"
llvm-readelf -h -A -l -d /tmp/frank-meson-smoke-build/probe-run >"$OUT/meson-smoke-elf.txt"
grep -F 'Description: ARM v6' "$OUT/meson-smoke-elf.txt"
if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/meson-smoke-elf.txt"; then exit 1; fi
timeout 30 qemu-arm -cpu arm1136 /tmp/frank-meson-smoke-build/probe-run
echo 'PASS: Meson static library and executable under ARM1136'
meson setup /tmp/frank-dbus-build /tmp/dbus-1.16.4 --cross-file /tmp/frank-discovery-cross.ini --prefix="$PREFIX" --libdir=lib --buildtype=release --default-library=static --wrap-mode=nofallback --auto-features=disabled -Dmessage_bus=true -Dtools=true -Dintrusive_tests=false -Dmodular_tests=disabled -Dsystemd=disabled -Dx11_autolaunch=disabled 2>&1 | tee "$OUT/dbus-configure.txt"
meson compile -C /tmp/frank-dbus-build -j2 -v 2>&1 | tee "$OUT/dbus-build.txt"
meson install -C /tmp/frank-dbus-build --no-rebuild
test -f "$PREFIX/lib/libdbus-1.a"
pkg-config --modversion dbus-1 | tee "$OUT/dbus-version.txt"
grep -Fx 1.16.4 "$OUT/dbus-version.txt"
for bin in dbus-daemon dbus-send; do
    test -x "$PREFIX/bin/$bin"
    llvm-readelf -h -A -l -d "$PREFIX/bin/$bin" | tee "$OUT/$bin-elf.txt"
    grep -Eq 'Class:[[:space:]]+ELF32' "$OUT/$bin-elf.txt"
    grep -F 'Description: ARM v6' "$OUT/$bin-elf.txt"
    if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/$bin-elf.txt"; then exit 1; fi
done
sha256sum "$PREFIX/bin/dbus-daemon" "$PREFIX/bin/dbus-send" "$PREFIX/lib/libdbus-1.a" "$PREFIX/lib/libexpat.a" >"$OUT/discovery-hashes.txt"
qemu-arm -cpu arm1136 "$PREFIX/bin/dbus-daemon" --version | tee "$OUT/dbus-daemon-version.txt"
# Private same-user laboratory bus, not host or Sony system bus.
LAB="$(mktemp -d /tmp/frank-bus.XXXXXX)"
pid=''
cleanup() {
    if test -n "$pid"; then kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; fi
    rm -rf "$LAB"
}
trap cleanup EXIT
cat >"$LAB/bus.conf" <<EOF
<busconfig>
  <type>session</type>
  <listen>unix:path=$LAB/bus.sock</listen>
  <auth>EXTERNAL</auth>
  <policy user="$(id -un)">
    <allow send_destination="org.freedesktop.DBus"/>
    <allow receive_sender="org.freedesktop.DBus"/>
  </policy>
</busconfig>
EOF
qemu-arm -cpu arm1136 "$PREFIX/bin/dbus-daemon" --nofork --config-file="$LAB/bus.conf" >"$OUT/private-bus.log" 2>&1 &
pid=$!
for i in $(seq 1 100); do
    kill -0 "$pid"
    if test -S "$LAB/bus.sock"; then break; fi
    sleep 0.1
done
test -S "$LAB/bus.sock"
timeout 20 qemu-arm -cpu arm1136 "$PREFIX/bin/dbus-send" --bus="unix:path=$LAB/bus.sock" --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListNames | tee "$OUT/private-bus-reply.txt"
grep -F 'string "org.freedesktop.DBus"' "$OUT/private-bus-reply.txt"
echo 'PASS: isolated ARMv6 D-Bus method roundtrip'
