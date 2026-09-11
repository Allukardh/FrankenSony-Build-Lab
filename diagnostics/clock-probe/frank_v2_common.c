#define _GNU_SOURCE
#include "frank_v2_common.h"

#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#ifndef FRANK_HOST_SYNTAX_ONLY
_Static_assert(sizeof(void *) == 4, "build this source for ARM32 when targeting Frank");
_Static_assert(sizeof(struct frank_kmem_fake_handle) == 24, "fake kmem handle ABI mismatch");
_Static_assert(sizeof(struct frank_osai_map) == 24, "osai map ABI mismatch");
_Static_assert(sizeof(struct frank_rm_endpoint) == 12, "RM endpoint ABI mismatch");
_Static_assert(sizeof(struct frank_rm_rw) == 32, "RM GET/SET packet ABI mismatch");
_Static_assert(sizeof(struct frank_effsnd_buf_info) == 12, "GET 0x14B payload mismatch");
_Static_assert(sizeof(struct frank_effsnd_wp_info) == 8, "GET 0x14A payload mismatch");
_Static_assert(sizeof(struct frank_pcm_desc_raw) == 44, "SET 0x117 payload mismatch");
#endif

struct module_id {
    const char *path;
    const char *name;
    uint8_t id[20];
};

static const struct module_id exact_modules[] = {
    { "/lib/modules/2.6.35/BDP/kmem.ko", "kmem.ko",
      {0x48,0x9c,0xd3,0xc3,0x31,0xe8,0x0a,0xa1,0xb1,0x7a,0xef,0x95,0x13,0xb0,0x0b,0xae,0x07,0xef,0x8b,0xe3} },
    { "/lib/modules/2.6.35/BDP/osai.ko", "osai.ko",
      {0x32,0xcd,0xab,0xab,0x6d,0x05,0x1d,0x4b,0xb4,0xf1,0x84,0x62,0xb3,0x96,0xdf,0x77,0xda,0x70,0x73,0xfe} },
    { "/lib/modules/2.6.35/BDP/rm.ko", "rm.ko",
      {0x46,0xeb,0xf4,0x53,0xd0,0x0f,0xa4,0x63,0x7b,0x0e,0xd8,0x01,0xdd,0xd9,0x36,0xfd,0x79,0x74,0x3f,0x7c} },
    { "/lib/modules/2.6.35/BDP/bdpdrv.ko", "bdpdrv.ko",
      {0x43,0xc9,0xb3,0xc0,0x54,0x40,0xbd,0x60,0xcc,0xee,0x11,0x9c,0xf0,0x0d,0x81,0x00,0x88,0x66,0x4b,0x1c} }
};

