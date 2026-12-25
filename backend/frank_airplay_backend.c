/*
 * Frank AirPlay backend — session controller (skeleton, offline).
 *
 * Contract : docs/airplay/BACKEND_CONTRACT.md
 * Flow     : docs/airplay/BACKEND_FLOW.md
 * Decisions: D-006/007/008/016/019/025/026/027/034; 2026-12-22 operator
 *            clarification (manual AUDIO selection; AirPlay never changes source).
 *
 * This program does NOT implement a source switch and must never do so.
 * It drives the already-running Sony playback owner through the native CLI
 * (playback -> party subtree) and follows the accepted session-end matrix.
 *
 * Gate C (first PCM) is BLOCKED: the PCM feed is compiled in but refused
 * unless built with -DFRANK_ALLOW_GATEC_PCM and started with --gate-c-pcm.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#define BE_POSIX 0
#else
#define BE_POSIX 1
#include <fcntl.h>
#include <poll.h>
#include <termios.h>
#include <unistd.h>
#include <sys/wait.h>
#endif

#include "backend_state.h"

/* ------------------------------------------------------------------ */
/* CLI transport                                                       */
/* ------------------------------------------------------------------ */

typedef struct {
    char path[128];
    int  fd;
} cli_t;

/* The native CLI (bdpprog userspace parser) is reached through the USB-CLI
 * path: /dev/ttyUSB0 with the seven-byte handshake "Snmk2bp" (no CR/LF) and
 * the "USB-CLI Enabled" / "Command>" answers. The path can be overridden. */
static const char CLI_DEFAULT_PATH[] = "/dev/ttyUSB0";
static const char CLI_HANDSHAKE[]    = "Snmk2bp";
static const char CLI_PROMPT[]       = "Command>";

static int cli_send(cli_t *c, const char *line);
static int cli_wait_for(cli_t *c, const char *needle, int timeout_ms);

static int cli_open(cli_t *c, const char *path)
{
    memset(c, 0, sizeof(*c));
    strncpy(c->path, path ? path : CLI_DEFAULT_PATH, sizeof(c->path) - 1);
    c->fd = -1;
#if BE_POSIX
    c->fd = open(c->path, O_RDWR | O_NOCTTY | O_NONBLOCK);
    if (c->fd < 0)
        return -1;
    {
        struct termios tio;
        if (tcgetattr(c->fd, &tio) == 0) {
            cfmakeraw(&tio);
            cfsetispeed(&tio, B115200);
            cfsetospeed(&tio, B115200);
            tio.c_cflag |= (CLOCAL | CREAD);
            tcsetattr(c->fd, TCSANOW, &tio);
        }
    }
    /* handshake: exactly seven bytes, no CR/LF */
    if (write(c->fd, CLI_HANDSHAKE, 7) != 7)
        return -1;
    return cli_wait_for(c, CLI_PROMPT, 3000);
#else
    (void)c; (void)path;
    return -1;   /* host build: no device access */
#endif
}

#if BE_POSIX
/* Read until `needle` is seen or the timeout expires. */
static int cli_wait_for(cli_t *c, const char *needle, int timeout_ms)
{
    char buf[512];
    size_t have = 0;
    int elapsed = 0;
    size_t nlen = strlen(needle);

    while (elapsed < timeout_ms) {
        struct pollfd pfd;
        pfd.fd = c->fd;
        pfd.events = POLLIN;
        int r = poll(&pfd, 1, 100);
        elapsed += 100;
        if (r <= 0)
            continue;
        ssize_t n = read(c->fd, buf + have, sizeof(buf) - 1 - have);
        if (n <= 0)
            continue;
        have += (size_t)n;
        buf[have] = 0;
        if (strstr(buf, needle) != NULL)
            return 0;
        if (have >= sizeof(buf) - 1) {
            /* keep the tail, drop the head */
            memmove(buf, buf + have / 2, have / 2 + 1);
            have = have / 2;
        }
    }
    (void)nlen;
    return -1;
}
#else
static int cli_wait_for(cli_t *c, const char *needle, int timeout_ms)
{
    (void)c; (void)needle; (void)timeout_ms;
    return -1;
}
#endif

