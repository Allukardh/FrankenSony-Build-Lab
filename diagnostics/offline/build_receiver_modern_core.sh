#!/usr/bin/env bash
set -euxo pipefail
: "${PREFIX:?}" "${GITHUB_WORKSPACE:?}"
OUT="$GITHUB_WORKSPACE/out"
mkdir -p "$OUT" "$PREFIX"
export CC=/tmp/frank-core-cc CXX=/tmp/frank-core-cxx AR=llvm-ar RANLIB=llvm-ranlib
export CFLAGS="-O2" CXXFLAGS="-O2"
export PKG_CONFIG_LIBDIR="$PREFIX/lib/pkgconfig"
unset PKG_CONFIG_PATH
cat >"$CC" <<'EOF'
#!/bin/sh
exec zig cc -target arm-linux-musleabi -mcpu=arm1136jf_s -marm -mfloat-abi=soft "$@"
EOF
cat >"$CXX" <<'EOF'
#!/bin/sh
exec zig c++ -target arm-linux-musleabi -mcpu=arm1136jf_s -marm -mfloat-abi=soft "$@"
EOF
chmod +x "$CC" "$CXX"
fetch_tag() {
    local url=$1 tag=$2 sha=$3 dest=$4
    git init "$dest"
    git -C "$dest" remote add origin "$url"
    git -C "$dest" fetch --depth 1 origin "refs/tags/$tag:refs/tags/$tag"
    git -C "$dest" checkout --detach "refs/tags/$tag"
    test "$(git -C "$dest" rev-parse HEAD)" = "$sha"
    printf '%s %s %s\n' "$url" "$tag" "$sha" >>"$OUT/source-pins.txt"
}
fetch_tag https://github.com/rpm-software-management/popt.git popt-1.19-release 916e61045d268f7e37ade5ec047eb77e8299e6ad /tmp/frank-core-popt
(
    cd /tmp/frank-core-popt
    ./autogen.sh
    ./configure --host=arm-linux-musleabi --prefix="$PREFIX" --disable-shared --enable-static --disable-nls
    make -j2
    make install
) 2>&1 | tee "$OUT/popt-build.txt"
fetch_tag https://github.com/hyperrealm/libconfig.git v1.8.3 a211339ea575bb1253e3e24eee47089249f6bda1 /tmp/frank-core-config
(
    cd /tmp/frank-core-config
    autoreconf -fi
    ./configure --host=arm-linux-musleabi --prefix="$PREFIX" --disable-shared --enable-static --disable-cxx
    make -j2
    make install
) 2>&1 | tee "$OUT/libconfig-build.txt"
fetch_tag https://github.com/Mbed-TLS/mbedtls.git mbedtls-4.3.0 eafb4a72592addfd5ba1326caad2f3e9adef49ad /tmp/frank-core-tls
(
    cd /tmp/frank-core-tls
    git submodule update --init --recursive --depth 1
    git submodule status --recursive | tee "$OUT/mbedtls-submodules.txt"
    test "$(git -C framework rev-parse HEAD)" = ced31491c5ec907a6be533512f19dc1779230ac1
    test "$(git -C tf-psa-crypto rev-parse HEAD)" = 1161f3fc92b07e4d9f88a80ea735891de20308a7
    python3 - <<'PY'
from pathlib import Path
p = Path("tf-psa-crypto/include/psa/crypto_config.h")
s = p.read_text()
old = '//#define MBEDTLS_PLATFORM_DEV_RANDOM "/dev/random"'
new = '#define MBEDTLS_PLATFORM_DEV_RANDOM "/dev/urandom"'
assert s.count(old) == 1, "unexpected entropy configuration preimage"
p.write_text(s.replace(old, new, 1))
PY
    git -C tf-psa-crypto diff -- include/psa/crypto_config.h >"$OUT/mbedtls-entropy.diff"
    python3 -m venv /tmp/frank-tls-venv
    /tmp/frank-tls-venv/bin/pip install -r scripts/basic.requirements.txt
    export PATH="/tmp/frank-tls-venv/bin:$PATH"
    python3 framework/scripts/make_generated_files.py
    # CMake FILEPATH cache entries must name actual executable paths.
    AR_ABS="$(command -v "$AR")"
    RANLIB_ABS="$(command -v "$RANLIB")"
    test -x "$AR_ABS"
    test -x "$RANLIB_ABS"
    printf '%s\n' "$AR_ABS" "$RANLIB_ABS" | tee "$OUT/cmake-archive-tools.txt"
    printf 'int frank_archive_probe(void) { return 0; }\n' > /tmp/frank-archive-probe.c
    "$CC" -c /tmp/frank-archive-probe.c -o /tmp/frank-archive-probe.o
    "$AR_ABS" cr /tmp/frank-archive-probe.a /tmp/frank-archive-probe.o
    "$RANLIB_ABS" /tmp/frank-archive-probe.a
    "$AR_ABS" t /tmp/frank-archive-probe.a | tee "$OUT/archive-probe.txt"
    grep -Fx frank-archive-probe.o "$OUT/archive-probe.txt"
    cmake -S . -B /tmp/frank-tls-build -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=arm -DCMAKE_C_COMPILER="$CC" -DCMAKE_CXX_COMPILER="$CXX" -DCMAKE_AR:FILEPATH="$AR_ABS" -DCMAKE_RANLIB:FILEPATH="$RANLIB_ABS" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$PREFIX" -DCMAKE_INSTALL_LIBDIR=lib -DENABLE_TESTING=OFF -DENABLE_PROGRAMS=OFF -DUSE_STATIC_MBEDTLS_LIBRARY=ON -DUSE_SHARED_MBEDTLS_LIBRARY=OFF
    grep -E '^CMAKE_(AR|RANLIB):FILEPATH=' /tmp/frank-tls-build/CMakeCache.txt | tee "$OUT/cmake-archive-cache.txt"
    cmake --build /tmp/frank-tls-build -j2 --verbose
    cmake --install /tmp/frank-tls-build
    test -f "$PREFIX/lib/libtfpsacrypto.a"
    strings "$PREFIX/lib/libtfpsacrypto.a" >"$OUT/tfpsacrypto-strings.txt"
    grep -Fx '/dev/urandom' "$OUT/tfpsacrypto-strings.txt"
    if grep -Fx '/dev/random' "$OUT/tfpsacrypto-strings.txt"; then exit 1; fi
) 2>&1 | tee "$OUT/mbedtls-build.txt"
"$CC" -O2 -Wall -Wextra -static -I"$PREFIX/include" "$GITHUB_WORKSPACE/diagnostics/offline/receiver_core_modern_probe.c" -L"$PREFIX/lib" -lpopt -lconfig -lmbedtls -lmbedx509 -ltfpsacrypto -pthread -lm -o /tmp/frank-modern-core-probe
llvm-readelf -h -A -l -d /tmp/frank-modern-core-probe | tee "$OUT/core-probe-elf.txt"
grep -Eq 'Class:[[:space:]]+ELF32' "$OUT/core-probe-elf.txt"
grep -F 'Description: ARM v6' "$OUT/core-probe-elf.txt"
if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/core-probe-elf.txt"; then exit 1; fi
sha256sum /tmp/frank-modern-core-probe "$PREFIX"/lib/*.a >"$OUT/core-binary-hashes.txt"
timeout 60 qemu-arm -cpu arm1136 /tmp/frank-modern-core-probe | tee "$OUT/core-probe.txt"
for marker in 'popt integer parsing' 'libconfig lookup' 'PSA SHA256 reference' 'PSA random API returned success' 'Mbed TLS SSL context'; do
    grep -Fx "PASS: $marker" "$OUT/core-probe.txt"
done
