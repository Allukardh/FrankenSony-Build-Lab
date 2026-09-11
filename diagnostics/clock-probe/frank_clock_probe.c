#define _POSIX_C_SOURCE 200809L
#include "frank_v2_common.h"
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static void sleep_ms(unsigned ms)
{
    struct timespec t;
    t.tv_sec = (time_t)(ms / 1000U);
    t.tv_nsec = (long)(ms % 1000U) * 1000000L;
    while (nanosleep(&t, &t) != 0 && errno == EINTR) {}
}

static uint64_t mono_ns(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t) != 0) return 0;
    return (uint64_t)t.tv_sec * 1000000000ULL + (uint64_t)t.tv_nsec;
}

static int normalize_raw_ptr(uint32_t raw, uint32_t *off)
{
    if (!off) return -1;
    if (raw < FRANK_PCM_RING_SIZE) {
        *off = raw;
        return 0;
    }
    if (raw >= FRANK_DSP_RING_BASE && raw < FRANK_DSP_RING_BASE + FRANK_PCM_RING_SIZE) {
        *off = raw - FRANK_DSP_RING_BASE;
        return 0;
    }
    return -1;
}

static void usage(const char *p)
{
    fprintf(stderr,
        "Usage: %s [--sink 0..7] [--duration-ms 200..5000] [--interval-ms 10..200]\n", p);
}

static int init_probe(struct frank_runtime *rt)
{
    puts("[init] exact module identities");
    if (frank_verify_exact_modules() != 0) {
        fputs("PROBE_INIT_FAIL stage=identity\n", stderr);
        return -1;
    }

    puts("[init] runtime module sections");
    if (frank_load_runtime_sections(rt) != 0) {
        fputs("PROBE_INIT_FAIL stage=sections\n", stderr);
        return -1;
    }

    puts("[init] /dev/kmem");
    if (frank_kmem_open(rt) != 0) {
        fputs("PROBE_INIT_FAIL stage=kmem\n", stderr);
        return -1;
    }

    /* Deliberately do NOT call frank_load_osai_map() or
     * frank_validate_effectsound_globals() here.  The probe never maps/writes
     * the PCM ring and does not need /dev/usr_static_mem.  Avoiding that
     * unrelated validation also makes it safe to observe an already-running
     * v3H producer without contending for extra Sony resources. */
    puts("[init] resolve _AudGet/_AudSet");
    if (frank_resolve_audio_handlers(rt) != 0) {
        fputs("PROBE_INIT_FAIL stage=handlers\n", stderr);
        return -1;
    }

    puts("[init] /dev/rm");
    if (frank_rm_open(rt) != 0) {
        fputs("PROBE_INIT_FAIL stage=rm\n", stderr);
        return -1;
    }

    puts("PROBE_INIT_PASS");
    return 0;
}