static int cli_send(cli_t *c, const char *line)
{
#if BE_POSIX
    char buf[256];
    size_t n = strlen(line);
    if (c->fd < 0 || n + 1 >= sizeof(buf))
        return -1;
    memcpy(buf, line, n);
    buf[n++] = '\n';
    if (write(c->fd, buf, n) != (ssize_t)n)
        return -1;
    return cli_wait_for(c, CLI_PROMPT, 3000);
#else
    (void)c; (void)line;
    return -1;
#endif
}

/* ------------------------------------------------------------------ */
/* Shairport metadata pipe -> session events (candidate mapping)       */
/* ------------------------------------------------------------------ */

/* Shairport Sync writes dmap-like items on the metadata pipe, e.g.
 *   <item><type>ssnc</type><code>pbeg</code><data></data></item>
 * The mapping below is the candidate mapping used by the backend; the exact
 * event-to-session correspondence is acceptance debt for B2-B/Gate C. */
be_event_t be_map_shairport_code(const char *line)
{
    if (strstr(line, "<code>pbeg</code>")) return BE_EV_PLAYBACK_ACTIVATED;
    if (strstr(line, "<code>pend</code>")) return BE_EV_CLEAN_TEARDOWN;
    if (strstr(line, "<code>pfls</code>")) return BE_EV_TRACK_GAP;
    if (strstr(line, "<code>prsm</code>")) return BE_EV_RECONNECT;
    return BE_EV__COUNT;   /* not a session event */
}

/* ------------------------------------------------------------------ */
/* Shairport child process (stdout = PCM, metadata pipe = events)      */
/* ------------------------------------------------------------------ */

#if BE_POSIX
/* Spawns shairport-sync with `-c <conf> -v`; its stdout (output_backend
 * "stdout") is the PCM stream. Returns the child pid, -1 on error. */
static pid_t be_spawn_shairport(const char *path, const char *conf, int *pcm_fd)
{
    int p[2];
    pid_t pid;

    if (pipe(p) != 0)
        return -1;
    pid = fork();
    if (pid < 0) {
        close(p[0]); close(p[1]);
        return -1;
    }
    if (pid == 0) {
        dup2(p[1], STDOUT_FILENO);
        close(p[0]); close(p[1]);
        execl(path, "shairport-sync", "-c", conf, "-v", (char *)NULL);
        _exit(127);
    }
    close(p[1]);
    *pcm_fd = p[0];
    return pid;
}
#endif

/* ------------------------------------------------------------------ */
/* Session policy (pure predicates, same as the host oracle)           */
/* ------------------------------------------------------------------ */

int home_allowed(be_event_t ev, int owns_audio, int manual_override)
{
    if (manual_override || !owns_audio)
        return 0;
    return ev == BE_EV_CLEAN_TEARDOWN || ev == BE_EV_SESSION_TIMEOUT;
}

int teardown_required(be_event_t ev)
{
    return ev == BE_EV_CLEAN_TEARDOWN || ev == BE_EV_SESSION_TIMEOUT;
}

int stays_on_audio(be_event_t ev)
{
    return ev == BE_EV_PAUSE || ev == BE_EV_ACTIVE_STATE_TIMEOUT ||
           ev == BE_EV_TRACK_GAP || ev == BE_EV_RECONNECT;
}

int source_change_allowed(be_event_t ev)
{
    (void)ev;
    return 0;    /* AirPlay never changes the source */
}

/* ------------------------------------------------------------------ */
/* State machine                                                       */
/* ------------------------------------------------------------------ */

typedef struct {
    be_state_t state;
    int        owns_audio;
    int        manual_override;
} be_ctx_t;

void be_init(be_ctx_t *c)
{
    c->state = BE_ST_IDLE;
    c->owns_audio = 0;
    c->manual_override = 0;
}

