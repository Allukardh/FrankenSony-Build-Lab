#!/usr/bin/env bash
set -euxo pipefail
: "${PREFIX:?}" "${GITHUB_WORKSPACE:?}"
OUT="$GITHUB_WORKSPACE/out"
mkdir -p "$OUT"
test -f "$PREFIX/lib/libdbus-1.a"
test -f "$PREFIX/lib/libexpat.a"
export CC=/tmp/frank-discovery-cc CXX=/tmp/frank-discovery-cxx
export AR="$(command -v llvm-ar)" RANLIB="$(command -v llvm-ranlib)"
export PKG_CONFIG_LIBDIR="$PREFIX/lib/pkgconfig"
unset PKG_CONFIG_PATH
export CPPFLAGS="-I$PREFIX/include" LDFLAGS="-static -L$PREFIX/lib"
export CFLAGS="-O2" CXXFLAGS="-O2"
cat >/tmp/frank-static-pkg-config <<'EOF'
#!/bin/sh
exec /usr/bin/pkg-config --static "$@"
EOF
chmod +x /tmp/frank-static-pkg-config
export PKG_CONFIG=/tmp/frank-static-pkg-config
# Prove the POSIX no-argument setpgrp API before answering the old
# libdaemon Autoconf runtime probe during cross compilation.
cat >/tmp/frank-setpgrp.c <<'EOF'
#include <unistd.h>
int main(void) { return setpgrp() == -1; }
EOF
"$CC" -Werror -static /tmp/frank-setpgrp.c -o /tmp/frank-setpgrp
timeout 20 qemu-arm -cpu arm1136 /tmp/frank-setpgrp
curl --fail --show-error --silent --location --retry 3 --max-time 180 https://0pointer.de/lennart/projects/libdaemon/libdaemon-0.14.tar.gz -o /tmp/libdaemon-0.14.tar.gz
echo 'fd23eb5f6f986dcc7e708307355ba3289abe03cc381fc47a80bca4a50aa6b834  /tmp/libdaemon-0.14.tar.gz' | sha256sum -c -
sha256sum /tmp/libdaemon-0.14.tar.gz >"$OUT/libdaemon-source.sha256"
tar -xzf /tmp/libdaemon-0.14.tar.gz -C /tmp
cd /tmp/libdaemon-0.14
# musl provides POSIX unistd.h, not the nonportable sys/unistd.h
# used by this upstream example. Keep the example in the full build.
test "$(grep -Fxc '#include <sys/unistd.h>' examples/testd.c)" = 1
cp examples/testd.c "$OUT/libdaemon-testd-before.c"
sed -i 's@^#include <sys/unistd.h>$@#include <unistd.h>@' examples/testd.c
grep -Fx '#include <unistd.h>' examples/testd.c
# diff status 1 is expected for the one-line portability patch.
rc=0
diff -u --label upstream/examples/testd.c --label patched/examples/testd.c "$OUT/libdaemon-testd-before.c" examples/testd.c >"$OUT/libdaemon-testd-portability.diff" || rc=$?
test "$rc" = 1
cat "$OUT/libdaemon-testd-portability.diff"
rm "$OUT/libdaemon-testd-before.c"
ac_cv_func_setpgrp_void=yes ./configure --host=arm-linux-gnueabi --build="$(gcc -dumpmachine)" --prefix="$PREFIX" --libdir="$PREFIX/lib" --disable-shared --enable-static 2>&1 | tee "$OUT/libdaemon-configure.txt"
make -j2 V=1 2>&1 | tee "$OUT/libdaemon-build.txt"
make install 2>&1 | tee "$OUT/libdaemon-install.txt"
test -f "$PREFIX/lib/libdaemon.a"
"$PKG_CONFIG" --modversion libdaemon | tee "$OUT/libdaemon-version.txt"
grep -Fx 0.14 "$OUT/libdaemon-version.txt"
git init /tmp/frank-avahi-src
git -C /tmp/frank-avahi-src remote add origin https://github.com/avahi/avahi.git
git -C /tmp/frank-avahi-src fetch --depth 1 origin refs/tags/v0.9-rc5:refs/tags/v0.9-rc5
git -C /tmp/frank-avahi-src checkout --detach refs/tags/v0.9-rc5
test "$(git -C /tmp/frank-avahi-src rev-parse HEAD)" = 71b640e686964efb27cb708f4457ffaed183c319
git -C /tmp/frank-avahi-src rev-parse HEAD >"$OUT/avahi-source.txt"
cd /tmp/frank-avahi-src
autoreconf -fiv 2>&1 | tee "$OUT/avahi-autoreconf.txt"
./configure --help >"$OUT/avahi-configure-help.txt"
./configure --host=arm-linux-gnueabi --build="$(gcc -dumpmachine)" --prefix="$PREFIX" --libdir="$PREFIX/lib" --sysconfdir="$PREFIX/etc" --localstatedir="$PREFIX/var" --runstatedir="$PREFIX/run" --with-distro=none --with-dbus-sys="$PREFIX/etc/dbus-1/system.d" --enable-dbus --enable-libdaemon --with-xml=expat --disable-shared --enable-static --disable-nls --disable-glib --disable-gobject --disable-libevent --disable-qt3 --disable-qt4 --disable-qt5 --disable-gtk --disable-gtk3 --disable-gdbm --disable-libsystemd --disable-python --disable-mono --disable-monodoc --disable-autoipd --disable-core-docs --disable-manpages --disable-tests --disable-compat-libdns_sd --disable-compat-howl 2>&1 | tee "$OUT/avahi-configure.txt"
make -j2 V=1 LDFLAGS="-all-static -L$PREFIX/lib" 2>&1 | tee "$OUT/avahi-build.txt"
make install 2>&1 | tee "$OUT/avahi-install.txt"
for lib in avahi-client avahi-common avahi-core; do
    test -f "$PREFIX/lib/lib$lib.a"
