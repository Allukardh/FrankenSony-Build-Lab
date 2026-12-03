/* Host/QEMU diagnostic only: no Sony access, no external network. */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/utsname.h>
#include <time.h>
#include <unistd.h>

static void check(int ok, const char *what) {
    if (!ok) { fprintf(stderr, "FAIL %s errno=%d\n", what, errno); exit(1); }
}
static void pthread_check(int rc, const char *what) {
    if (rc) { fprintf(stderr, "FAIL %s: %s\n", what, strerror(rc)); exit(1); }
}
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cond;
static int ready;

static void *worker(void *arg) {
    (void)arg;
    pthread_check(pthread_mutex_lock(&lock), "worker lock");
    ready = 1;
    pthread_check(pthread_cond_signal(&cond), "worker signal");
    pthread_check(pthread_mutex_unlock(&lock), "worker unlock");
    return NULL;
}

int main(void) {
    struct utsname u;
    check(uname(&u) == 0, "uname");
    printf("reported kernel=%s machine=%s\n", u.release, u.machine);
    struct timespec mono, wall, deadline;
    check(clock_gettime(CLOCK_MONOTONIC, &mono) == 0, "monotonic");
    check(clock_gettime(CLOCK_REALTIME, &wall) == 0, "realtime");
    check(clock_gettime(CLOCK_MONOTONIC, &deadline) == 0, "deadline");
    deadline.tv_sec += 5;
    pthread_condattr_t attr;
    pthread_check(pthread_condattr_init(&attr), "condattr init");
    pthread_check(pthread_condattr_setclock(&attr, CLOCK_MONOTONIC), "condattr clock");
    pthread_check(pthread_cond_init(&cond, &attr), "cond init");
    pthread_check(pthread_condattr_destroy(&attr), "condattr destroy");
    pthread_t thread;
    pthread_check(pthread_mutex_lock(&lock), "main lock");
    pthread_check(pthread_create(&thread, NULL, worker, NULL), "thread create");
    while (!ready)
        pthread_check(pthread_cond_timedwait(&cond, &lock, &deadline), "timed wait");
    /* No thread can signal the second wait; require timeout. */
    check(clock_gettime(CLOCK_MONOTONIC, &deadline) == 0, "timeout clock");
    deadline.tv_nsec += 10000000L;
    if (deadline.tv_nsec >= 1000000000L) { deadline.tv_sec++; deadline.tv_nsec -= 1000000000L; }
    check(pthread_cond_timedwait(&cond, &lock, &deadline) == ETIMEDOUT, "timed wait expiry");
    pthread_check(pthread_mutex_unlock(&lock), "main unlock");
    pthread_check(pthread_join(thread, NULL), "thread join");
    pthread_check(pthread_cond_destroy(&cond), "cond destroy");
    pthread_check(pthread_mutex_destroy(&lock), "mutex destroy");
    int pair[2];
    check(socketpair(AF_UNIX, SOCK_STREAM, 0, pair) == 0, "socketpair");
    check(write(pair[0], "F", 1) == 1, "socket write");
    struct pollfd p = { .fd = pair[1], .events = POLLIN };
    check(poll(&p, 1, 1000) == 1 && (p.revents & POLLIN), "poll");
    char b;
    check(read(pair[1], &b, 1) == 1 && b == 'F', "socket read");
    check(close(pair[0]) == 0 && close(pair[1]) == 0, "socket close");
    int fd = open("/dev/urandom", O_RDONLY);
    check(fd >= 0, "urandom open");
    unsigned char entropy[16];
    check(read(fd, entropy, sizeof entropy) == (ssize_t)sizeof entropy, "urandom read");
    check(close(fd) == 0, "urandom close");
    puts("PASS: representative libc operations on current emulated environment");
    return 0;
}
