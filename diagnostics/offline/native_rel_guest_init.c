/* Original isolated QEMU PID 1. No Sony modules or device commands. */
#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <sys/reboot.h>
#include <sys/utsname.h>
#include <sys/wait.h>
#include <unistd.h>

static int run_probe(const char *fixture, int expected, const char *label) {
    pid_t pid = fork();
    if (pid < 0) { perror("fork"); return 1; }
    if (!pid) {
        execl("/probe", "probe", fixture, (char *)0);
        perror("exec dynamic probe");
        _exit(127);
    }
    int status = 0;
    if (waitpid(pid, &status, 0) != pid) { perror("waitpid"); return 2; }
    printf("%s_WAIT_STATUS=%d\n", label, status);
    return !WIFEXITED(status) || WEXITSTATUS(status) != expected;
}

static int run(void) {
    struct utsname u;
    if (uname(&u)) return 1;
    printf("GUEST_KERNEL=%s MACHINE=%s\n", u.release, u.machine);
    if (strcmp(u.release, "2.6.35-frank-lab") || strcmp(u.machine, "armv6l")) return 2;
    if (run_probe("/fixture.so", 0, "REL_POSITIVE")) return 3;
    if (run_probe("/bad-version.so", 4, "REL_NEGATIVE")) return 4;
    return 0;
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    int result = run();
    if (!result) puts("FRANK_REL_GUEST_PASS");
    else printf("FRANK_REL_GUEST_FAIL=%d\n", result);
    sync();
    reboot(RB_AUTOBOOT);
    for (;;) pause();
}