done
"$PKG_CONFIG" --modversion avahi-client | tee "$OUT/avahi-version.txt"
grep -Fx 0.9-rc5 "$OUT/avahi-version.txt"
# No service startup or LAN advertisement in this qualification.
test -x "$PREFIX/sbin/avahi-daemon"
llvm-readelf -h -A -l -d "$PREFIX/sbin/avahi-daemon" | tee "$OUT/avahi-daemon-elf.txt"
grep -Eq 'Class:[[:space:]]+ELF32' "$OUT/avahi-daemon-elf.txt"
grep -F 'Description: ARM v6' "$OUT/avahi-daemon-elf.txt"
if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/avahi-daemon-elf.txt"; then exit 1; fi
timeout 20 qemu-arm -cpu arm1136 "$PREFIX/sbin/avahi-daemon" --version | tee "$OUT/avahi-daemon-version.txt"
grep -F 0.9-rc5 "$OUT/avahi-daemon-version.txt"
# Actual client/common static link, simple poll allocation, and TXT list
# roundtrip. This does not register or browse a service.
cat >/tmp/frank-avahi-probe.c <<'EOF'
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <avahi-client/client.h>
#include <avahi-common/simple-watch.h>
#include <avahi-common/strlst.h>
#include <avahi-common/malloc.h>
int main(void) {
    AvahiSimplePoll *p = avahi_simple_poll_new();
    if (!p || !avahi_simple_poll_get(p)) return 1;
    AvahiStringList *l = avahi_string_list_add_pair(NULL, "test", "frank");
    char *key = NULL, *value = NULL;
    size_t n = 0;
    if (!l || avahi_string_list_get_pair(l, &key, &value, &n) != 0) return 2;
    if (!key || !value || strcmp(key, "test") || n != 5 || memcmp(value, "frank", 5)) return 3;
    avahi_free(key); avahi_free(value); avahi_string_list_free(l);
    avahi_simple_poll_free(p);
    puts("PASS: Avahi simple poll and TXT pair");
    return 0;
}
EOF
# Explicit undefined symbol makes the linker retain a real client object.
"$CC" -static -Wl,-u,avahi_client_get_version_string /tmp/frank-avahi-probe.c -o /tmp/frank-avahi-probe $("$PKG_CONFIG" --cflags --libs avahi-client)
llvm-readelf -h -A -l -d /tmp/frank-avahi-probe | tee "$OUT/avahi-probe-elf.txt"
grep -F 'Description: ARM v6' "$OUT/avahi-probe-elf.txt"
if grep -Eq 'INTERP|\(NEEDED\)' "$OUT/avahi-probe-elf.txt"; then exit 1; fi
timeout 20 qemu-arm -cpu arm1136 /tmp/frank-avahi-probe | tee "$OUT/avahi-probe.txt"
grep -Fx 'PASS: Avahi simple poll and TXT pair' "$OUT/avahi-probe.txt"
sha256sum "$PREFIX/sbin/avahi-daemon" "$PREFIX/lib/libavahi-client.a" "$PREFIX/lib/libavahi-common.a" "$PREFIX/lib/libavahi-core.a" "$PREFIX/lib/libdaemon.a" /tmp/frank-avahi-probe >"$OUT/avahi-hashes.txt"
