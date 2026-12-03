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
fetch_tag https://github.com/hyperrealm/libconfig.git v1.7.3 525922a6b49ca19235cdf307376e7c9c539d1b93 /tmp/frank-core-config
(
    cd /tmp/frank-core-config
    autoreconf -fi
    ./configure --host=arm-linux-musleabi --prefix="$PREFIX" --disable-shared --enable-static --disable-cxx
    make -j2
    make install
) 2>&1 | tee "$OUT/libconfig-build.txt"
fetch_tag https://github.com/Mbed-TLS/mbedtls.git mbedtls-3.6.6 0bebf8b8c7f07abe3571ded48a11aa907a1ffb20 /tmp/frank-core-tls
(
    cd /tmp/frank-core-tls
    git submodule update --init --recursive --depth 1
    git submodule status --recursive >"$OUT/mbedtls-submodules.txt"
    python3 - <<'PY'
from pathlib import Path
p = Path("include/mbedtls/mbedtls_config.h")
s = p.read_text()
old = '//#define MBEDTLS_PLATFORM_DEV_RANDOM "/dev/random"'
new = '#define MBEDTLS_PLATFORM_DEV_RANDOM "/dev/urandom"'
assert s.count(old) == 1, "unexpected Mbed TLS configuration preimage"
p.write_text(s.replace(old, new, 1))
PY
    git diff -- include/mbedtls/mbedtls_config.h >"$OUT/mbedtls-entropy.diff"
    make -j2 lib CC="$CC" AR="$AR" CFLAGS="$CFLAGS -I$PWD/include"
    strings library/libmbedcrypto.a >"$OUT/mbedcrypto-strings.txt"
    grep -Fx '/dev/urandom' "$OUT/mbedcrypto-strings.txt"
    if grep -Fx '/dev/random' "$OUT/mbedcrypto-strings.txt"; then exit 1; fi
    cp -a include/mbedtls include/psa "$PREFIX/include/"
    cp -a library/libmbedcrypto.a library/libmbedx509.a library/libmbedtls.a "$PREFIX/lib/"
) 2>&1 | tee "$OUT/mbedtls-build.txt"
"$CC" -O2 -Wall -Wextra -static -I"$PREFIX/include" "$GITHUB_WORKSPACE/diagnostics/offline/receiver_core_probe.c" -L"$PREFIX/lib" -lpopt -lconfig -lmbedtls -lmbedx509 -lmbedcrypto -pthread -lm -o /tmp/frank-core-probe
llvm-readelf -h -A -l -d /tmp/frank-core-probe | tee "$OUT/core-probe-elf.txt"
grep -Eq 'Class:[[:space:]]+ELF32' "$OUT/core-probe-elf.txt"
grep -F 'Description: ARM v6' "$OUT/core-probe-elf.txt"
if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/core-probe-elf.txt"; then exit 1; fi
sha256sum /tmp/frank-core-probe "$PREFIX"/lib/*.a >"$OUT/core-binary-hashes.txt"
timeout 60 qemu-arm -cpu arm1136 /tmp/frank-core-probe | tee "$OUT/core-probe.txt"
for marker in 'popt integer parsing' 'libconfig lookup' 'Mbed TLS SHA256 reference' 'Mbed TLS entropy API returned success'; do
    grep -Fx "PASS: $marker" "$OUT/core-probe.txt"
done