/* Returns the action the caller must perform. */
be_action_t be_event(be_ctx_t *c, be_event_t ev)
{
    if (source_change_allowed(ev))
        return BE_ACT_NONE;

    switch (ev) {
    case BE_EV_MANUAL_OVERRIDE:
        c->manual_override = 1;
        c->owns_audio = 0;
        c->state = BE_ST_IDLE;
        return BE_ACT_STOP_FEED;          /* user wins; no late HOME */

    case BE_EV_PLAYBACK_ACTIVATED:
        if (c->state == BE_ST_IDLE) {
            c->state = BE_ST_ARMED;
            c->owns_audio = 1;
            c->manual_override = 0;
            return BE_ACT_ARM;            /* party_set_sample_rate 1 + party_listener_start */
        }
        return BE_ACT_NONE;

    case BE_EV_PAUSE:
    case BE_EV_ACTIVE_STATE_TIMEOUT:
    case BE_EV_TRACK_GAP:
        return BE_ACT_STOP_FEED;          /* stay on AUDIO, no HOME */

    case BE_EV_RECONNECT:
        return BE_ACT_NONE;               /* session continues in ACTIVE */

    case BE_EV_CLEAN_TEARDOWN:
    case BE_EV_SESSION_TIMEOUT:
        if (home_allowed(ev, c->owns_audio, c->manual_override)) {
            c->state = BE_ST_END;
            c->owns_audio = 0;
            return BE_ACT_TEARDOWN_HOME;  /* party_stop_native (D-034) */
        }
        c->state = BE_ST_IDLE;
        return BE_ACT_STOP_FEED;

    default:
        return BE_ACT_NONE;
    }
}

/* ------------------------------------------------------------------ */
/* CLI command mapping (0260 inventory + D-034)                        */
/* ------------------------------------------------------------------ */

static const char CMD_SAMPLE_RATE[]  = "party_set_sample_rate 1";
static const char CMD_LISTENER[]     = "party_listener_start";
static const char CMD_DATA_STOP[]    = "party_data_stop";
static const char CMD_STOP_NATIVE[]  = "party_stop_native";   /* D-034, 0261 */
static const char CMD_DATA_SEND[]    = "party_data_send";

int be_apply(cli_t *c, be_action_t act)
{
    switch (act) {
    case BE_ACT_ARM:
        if (cli_send(c, CMD_SAMPLE_RATE) != 0) return -1;
        return cli_send(c, CMD_LISTENER);
    case BE_ACT_STOP_FEED:
        return cli_send(c, CMD_DATA_STOP);
    case BE_ACT_TEARDOWN_HOME:
        return cli_send(c, CMD_STOP_NATIVE);
    default:
        return 0;
    }
}

/* PCM feed — GATE C, BLOCKED. Refused unless explicitly built and enabled. */
int be_pcm_feed_allowed(void)
{
#ifdef FRANK_ALLOW_GATEC_PCM
    return 1;
#else
    return 0;
#endif
}

/* Gate C feed shape (static reverse of _party_send_data_start 0x58d224):
 *   party_data_send <count_kib> <file>
 * the handler shifts the count left by 10 and copies the file name (max 79
 * bytes) into a 0x54-byte payload sent as playback message 0x19 = 25. */
#ifdef FRANK_ALLOW_GATEC_PCM
static int be_gate_c_send(cli_t *c, const char *file, unsigned kib)
{
    char cmd[256];
    if (kib == 0 || !file || strlen(file) > 79)
        return -1;
    snprintf(cmd, sizeof(cmd), "party_data_send %u %s", kib, file);
    return cli_send(c, cmd);
}
#endif

/* ------------------------------------------------------------------ */
/* Host self-test: policy matrix must match the documented oracle      */
/* ------------------------------------------------------------------ */

