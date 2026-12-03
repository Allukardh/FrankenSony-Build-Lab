/* PID 1 for an isolated QEMU legacy-kernel test appliance. Never deploy. */
#define _GNU_SOURCE
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/reboot.h>
#include <sys/syscall.h>
#include <sys/utsname.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static int run(void) {
    struct utsname u;
    if (uname(&u)) return 1;
    printf("GUEST_KERNEL=%s MACHINE=%s\n", u.release, u.machine);
    if (strncmp(u.release, "2.6.32", 6)) return 2;
#ifdef SYS_clock_gettime64
    struct timespec ts;
    errno = 0;
    long rc = syscall(SYS_clock_gettime64, CLOCK_MONOTONIC, &ts);
    printf("RAW_CLOCK64 rc=%ld errno=%d\n", rc, errno);
    if (rc != -1 || errno != ENOSYS) return 3;
#else
    puts("FAIL: SYS_clock_gettime64 unavailable in build headers");
    return 4;
#endif
    pid_t pid = fork();
    if (pid < 0) { perror("fork"); return 5; }
    if (pid == 0) {
        execl("/legacy_abi_probe", "legacy_abi_probe", (char *)NULL);
        perror("exec probe");
        _exit(127);
    }
    int status = 0;
    if (waitpid(pid, &status, 0) != pid) { perror("waitpid"); return 6; }
    printf("PROBE_WAIT_STATUS=%d\n", status);
    if (!WIFEXITED(status) || WEXITSTATUS(status) != 0) return 7;
    return 0;
}
int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    int rc = run();
    if (!rc) puts("FRANK_LEGACY_GUEST_PROBE_PASS");
    else printf("FRANK_LEGACY_GUEST_PROBE_FAIL=%d\n", rc);
    sync();
    reboot(RB_AUTOBOOT);
    /* If virtual board restart is unavailable, host timeout remains a failure. */
    for (;;) pause();
}
