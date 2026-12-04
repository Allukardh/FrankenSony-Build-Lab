#!/usr/bin/env bash
set -euxo pipefail
: "${GITHUB_WORKSPACE:?}"
OUT="$GITHUB_WORKSPACE/out"
CORE=/tmp/frank-core-sysroot
DISC=/tmp/frank-discovery-sysroot
FF=/tmp/frank-ffmpeg-armv6
export CC=/tmp/frank-discovery-cc CXX=/tmp/frank-discovery-cxx
export AR="$(command -v llvm-ar)" RANLIB="$(command -v llvm-ranlib)"
export PKG_CONFIG=/tmp/frank-static-pkg-config
export PKG_CONFIG_LIBDIR="$CORE/lib/pkgconfig:$DISC/lib/pkgconfig:$FF/lib/pkgconfig"
unset PKG_CONFIG_PATH
export CPPFLAGS="-I$CORE/include -I$DISC/include -I$FF/include"
export CFLAGS="-O2"
export LDFLAGS="-static -L$CORE/lib -L$DISC/lib -L$FF/lib"
# The upstream AC_CHECK_LIB probes assume shared-library dependency
# propagation. Supply the real static dependencies, not cache answers.
export LIBS="-lmbedtls -lmbedx509 -ltfpsacrypto $("$PKG_CONFIG" --libs avahi-client) -pthread -lm"
for lib in popt libconfig libdaemon avahi-client dbus-1 expat libavcodec libavformat libavutil libswresample; do
    printf '%s: ' "$lib"
    "$PKG_CONFIG" --modversion "$lib"
done | tee "$OUT/integrated-pkg-versions.txt"
"$PKG_CONFIG" --cflags --libs avahi-client libavcodec libavformat libavutil libswresample >"$OUT/integrated-pkg-flags.txt"
git init /tmp/frank-shairport-integrated
cd /tmp/frank-shairport-integrated
git remote add origin https://github.com/mikebrady/shairport-sync.git
git fetch --depth 1 origin refs/tags/5.6.3:refs/tags/5.6.3
git checkout --detach refs/tags/5.6.3
test "$(git rev-parse HEAD)" = 7ce90d89529dd760488f20592a7cbff626672f6c
git rev-parse HEAD >"$OUT/shairport-source-commit.txt"
# CI #9 proved a NULL entry group dereference on an early Classic RTSP
# connection. Cache the latest TXT records even before group creation;
# register_service() consumes those lists under the same Avahi poll lock.
python3 - <<'PY'
from pathlib import Path
p = Path("mdns/mdns_avahi.c")
s = p.read_text()
for name, regtype, records, label in (
    ("service_name", "config.regtype", "text_record_string_list", "primary"),
    ("ap2_service_name", "config.regtype2", "ap2_text_record_string_list", "secondary"),
):
    old = (
        "      err = avahi_entry_group_update_service_txt_strlst(\n"
        f"          group, selected_interface, AVAHI_PROTO_UNSPEC, 0, {name}, {regtype}, NULL,\n"
        f"          {records});\n"
        "      if (err != 0)\n"
        "        debug(1,\n"
        f'              "avahi_entry_group_update_service_txt_strlst error \\"%s\\" updating {label} txt "\n'
        '              "records.",\n'
        "              avahi_strerror(err));\n"
    )
    assert s.count(old) == 1, f"unexpected upstream {label} preimage"
    new = (
        "      if (group != NULL) {\n"
        + "".join("  " + line for line in old.splitlines(keepends=True))
        + "      } else {\n"
        + f'        debug(1, "avahi: deferring {label} TXT update until entry group exists.");\n'
        + "      }\n"
    )
    s = s.replace(old, new, 1)
p.write_text(s)
PY
git diff --check
test "$(git diff --name-only)" = mdns/mdns_avahi.c
git diff -- mdns/mdns_avahi.c | tee "$OUT/shairport-avahi-null-group.patch"
autoreconf -fi 2>&1 | tee "$OUT/shairport-autoreconf.txt"
./configure --host=arm-linux-musleabi --build="$(gcc -dumpmachine)" --with-os=linux --with-ssl=mbedtls --with-ffmpeg --with-avahi --with-stdout --with-metadata --with-libdaemon --without-airplay-2 --without-tinysvcmdns --without-hammerton --without-apple-alac --without-alsa --without-pulseaudio --without-pipewire --without-create-user-group --without-configfiles 2>&1 | tee "$OUT/shairport-configure.txt"
cp config.h "$OUT/shairport-config.h"
for flag in CONFIG_FFMPEG CONFIG_AVAHI CONFIG_MBEDTLS CONFIG_STDOUT; do
    grep -Fx "#define $flag 1" config.h
done
if grep -Eq '^#define CONFIG_(AIRPLAY_2|TINYSVCMDNS|HAMMERTON|APPLE_ALAC) 1' config.h; then exit 1; fi
make -j2 V=1 2>&1 | tee "$OUT/shairport-build.txt"
git diff --check
test "$(git diff --name-only -- '*.c' '*.h' configure.ac Makefile.am)" = mdns/mdns_avahi.c
git diff -- mdns/mdns_avahi.c | cmp - "$OUT/shairport-avahi-null-group.patch"
llvm-readelf -h -A -l -d shairport-sync | tee "$OUT/shairport-arm-elf.txt"
grep -Eq 'Class:[[:space:]]+ELF32' "$OUT/shairport-arm-elf.txt"
grep -F 'Description: ARM v6' "$OUT/shairport-arm-elf.txt"
if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/shairport-arm-elf.txt"; then exit 1; fi
sha256sum shairport-sync >"$OUT/shairport-binary.sha256"
wc -c shairport-sync >"$OUT/shairport-binary-size.txt"
# Version-only execution: no daemon, advertisement, network or PCM.
timeout 30 qemu-arm -cpu arm1136 ./shairport-sync --version | tee "$OUT/shairport-version.txt"
grep -Eq '^5\.6\.3-' "$OUT/shairport-version.txt"
echo 'PASS: integrated static ARMv6 Shairport Classic version probe'