static int self_test(void)
{
    int fails = 0;
    be_ctx_t c;

    /* 1. never a source change */
    for (int ev = 0; ev < BE_EV__COUNT; ev++)
        if (source_change_allowed((be_event_t)ev)) fails++;

    /* 2. HOME only on definitive end with ownership and no override */
    for (int ev = 0; ev < BE_EV__COUNT; ev++) {
        int allowed = 0;
        for (int owns = 0; owns <= 1; owns++)
            for (int man = 0; man <= 1; man++)
                if (home_allowed((be_event_t)ev, owns, man)) {
                    allowed++;
                    if (!(ev == BE_EV_CLEAN_TEARDOWN || ev == BE_EV_SESSION_TIMEOUT))
                        fails++;
                    if (!owns || man) fails++;
                }
        if (allowed != ((ev == BE_EV_CLEAN_TEARDOWN ||
                         ev == BE_EV_SESSION_TIMEOUT) ? 1 : 0)) {
            /* only exactly one (owns=1, man=0) cell must allow HOME */
            fails++;
        }
    }

    /* 3. pause / active timeout / gap / reconnect never HOME */
    for (int ev = 0; ev < BE_EV__COUNT; ev++) {
        be_event_t e = (be_event_t)ev;
        if (stays_on_audio(e) && home_allowed(e, 1, 0)) fails++;
    }

    /* 4. teardown required only on definitive end */
    for (int ev = 0; ev < BE_EV__COUNT; ev++) {
        int req = teardown_required((be_event_t)ev);
        if (req && !(ev == BE_EV_CLEAN_TEARDOWN || ev == BE_EV_SESSION_TIMEOUT)) fails++;
        if (!req && (ev == BE_EV_CLEAN_TEARDOWN || ev == BE_EV_SESSION_TIMEOUT)) fails++;
    }

    /* 5. a full sequence: IDLE -> ARM -> ACTIVE -> TEARDOWN -> HOME */
    be_init(&c);
    if (be_event(&c, BE_EV_PLAYBACK_ACTIVATED) != BE_ACT_ARM) fails++;
    if (be_event(&c, BE_EV_PAUSE) != BE_ACT_STOP_FEED) fails++;
    if (be_event(&c, BE_EV_TRACK_GAP) != BE_ACT_STOP_FEED) fails++;
    if (be_event(&c, BE_EV_CLEAN_TEARDOWN) != BE_ACT_TEARDOWN_HOME) fails++;
    if (c.state != BE_ST_END) fails++;

    /* 6. manual override blocks the late HOME */
    be_init(&c);
    be_event(&c, BE_EV_PLAYBACK_ACTIVATED);
    be_event(&c, BE_EV_MANUAL_OVERRIDE);
    if (be_event(&c, BE_EV_CLEAN_TEARDOWN) == BE_ACT_TEARDOWN_HOME) fails++;

    /* 7. abrupt loss only homes after the session timeout event */
    be_init(&c);
    be_event(&c, BE_EV_PLAYBACK_ACTIVATED);
    if (be_event(&c, BE_EV_ACTIVE_STATE_TIMEOUT) == BE_ACT_TEARDOWN_HOME) fails++;
    if (be_event(&c, BE_EV_SESSION_TIMEOUT) != BE_ACT_TEARDOWN_HOME) fails++;

    /* 8. Shairport metadata code mapping (candidate mapping, see header) */
    if (be_map_shairport_code("<item><type>ssnc</type><code>pbeg</code><data></data></item>")
            != BE_EV_PLAYBACK_ACTIVATED) fails++;
    if (be_map_shairport_code("<item><type>ssnc</type><code>pend</code><data></data></item>")
            != BE_EV_CLEAN_TEARDOWN) fails++;
    if (be_map_shairport_code("<item><type>ssnc</type><code>pfls</code><data></data></item>")
            != BE_EV_TRACK_GAP) fails++;
    if (be_map_shairport_code("<item><type>ssnc</type><code>mdst</code><data></data></item>")
            != BE_EV__COUNT) fails++;

    printf("self-test: %s (%d failures)\n", fails ? "FAIL" : "PASS", fails);
    return fails ? 1 : 0;
}

#if BE_POSIX
/* Process a chunk of metadata-pipe text: find every <code>xxxx</code> and
 * feed the mapped session event through the state machine. */
static void be_process_meta(const char *buf, be_ctx_t *c, cli_t *cli)
{
    const char *p = buf;
    while ((p = strstr(p, "<code>")) != NULL) {
        char code[16];
        char line[64];
        size_t i;
        const char *q = p + 6;
        for (i = 0; i < sizeof(code) - 1 && q[i] && q[i] != '<'; i++)
            code[i] = q[i];
        code[i] = 0;
        p = q;
        snprintf(line, sizeof(line), "<code>%s</code>", code);
        {
            be_event_t ev = be_map_shairport_code(line);
            if (ev != BE_EV__COUNT)
                be_apply(cli, be_event(c, ev));
        }
    }
}
#endif