static int read_exact(int fd, void *buf, size_t n)
{
    uint8_t *p = (uint8_t *)buf;
    size_t done = 0;
    while (done < n) {
        ssize_t r = read(fd, p + done, n - done);
        if (r == 0) return -1;
        if (r < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        done += (size_t)r;
    }
    return 0;
}

static int verify_build_id(const struct module_id *m)
{
    uint8_t h[0x58];
    int fd = open(m->path, O_RDONLY);
    if (fd < 0) {
        fprintf(stderr, "[identity] cannot open %s: %s\n", m->path, strerror(errno));
        return -1;
    }
    if (read_exact(fd, h, sizeof(h)) != 0) {
        fprintf(stderr, "[identity] short read: %s\n", m->path);
        close(fd);
        return -1;
    }
    close(fd);
    if (memcmp(h, "\x7f" "ELF", 4) || h[4] != 1 || h[5] != 1 || h[18] != 0x28 || h[19] != 0x00) {
        fprintf(stderr, "[identity] %s is not expected ARM32 LE ELF\n", m->name);
        return -1;
    }
    if (h[0x34] != 4 || h[0x38] != 20 || h[0x3c] != 3 || memcmp(h + 0x40, "GNU\0", 4) ||
        memcmp(h + 0x44, m->id, 20)) {
        fprintf(stderr, "[identity] BUILD-ID MISMATCH: %s (refusing firmware-specific ABI)\n", m->name);
        return -1;
    }
    printf("[identity] %-10s M16.R.0257 build-id OK\n", m->name);
    return 0;
}

int frank_verify_exact_modules(void)
{
    size_t i;
    for (i = 0; i < sizeof(exact_modules)/sizeof(exact_modules[0]); i++)
        if (verify_build_id(&exact_modules[i]) != 0) return -1;
    return 0;
}

static int hexval(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

int frank_read_hex_u32_file(const char *path, uint32_t *out)
{
    char b[64];
    ssize_t n;
    uint32_t v = 0;
    int saw = 0;
    size_t i = 0;
    int fd = open(path, O_RDONLY);
    if (fd < 0) return -1;
    n = read(fd, b, sizeof(b)-1);
    close(fd);
    if (n <= 0) return -1;
    b[n] = 0;
    while (i < (size_t)n && (b[i] == ' ' || b[i] == '\t' || b[i] == '\n' || b[i] == '\r')) i++;
    if (i + 2 <= (size_t)n && b[i] == '0' && (b[i+1] == 'x' || b[i+1] == 'X')) i += 2;
    for (; i < (size_t)n; i++) {
        int h = hexval((unsigned char)b[i]);
        if (h < 0) break;
        saw = 1;
        v = (v << 4) | (uint32_t)h;
    }
    if (!saw) return -1;
    *out = v;
    return 0;
}

int frank_kmem_open(struct frank_runtime *rt)
{
    if (rt->kmem_fd >= 0) return 0;
    rt->kmem_fd = open(FRANK_KMEM_DEV, O_RDWR);
    if (rt->kmem_fd < 0) {
        fprintf(stderr, "open %s: %s\n", FRANK_KMEM_DEV, strerror(errno));
        return -1;
    }
    return 0;
}

void frank_kmem_close(struct frank_runtime *rt)
{
    if (rt && rt->kmem_fd >= 0) close(rt->kmem_fd);
    if (rt) rt->kmem_fd = -1;
}

static uint32_t page_down(uint32_t v) { return v & FRANK_PAGE_MASK; }
static uint32_t page_up(uint32_t v) { return (v + FRANK_PAGE_SIZE - 1U) & FRANK_PAGE_MASK; }

static int frank_cacheflush_user(const void *start, const void *end)
{
#if defined(__arm__) && !defined(FRANK_HOST_SYNTAX_ONLY)
    register long r0 __asm__("r0") = (long)(uintptr_t)start;
    register long r1 __asm__("r1") = (long)(uintptr_t)end;
    register long r2 __asm__("r2") = 0;
    register long r7 __asm__("r7") = 0x000f0002L;
    __asm__ volatile("svc #0" : "+r"(r0) : "r"(r1), "r"(r2), "r"(r7) : "memory", "cc");
    return (int)r0;
#else
    (void)start; (void)end;
    return 0;
#endif
}

int frank_range_free_in_self(uint32_t start, uint32_t len)
{
    char line[512];
    FILE *f;
    uint32_t end;
    if (!len || start + len < start) return 0;
    end = start + len;
    f = fopen("/proc/self/maps", "r");
    if (!f) return 0;
    while (fgets(line, sizeof(line), f)) {
        unsigned long a, b;
        if (sscanf(line, "%lx-%lx", &a, &b) == 2) {
            if ((uint32_t)b > start && (uint32_t)a < end) {
                fclose(f);
                return 0;
            }
        }
    }
    fclose(f);
    return 1;
}

int frank_kmem_map_kva(struct frank_runtime *rt, uint32_t kva, uint32_t len,
                       int writable, uint32_t exact_user_va,
                       struct frank_map *out)
{
    struct frank_kmem_fake_handle fake;
    uint32_t off, map_len, want_base = 0;
    void *addr = NULL, *p;
    int prot = PROT_READ;
    int flags = MAP_SHARED;

    memset(out, 0, sizeof(*out));
    if (frank_kmem_open(rt) != 0 || kva == 0 || len == 0 || kva + len < kva) return -1;
    if (writable) prot |= PROT_WRITE;

    off = kva & (FRANK_PAGE_SIZE - 1U);
    map_len = page_up(off + len);
    if (map_len == 0) return -1;

    if (exact_user_va) {
        if ((exact_user_va & (FRANK_PAGE_SIZE - 1U)) != off) {
            fprintf(stderr, "[kmem] VA/KVA page offsets differ: u=%08" PRIx32 " k=%08" PRIx32 "\n",
                    exact_user_va, kva);
            return -1;
        }
        want_base = page_down(exact_user_va);
        if (want_base >= FRANK_TASK_TOP || want_base + map_len < want_base || want_base + map_len > FRANK_TASK_TOP) {
            fprintf(stderr, "[kmem] requested fixed userspace map outside ARM task range\n");
            return -1;
        }
        if (!frank_range_free_in_self(want_base, map_len)) {
            fprintf(stderr, "[kmem] requested Sony VA already overlaps this process; refusing exact map\n");
            return -1;
        }
        addr = (void *)(uintptr_t)want_base;
    }

    memset(&fake, 0, sizeof(fake));
    fake.size = len;
    fake.kva = kva;
    __sync_synchronize();
    if (frank_cacheflush_user(&fake, (const uint8_t *)&fake + sizeof(fake)) != 0) {
        fprintf(stderr, "[kmem] ARM cacheflush(fake-handle) failed; refusing\n");
        return -1;
    }
    __sync_synchronize();
    if (ioctl(rt->kmem_fd, FRANK_KMEM_SELECT, (unsigned long)(uintptr_t)&fake) != 0) {
        fprintf(stderr, "[kmem] select fake handle failed: %s\n", strerror(errno));
        return -1;
    }
    p = mmap(addr, map_len, prot, flags, rt->kmem_fd, 0);
    if (ioctl(rt->kmem_fd, FRANK_KMEM_SELECT, 0UL) != 0) {
        fprintf(stderr, "[kmem] failed to clear selected fake handle: %s\n", strerror(errno));
        if (p != MAP_FAILED) munmap(p, map_len);
        return -1;
    }
    if (p == MAP_FAILED) {
        fprintf(stderr, "[kmem] mmap kva=%08" PRIx32 " len=%x failed: %s\n", kva, len, strerror(errno));
        return -1;
    }
    out->mapping = p;
    out->target = (uint8_t *)p + off;
    out->map_len = map_len;
    out->target_kva = kva;
    out->target_len = len;
    if (exact_user_va && (uint32_t)(uintptr_t)out->target != exact_user_va) {
        fprintf(stderr, "[kmem] kernel did not honor exact Sony VA hint; unmapping/refusing\n");
        munmap(p, map_len);
        memset(out, 0, sizeof(*out));
        return -1;
    }
    return 0;
}

void frank_kmem_unmap(struct frank_map *m)
{
    if (!m) return;
    if (m->mapping && m->map_len) munmap(m->mapping, m->map_len);
    memset(m, 0, sizeof(*m));
}

int frank_read_kernel_bytes(struct frank_runtime *rt, uint32_t kva, void *buf, uint32_t len)
{
    struct frank_map m;
    if (frank_kmem_map_kva(rt, kva, len, 0, 0, &m) != 0) return -1;
    memcpy(buf, m.target, len);
    frank_kmem_unmap(&m);
    return 0;
}

int frank_read_kernel_u32(struct frank_runtime *rt, uint32_t kva, uint32_t *out)
{
    return frank_read_kernel_bytes(rt, kva, out, 4);
}

int frank_load_runtime_sections(struct frank_runtime *rt)
{
    if (frank_read_hex_u32_file("/sys/module/osai/sections/.bss", &rt->osai_bss) != 0 ||
        frank_read_hex_u32_file("/sys/module/bdpdrv/sections/.bss", &rt->bdp_bss) != 0 ||
        frank_read_hex_u32_file("/sys/module/bdpdrv/sections/.data", &rt->bdp_data) != 0 ||
        frank_read_hex_u32_file("/sys/module/bdpdrv/sections/.text", &rt->bdp_text) != 0) {
        fprintf(stderr, "[sections] cannot read exact module sections\n");
        return -1;
    }
    printf("[sections] osai.bss=%08" PRIx32 " bdp.bss=%08" PRIx32 " data=%08" PRIx32 " text=%08" PRIx32 "\n",
           rt->osai_bss, rt->bdp_bss, rt->bdp_data, rt->bdp_text);
    return 0;
}

int frank_load_osai_map(struct frank_runtime *rt)
{
    if (!rt || !rt->osai_bss) return -1;
    if (frank_read_kernel_bytes(rt, rt->osai_bss + FRANK_OSAI_MAP_BSS_OFF,
                                &rt->osai, sizeof(rt->osai)) != 0) return -1;
    printf("[osai] u0=%08" PRIx32 " k0=%08" PRIx32 " size0=%08" PRIx32
           " u1=%08" PRIx32 " k1=%08" PRIx32 " size1=%08" PRIx32 "\n",
           rt->osai.user_base0, rt->osai.kernel_base0, rt->osai.size0,
           rt->osai.user_base1, rt->osai.kernel_base1, rt->osai.size1);
    if (!rt->osai.size0 || !rt->osai.size1) return -1;
    return 0;
}

uint32_t frank_osai_user_to_kernel(const struct frank_osai_map *m, uint32_t uva)
{
    if (!m) return 0;
    if (uva >= m->user_base0 && uva - m->user_base0 < m->size0)
        return m->kernel_base0 + (uva - m->user_base0);
    if (uva >= m->user_base1 && uva - m->user_base1 < m->size1)
        return m->kernel_base1 + (uva - m->user_base1);
    return 0;
}

uint32_t frank_osai_kernel_to_user(const struct frank_osai_map *m, uint32_t kva)
{
    if (!m) return 0;
    if (kva >= m->kernel_base0 && kva - m->kernel_base0 < m->size0)
        return m->user_base0 + (kva - m->kernel_base0);
    if (kva >= m->kernel_base1 && kva - m->kernel_base1 < m->size1)
        return m->user_base1 + (kva - m->kernel_base1);
    return 0;
}

int frank_validate_effectsound_globals(struct frank_runtime *rt)
{
    uint32_t fifo = 0, stream = 0;
    if (!rt || !rt->bdp_bss) return -1;
    if (frank_read_kernel_u32(rt, rt->bdp_bss + FRANK_BDP_EFFSND_FIFO_BSS_OFF, &fifo) != 0 ||
        frank_read_kernel_u32(rt, rt->bdp_bss + FRANK_BDP_EFFSND_STRM_BSS_OFF, &stream) != 0) return -1;
    rt->effsnd_fifo_kva = fifo;
    rt->effsnd_strm_base_kva = stream;
    printf("[effsnd] fifo=%08" PRIx32 " stream=%08" PRIx32 "\n", fifo, stream);
    return (fifo && stream) ? 0 : -1;
}

int frank_resolve_audio_handlers(struct frank_runtime *rt)
{
    if (!rt || !rt->bdp_text) return -1;
    rt->aud_get = rt->bdp_text + FRANK_BDP_AUDGET_TEXT_OFF;
    rt->aud_set = rt->bdp_text + FRANK_BDP_AUDSET_TEXT_OFF;
    printf("[handlers] _AudGet=%08" PRIx32 " _AudSet=%08" PRIx32 "\n", rt->aud_get, rt->aud_set);
    return 0;
}

int frank_rm_open(struct frank_runtime *rt)
{
    if (!rt) return -1;
    if (rt->rm_fd >= 0) return 0;
    rt->rm_fd = open(FRANK_RM_DEV, O_RDWR);
    if (rt->rm_fd < 0) {
        fprintf(stderr, "open %s: %s\n", FRANK_RM_DEV, strerror(errno));
        return -1;
    }
    return 0;
}

void frank_rm_close(struct frank_runtime *rt)
{
    if (rt && rt->rm_fd >= 0) close(rt->rm_fd);
    if (rt) rt->rm_fd = -1;
}

static int frank_rm_rw_common(struct frank_runtime *rt, int is_set, uint16_t component,
                              uint32_t selector, void *data, uint32_t size, int32_t *driver_result)
{
    struct frank_rm_rw rw;
    unsigned long cmd = is_set ? FRANK_RM_SET : FRANK_RM_GET;
    if (!rt || frank_rm_open(rt) != 0 || !data || !size) return -1;
    memset(&rw, 0, sizeof(rw));
    rw.ep.drv_type = FRANK_AUDIO_DRV_TYPE;
    rw.ep.component_id = component;
    rw.selector = selector;
    rw.data = data;
    rw.size = size;
    rw.handler = (void *)(uintptr_t)(is_set ? rt->aud_set : rt->aud_get);
    if (ioctl(rt->rm_fd, cmd, &rw) != 0) {
        fprintf(stderr, "[rm] ioctl %s sel=%08" PRIx32 " failed: %s\n",
                is_set ? "SET" : "GET", selector, strerror(errno));
        return -1;
    }
    if (driver_result) *driver_result = rw.result;
    if (rw.result != 0) {
        fprintf(stderr, "[rm] driver %s sel=%08" PRIx32 " result=%d\n",
                is_set ? "SET" : "GET", selector, rw.result);
        return -1;
    }
    return 0;
}

int frank_rm_get(struct frank_runtime *rt, uint16_t component, uint32_t selector,
                 void *data, uint32_t size, int32_t *driver_result)
{
    return frank_rm_rw_common(rt, 0, component, selector, data, size, driver_result);
}

int frank_rm_set(struct frank_runtime *rt, uint16_t component, uint32_t selector,
                 void *data, uint32_t size, int32_t *driver_result)
{
    return frank_rm_rw_common(rt, 1, component, selector, data, size, driver_result);
}

int frank_rm_set_scalar(struct frank_runtime *rt, uint16_t component, uint32_t selector,
                        uint32_t value, uint32_t size, int32_t *driver_result)
{
    struct frank_rm_rw rw;
    if (!rt || frank_rm_open(rt) != 0) return -1;
    memset(&rw, 0, sizeof(rw));
    rw.ep.drv_type = FRANK_AUDIO_DRV_TYPE;
    rw.ep.component_id = component;
    rw.selector = selector;
    rw.data = (void *)(uintptr_t)value;
    rw.size = size;
    rw.handler = (void *)(uintptr_t)rt->aud_set;
    if (ioctl(rt->rm_fd, FRANK_RM_SET, &rw) != 0) {
        fprintf(stderr, "[rm] ioctl SET(scalar) sel=%08" PRIx32 " failed: %s\n", selector, strerror(errno));
        return -1;
    }
    if (driver_result) *driver_result = rw.result;
    if (rw.result != 0) {
        fprintf(stderr, "[rm] driver SET(scalar) sel=%08" PRIx32 " result=%d\n", selector, rw.result);
        return -1;
    }
    return 0;
}

int frank_get_raw_state(struct frank_runtime *rt, uint16_t component, uint32_t *state)
{
    int32_t dr = 0;
    if (!state) return -1;
    return frank_rm_get(rt, component, FRANK_SEL_GET_STATE, state, 4, &dr);
}

int frank_get_internal_effsnd_state(struct frank_runtime *rt, uint16_t component, uint8_t *state)
{
    if (!rt || !state || component < FRANK_AUDMIX_FIRST_COMPONENT ||
        component > FRANK_AUDMIX_LAST_COMPONENT || !rt->bdp_bss) return -1;
    return frank_read_kernel_bytes(rt,
        rt->bdp_bss + FRANK_BDP_EFFSND_STATE_BSS_OFF + (uint32_t)component, state, 1);
}

int frank_get_raw_wp_rp(struct frank_runtime *rt, uint16_t component, uint32_t *wp_out, uint32_t *rp_out)
{
    if (!rt || !wp_out || !rp_out || component < FRANK_AUDMIX_FIRST_COMPONENT ||
        component > FRANK_AUDMIX_LAST_COMPONENT || !rt->bdp_data) return -1;
    if (!rt->shm_base) {
        uint32_t base;
        if (frank_read_kernel_u32(rt, rt->bdp_data + FRANK_BDP_DATA_SHAREMEM_OFF, &base) != 0)
            return -1;
        rt->shm_base = base;
    }
    if (frank_read_kernel_u32(rt, rt->shm_base + FRANK_SHM_WP_OFF, wp_out) != 0) return -1;
    if (frank_read_kernel_u32(rt, rt->shm_base + FRANK_SHM_RP_OFF, rp_out) != 0) return -1;
    return 0;
}

int frank_get_wp_rp(struct frank_runtime *rt, uint16_t component, uint32_t *wp_out, uint32_t *rp_out)
{
    struct frank_effsnd_wp_info wi;
    int32_t dr;
    if (!rt || !wp_out || !rp_out) return -1;
    memset(&wi, 0, sizeof(wi));
    if (frank_rm_get(rt, component, FRANK_SEL_GET_WP, &wi, sizeof(wi), &dr) != 0) return -1;
    if (wi.write_offset >= FRANK_PCM_RING_SIZE) return -1;
    *wp_out = wi.write_offset;
    *rp_out = wi.writable_len - FRANK_DSP_RING_BASE - (FRANK_PCM_RING_SIZE - 4U) + wi.write_offset;
    if (*rp_out >= FRANK_PCM_RING_SIZE) return -1;
    return 0;
}

const char *frank_state_name(uint32_t raw)
{
    switch(raw) {
    case 1: return "STOP";
    case 4: return "PLAY";
    case 6: return "PAUSE";
    case 7: return "RESUME/PLAY";
    case 2: return "RAW-2";
    case 3: return "RAW-3";
    case 5: return "RAW-5";
    default: return "UNKNOWN";
    }
}

int frank_choose_stopped_audmix(struct frank_runtime *rt, int requested_sink,
                                uint16_t *component_out, uint32_t *state_out)
{
    int s;
    if (requested_sink >= 0) {
        uint16_t c=(uint16_t)(FRANK_AUDMIX_FIRST_COMPONENT+requested_sink);
        uint32_t st;
        if (frank_get_raw_state(rt,c,&st)!=0) return -1;
        printf("[state] AudMixSnd_%d component=%u raw=%u (%s)\n",requested_sink,c,st,frank_state_name(st));
        if (st==FRANK_STATE_STOP_RAW) { *component_out=c; if(state_out)*state_out=st; return 0; }
    } else {
        for(s=0;s<(int)FRANK_AUDMIX_COUNT;s++) {
            uint16_t c=(uint16_t)(FRANK_AUDMIX_FIRST_COMPONENT+s); uint32_t st;
            if(frank_get_raw_state(rt,c,&st)!=0)continue;
            printf("[state] AudMixSnd_%d component=%u raw=%u (%s)\n",s,c,st,frank_state_name(st));
            if(st==FRANK_STATE_STOP_RAW){*component_out=c;if(state_out)*state_out=st;return 0;}
        }
    }
    fprintf(stderr,"[state] no requested/free STOP AudMix sink; refusing\n");
    return -1;
}

int frank_get_effsnd_buffer(struct frank_runtime *rt, uint16_t component,
                           struct frank_effsnd_buf_info *bi)
{
    int32_t dr=0;
    if(!bi)return -1;memset(bi,0,sizeof(*bi));
    return frank_rm_get(rt,component,FRANK_SEL_GET_BUF,bi,sizeof(*bi),&dr);
}

int frank_validate_effsnd_buffer(struct frank_runtime *rt,uint16_t component,
                                const struct frank_effsnd_buf_info *bi,
                                uint32_t *expected_kva_out)
{
    uint32_t expected;
    if(!rt||!bi||component<FRANK_AUDMIX_FIRST_COMPONENT||component>FRANK_AUDMIX_LAST_COMPONENT)return -1;
    expected=rt->effsnd_strm_base_kva+(uint32_t)(component-FRANK_AUDMIX_FIRST_COMPONENT)*FRANK_PCM_RING_SIZE;
    if(bi->size!=FRANK_PCM_RING_SIZE||bi->mode!=0){fprintf(stderr,"[buffer] unexpected size/mode\n");return -1;}
    if(frank_osai_user_to_kernel(&rt->osai,bi->start)!=expected){fprintf(stderr,"[buffer] translated KVA mismatch\n");return -1;}
    if(expected_kva_out)*expected_kva_out=expected;return 0;
}

int frank_get_wp_ex(struct frank_runtime *rt,uint16_t component,
                    struct frank_effsnd_wp_info *wi,uint32_t *raw_writable_out)
{
    int32_t dr=0;uint32_t raw,logical;
    if(!wi)return -1;memset(wi,0,sizeof(*wi));
    if(frank_rm_get(rt,component,FRANK_SEL_GET_WP,wi,sizeof(*wi),&dr)!=0)return -1;
    raw=wi->writable_len;logical=raw&FRANK_PCM_RING_MASK;
    if(raw_writable_out)*raw_writable_out=raw;
    if(wi->write_offset>=FRANK_PCM_RING_SIZE||(wi->write_offset&3U)||(raw&3U)||raw>FRANK_PCM_RING_SIZE-4U||raw!=logical){fprintf(stderr,"[wp] invalid GET0x14A wp=%08"PRIx32" raw_writable=%08"PRIx32" logical=%08"PRIx32"\n",wi->write_offset,raw,logical);return -1;}
    wi->writable_len=logical;return 0;
}

int frank_get_wp(struct frank_runtime *rt,uint16_t component,
                 struct frank_effsnd_wp_info *wi)
{return frank_get_wp_ex(rt,component,wi,NULL);}

int frank_wait_ring_drain(struct frank_runtime *rt,uint16_t component,
                          unsigned timeout_ms,unsigned poll_ms,
                          uint32_t *remaining_out)
{
    unsigned elapsed=0;struct frank_effsnd_wp_info wi;uint32_t rem=0;
    do{if(frank_get_wp(rt,component,&wi)!=0)return -1;rem=(FRANK_PCM_RING_SIZE-4U)-wi.writable_len;if(rem==0)break;{struct timespec t={(time_t)(poll_ms/1000U),(long)(poll_ms%1000U)*1000000L};nanosleep(&t,0);}elapsed+=poll_ms;}while(elapsed<timeout_ms);
    if(remaining_out)*remaining_out=rem;
    return rem==0?0:1;
}

int frank_set_wp(struct frank_runtime *rt,uint16_t component,uint32_t wp)
{
    int32_t dr=0;if(wp>=FRANK_PCM_RING_SIZE||(wp&3U))return -1;
    return frank_rm_set_scalar(rt,component,FRANK_SEL_SET_WP,wp,4,&dr);
}

int frank_set_control(struct frank_runtime *rt,uint16_t component,uint32_t ctrl)
{
    int32_t dr=0;return frank_rm_set_scalar(rt,component,FRANK_SEL_CONTROL,ctrl,4,&dr);
}

int frank_set_pcm_desc(struct frank_runtime *rt,uint16_t component,
                       const struct frank_pcm_desc_raw *desc)
{
    int32_t dr=0;if(!desc)return -1;return frank_rm_set(rt,component,FRANK_SEL_SET_CLIP,(void*)desc,sizeof(*desc),&dr);
}