int main(int argc, char **argv)
{
    struct frank_runtime rt;
    int sink = 0;
    unsigned duration_ms = 1200;
    unsigned interval_ms = 50;
    uint16_t comp;
    int i, rc = 1;
    uint32_t st = 0;
    unsigned waited = 0;
    uint32_t wp0 = 0, rp0 = 0, wp = 0, rp = 0, prev_rp = 0;
    uint64_t total = 0;
    uint64_t t0 = 0, t1 = 0;
    int raw_available = 0;
    uint32_t raw_wp = 0, raw_rp = 0, raw_wp_off = 0, raw_rp_off = 0;

    memset(&rt, 0, sizeof(rt));
    rt.kmem_fd = -1;
    rt.rm_fd = -1;

    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--sink") && i + 1 < argc)
            sink = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--duration-ms") && i + 1 < argc)
            duration_ms = (unsigned)atoi(argv[++i]);
        else if (!strcmp(argv[i], "--interval-ms") && i + 1 < argc)
            interval_ms = (unsigned)atoi(argv[++i]);
        else {
            usage(argv[0]);
            return 2;
        }
    }

    if (sink < 0 || sink > 7 || duration_ms < 200 || duration_ms > 5000 ||
        interval_ms < 10 || interval_ms > 200 || interval_ms >= duration_ms) {
        usage(argv[0]);
        return 2;
    }

    comp = (uint16_t)(FRANK_AUDMIX_FIRST_COMPONENT + sink);
    puts("Frank clock probe v1.1 -- read-only EffectSound WP/RP sampler -- M16.R.0257");

    if (init_probe(&rt) != 0)
        goto out;

    printf("[probe] sink=%d component=%u duration_ms=%u interval_ms=%u\n",
           sink, (unsigned)comp, duration_ms, interval_ms);

    /* Best effort only. CommDram may be an ioremap region that /dev/kmem
     * cannot map on this kernel. Failure is expected and non-fatal. */
    if (frank_get_raw_wp_rp(&rt, comp, &raw_wp, &raw_rp) == 0 &&
        normalize_raw_ptr(raw_wp, &raw_wp_off) == 0 &&
        normalize_raw_ptr(raw_rp, &raw_rp_off) == 0) {
        raw_available = 1;
        printf("[raw-shm] available wp_raw=%08" PRIx32 " rp_raw=%08" PRIx32
               " wp_off=%05" PRIx32 " rp_off=%05" PRIx32 "\n",
               raw_wp, raw_rp, raw_wp_off, raw_rp_off);
    } else {
        puts("[raw-shm] unavailable; using validated GET0x14A domain translation");
    }

    for (;;) {
        if (frank_get_raw_state(&rt, comp, &st) != 0) {
            fputs("PROBE_STATE_READ_FAIL\n", stderr);
            goto out;
        }
        if (st == FRANK_STATE_PLAY_RAW || st == FRANK_STATE_RESUME_RAW)
            break;
        if (waited >= 3000U) {
            fprintf(stderr, "PROBE_WAIT_PLAY_TIMEOUT state=%u(%s)\n",
                    st, frank_state_name(st));
            goto out;
        }
        sleep_ms(20);
        waited += 20;
    }

    if (frank_get_wp_rp(&rt, comp, &wp0, &rp0) != 0) {
        fputs("PROBE_GET_WP_RP_FAIL_START\n", stderr);
        goto out;
    }
    prev_rp = rp0;
    t0 = mono_ns();
    if (!t0) {
        fputs("PROBE_CLOCK_FAIL\n", stderr);
        goto out;
    }

    printf("[start] state=%u wp=%05" PRIx32 " rp=%05" PRIx32 "\n", st, wp0, rp0);

    {
        unsigned elapsed_target = 0;
        unsigned sample = 0;
        unsigned print_every = 200U / interval_ms;
        if (print_every == 0) print_every = 1;

        while (elapsed_target < duration_ms) {
            uint32_t delta;
            sleep_ms(interval_ms);
            elapsed_target += interval_ms;
            sample++;

            if (frank_get_raw_state(&rt, comp, &st) != 0 ||
                frank_get_wp_rp(&rt, comp, &wp, &rp) != 0) {
                fprintf(stderr, "PROBE_READ_FAIL sample=%u\n", sample);
                goto out;
            }
            if (!(st == FRANK_STATE_PLAY_RAW || st == FRANK_STATE_RESUME_RAW)) {
                fprintf(stderr, "PROBE_STATE_CHANGED sample=%u state=%u(%s)\n",
                        sample, st, frank_state_name(st));
                goto out;
            }

            delta = (rp - prev_rp) & FRANK_PCM_RING_MASK;
            if (delta > FRANK_PCM_RING_SIZE / 2U) {
                fprintf(stderr,
                        "PROBE_DELTA_IMPLAUSIBLE sample=%u prev=%05" PRIx32
                        " now=%05" PRIx32 " delta=%05" PRIx32 "\n",
                        sample, prev_rp, rp, delta);
                goto out;
            }

            total += delta;
            prev_rp = rp;

            if (sample == 1 || elapsed_target >= duration_ms || sample % print_every == 0) {
                printf("[sample] t~%ums wp=%05" PRIx32 " rp=%05" PRIx32
                       " delta=%u total=%" PRIu64 "\n",
                       elapsed_target, wp, rp, (unsigned)delta, total);
            }
        }
    }

    t1 = mono_ns();
    if (!t1 || t1 <= t0) {
        fputs("PROBE_CLOCK_FAIL_END\n", stderr);
        goto out;
    }

    {
        double sec = (double)(t1 - t0) / 1000000000.0;
        double bps = (double)total / sec;
        double fps = bps / 4.0;
        printf("CLOCK_PROBE_RESULT elapsed=%.6f total_bytes=%" PRIu64
               " bytes_per_sec=%.2f frames_per_sec=%.2f\n",
               sec, total, bps, fps);
    }

    if (raw_available) {
        uint32_t rwp2, rrp2, rwo2, rro2;
        if (frank_get_raw_wp_rp(&rt, comp, &rwp2, &rrp2) == 0 &&
            normalize_raw_ptr(rwp2, &rwo2) == 0 &&
            normalize_raw_ptr(rrp2, &rro2) == 0) {
            printf("[raw-shm:end] wp_raw=%08" PRIx32 " rp_raw=%08" PRIx32
                   " wp_off=%05" PRIx32 " rp_off=%05" PRIx32 "\n",
                   rwp2, rrp2, rwo2, rro2);
        }
    }

    rc = 0;
out:
    frank_rm_close(&rt);
    frank_kmem_close(&rt);
    return rc;
}