int main(int argc, char **argv)
{
    if (argc > 1 && strcmp(argv[1], "--self-test") == 0)
        return self_test();

    if (argc > 1 && strcmp(argv[1], "--gate-c-pcm") == 0) {
        if (!be_pcm_feed_allowed()) {
            fprintf(stderr, "gate C PCM is blocked in this build\n");
            return 2;
        }
    }

    if (argc > 3 && strcmp(argv[1], "--gate-c-send") == 0) {
        if (!be_pcm_feed_allowed()) {
            fprintf(stderr, "gate C PCM is blocked in this build\n");
            return 2;
        }
#ifdef FRANK_ALLOW_GATEC_PCM
        {
            cli_t cli;
            if (cli_open(&cli, NULL) != 0) return 3;
            return be_gate_c_send(&cli, argv[2], (unsigned)atoi(argv[3])) == 0 ? 0 : 5;
        }
#else
        return 2;
#endif
    }

    if (argc > 2 && strcmp(argv[1], "--replay") == 0) {
        /* host: replay a captured metadata-pipe transcript (one line each) */
        FILE *f = fopen(argv[2], "r");
        be_ctx_t c;
        char line[1024];
        if (!f) { perror("open"); return 1; }
        be_init(&c);
        while (fgets(line, sizeof(line), f)) {
            be_event_t ev = be_map_shairport_code(line);
            if (ev == BE_EV__COUNT) continue;
            be_action_t act = be_event(&c, ev);
            printf("event %d -> action %d (state %d)\n", (int)ev, (int)act, (int)c.state);
        }
        fclose(f);
        return 0;
    }

    if (argc > 2 && strcmp(argv[1], "--run") == 0) {
        /* device: read the Shairport metadata pipe and drive the CLI */
        const char *pipe_path = argv[2];
        const char *cli_path  = argc > 3 ? argv[3] : NULL;
        cli_t cli;
        be_ctx_t c;
        FILE *f;
        char line[1024];

        if (cli_open(&cli, cli_path) != 0) {
            fprintf(stderr, "cli open failed (%s)\n", cli_path ? cli_path : CLI_DEFAULT_PATH);
            return 3;
        }
        f = fopen(pipe_path, "r");
        if (!f) { perror("metadata pipe"); return 4; }
        be_init(&c);
        while (fgets(line, sizeof(line), f)) {
            be_event_t ev = be_map_shairport_code(line);
            if (ev == BE_EV__COUNT) continue;
            be_apply(&cli, be_event(&c, ev));
        }
        fclose(f);
        return 0;
    }

    if (argc > 4 && strcmp(argv[1], "--spawn") == 0) {
#if BE_POSIX
        /* device: spawn shairport-sync, read its stdout (PCM, NOT fed while
         * Gate C is blocked) and the metadata pipe (session events). */
        const char *sh_path = argv[2];
        const char *conf = argv[3];
        const char *pipe_path = argv[4];
        const char *cli_path = argc > 5 ? argv[5] : NULL;
        cli_t cli;
        be_ctx_t c;
        int pcm_fd = -1, mfd, pcm_bytes = 0;
        pid_t pid;

        pid = be_spawn_shairport(sh_path, conf, &pcm_fd);
        if (pid < 0) { perror("spawn shairport"); return 3; }
        if (cli_open(&cli, cli_path) != 0) {
            fprintf(stderr, "cli open failed\n");
            return 3;
        }
        mfd = open(pipe_path, O_RDONLY | O_NONBLOCK);
        if (mfd < 0) { perror("metadata pipe"); return 4; }
        be_init(&c);
        for (;;) {
            struct pollfd fds[2];
            int r;
            fds[0].fd = pcm_fd; fds[0].events = POLLIN;
            fds[1].fd = mfd;    fds[1].events = POLLIN;
            r = poll(fds, 2, 1000);
            if (r < 0) break;
            if (fds[0].revents & (POLLIN | POLLHUP)) {
                char buf[4096];
                ssize_t n = read(pcm_fd, buf, sizeof(buf));
                if (n > 0) pcm_bytes += (int)n;   /* Gate C: not fed */
                else if (n == 0) break;
            }
            if (fds[1].revents & POLLIN) {
                char mbuf[4096];
                ssize_t n = read(mfd, mbuf, sizeof(mbuf) - 1);
                if (n > 0) { mbuf[n] = 0; be_process_meta(mbuf, &c, &cli); }
            }
        }
        printf("spawn: pcm bytes read (not fed) = %d\n", pcm_bytes);
        return 0;
#else
        return 2;
#endif
    }

    printf("frank-airplay-backend skeleton: no device access in this build\n");
    return 0;
}
