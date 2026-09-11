#include "../clock-probe/frank_v2_common.h"

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define FRANK_MAINDISP_COMPONENT 0U
#define FRANK_SEL_SE_DEFAULT_FS  0x00200152U
#define FRANK_DEFAULT_FS_44100   4U
#define FRANK_DEFAULT_FS_48000   5U

static void usage(const char *p)
{
    fprintf(stderr, "Usage: %s --rate 44100|48000\n", p);
}

static int init_runtime(struct frank_runtime *rt)
{
    if (frank_verify_exact_modules() != 0) {
        fputs("DEFAULT_FS_INIT_FAIL stage=identity\n", stderr);
        return -1;
    }
    if (frank_load_runtime_sections(rt) != 0) {
        fputs("DEFAULT_FS_INIT_FAIL stage=sections\n", stderr);
        return -1;
    }
    if (frank_kmem_open(rt) != 0) {
        fputs("DEFAULT_FS_INIT_FAIL stage=kmem\n", stderr);
        return -1;
    }
    if (frank_resolve_audio_handlers(rt) != 0) {
        fputs("DEFAULT_FS_INIT_FAIL stage=handlers\n", stderr);
        return -1;
    }
    if (frank_rm_open(rt) != 0) {
        fputs("DEFAULT_FS_INIT_FAIL stage=rm\n", stderr);
        return -1;
    }
    puts("DEFAULT_FS_INIT_PASS");
    return 0;
}

int main(int argc, char **argv)
{
    struct frank_runtime rt;
    int rate = 0;
    uint32_t value;
    int32_t driver_result = -1;
    int i;
    int rc = 1;

    memset(&rt, 0, sizeof(rt));
    rt.kmem_fd = -1;
    rt.rm_fd = -1;

    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--rate") && i + 1 < argc) {
            rate = atoi(argv[++i]);
        } else {
            usage(argv[0]);
            return 2;
        }
    }

    if (rate == 44100)
        value = FRANK_DEFAULT_FS_44100;
    else if (rate == 48000)
        value = FRANK_DEFAULT_FS_48000;
    else {
        usage(argv[0]);
        return 2;
    }

    puts("Frank default-FS probe v1 -- M16.R.0257");
    printf("[plan] snk_MainDisp component=%u selector=0x%08" PRIx32
           " rate=%d default_fs=%" PRIu32 " scalar-size=4\n",
           (unsigned)FRANK_MAINDISP_COMPONENT,
           (uint32_t)FRANK_SEL_SE_DEFAULT_FS,
           rate, value);

    if (init_runtime(&rt) != 0)
        goto out;

    if (frank_rm_set_scalar(&rt,
                            (uint16_t)FRANK_MAINDISP_COMPONENT,
                            FRANK_SEL_SE_DEFAULT_FS,
                            value,
                            4,
                            &driver_result) != 0) {
        fprintf(stderr,
                "DEFAULT_FS_SET_FAIL transport component=%u selector=0x%08x value=%u driver_result=%d\n",
                (unsigned)FRANK_MAINDISP_COMPONENT,
                (unsigned)FRANK_SEL_SE_DEFAULT_FS,
                (unsigned)value,
                (int)driver_result);
        goto out;
    }

    if (driver_result != 0) {
        fprintf(stderr,
                "DEFAULT_FS_SET_FAIL driver component=%u selector=0x%08x value=%u driver_result=%d\n",
                (unsigned)FRANK_MAINDISP_COMPONENT,
                (unsigned)FRANK_SEL_SE_DEFAULT_FS,
                (unsigned)value,
                (int)driver_result);
        goto out;
    }

    printf("DEFAULT_FS_SET_PASS component=0 selector=0x00200152 rate=%d value=%u driver_result=0\n",
           rate, (unsigned)value);
    rc = 0;

out:
    frank_rm_close(&rt);
    frank_kmem_close(&rt);
    return rc;
}
