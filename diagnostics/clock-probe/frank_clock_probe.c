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

/*
 * Exact M16.R.0257 i4AudGetBtnSndWrtInfo() semantics:
 *   word0 = ring-relative WP
 *   word1 = writable/free length, but runtime carries a 0xff800000 domain bias.
 *
 * The production refill path already proved the correct normalization:
 *   writable = raw_word1 & (ring_size - 1)
 *
 * For a circular ring with the Sony 4-byte guard:
 *   writable = (RP - WP - 4) mod ring_size
 * therefore, strictly for observation:
 *   RP = (WP + writable + 4) mod ring_size
 *
 * This is NOT the retired/invalid interpretation of word1 as an encoded RP.
 */
static int probe_get_snapshot(struct frank_runtime *rt, uint16_t comp,
                              uint32_t *wp_out, uint32_t *rp_out,
                              uint32_t *writable_out, uint32_t *raw_writable_out)
{
    struct frank_effsnd_wp_info wi;
    uint32_t raw = 0;
    uint32_t rp;

    if (!wp_out || !rp_out || !writable_out || !raw_writable_out)
        return -1;

    if (frank_get_wp_ex(rt, comp, &wi, &raw) != 0)
        return -1;

    rp = (wi.write_offset + wi.writable_len + 4U) & FRANK_PCM_RING_MASK;

    *wp_out = wi.write_offset;
    *rp_out = rp;
    *writable_out = wi.writable_len;
    *raw_writable_out = raw;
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
    uint32_t wp0 = 0, rp0 = 0, wl0 = 0, raw0 = 0;
    uint32_t wp = 0, rp = 0, wl = 0, raw = 0, prev_rp = 0;
    uint64_t total = 0;
    uint64_t t0 = 0, t1 = 0;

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
    puts("Frank clock probe v1.2 -- GET0x14A writable-derived RP sampler -- M16.R.0257");

    if (init_probe(&rt) != 0)
        goto out;

    printf("[probe] sink=%d component=%u duration_ms=%u interval_ms=%u\n",
           sink, (unsigned)comp, duration_ms, interval_ms);
    puts("[probe] source=GET0x14A semantics: WP + normalized writable; no raw CommDram read");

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

    if (probe_get_snapshot(&rt, comp, &wp0, &rp0, &wl0, &raw0) != 0) {
        fputs("PROBE_GET14A_FAIL_START\n", stderr);
        goto out;
    }

    prev_rp = rp0;
    t0 = mono_ns();
    if (!t0) {
        fputs("PROBE_CLOCK_FAIL\n", stderr);
        goto out;
    }

    printf("[start] state=%u wp=%05" PRIx32 " rawWL=%08" PRIx32
           " WL=%05" PRIx32 " derived_rp=%05" PRIx32 "\n",
           st, wp0, raw0, wl0, rp0);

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
                probe_get_snapshot(&rt, comp, &wp, &rp, &wl, &raw) != 0) {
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
                        " now=%05" PRIx32 " delta=%05" PRIx32
                        " wp=%05" PRIx32 " rawWL=%08" PRIx32 " WL=%05" PRIx32 "\n",
                        sample, prev_rp, rp, delta, wp, raw, wl);
                goto out;
            }

            total += delta;
            prev_rp = rp;

            if (sample == 1 || elapsed_target >= duration_ms || sample % print_every == 0) {
                printf("[sample] t~%ums wp=%05" PRIx32 " rawWL=%08" PRIx32
                       " WL=%05" PRIx32 " rp=%05" PRIx32
                       " delta=%u total=%" PRIu64 "\n",
                       elapsed_target, wp, raw, wl, rp, (unsigned)delta, total);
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
        printf("CLOCK_PROBE_RESULT method=get14a-writable-derived-rp elapsed=%.6f"
               " total_bytes=%" PRIu64 " bytes_per_sec=%.2f frames_per_sec=%.2f\n",
               sec, total, bps, fps);
    }

    rc = 0;
out:
    frank_rm_close(&rt);
    frank_kmem_close(&rt);
    return rc;
}
