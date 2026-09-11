#ifndef FRANK_V2_COMMON_H
#define FRANK_V2_COMMON_H

#include <stdint.h>
#include <stddef.h>

#define FRANK_PAGE_SIZE 4096U
#define FRANK_PAGE_MASK (~(FRANK_PAGE_SIZE - 1U))
#define FRANK_TASK_TOP  0xC0000000U

#define FRANK_KMEM_DEV "/dev/kmem"
#define FRANK_RM_DEV   "/dev/rm"
#define FRANK_USM_DEV  "/dev/usr_static_mem"

#define FRANK_KMEM_SELECT 0x40046B00UL

#define FRANK_RM_SET 0xC0047204UL
#define FRANK_RM_GET 0xC0047205UL

#define FRANK_AUDIO_DRV_TYPE 0x0044U
#define FRANK_AUDMIX_FIRST_COMPONENT 3U
#define FRANK_AUDMIX_LAST_COMPONENT  10U
#define FRANK_AUDMIX_COUNT 8U

#define FRANK_SEL_GET_STATE 0x00000100U
#define FRANK_SEL_SET_CLIP  0x00000117U
#define FRANK_SEL_GET_WP    0x0000014AU
#define FRANK_SEL_GET_BUF   0x0000014BU
#define FRANK_SEL_SET_POSITION 0x00000118U
#define FRANK_SEL_SET_GAIN     0x0000011EU
#define FRANK_SEL_SET_WP    0x0020016EU
#define FRANK_SEL_CONTROL   0x00200100U
#define FRANK_SEL_SET_MUTE  0x00200105U

#define FRANK_STATE_STOP_RAW   1U
#define FRANK_STATE_PLAY_RAW   4U
#define FRANK_STATE_PAUSE_RAW  6U
#define FRANK_STATE_RESUME_RAW 7U

#define FRANK_PCM_RING_SIZE 0x00020000U
#define FRANK_PCM_RING_MASK (FRANK_PCM_RING_SIZE - 1U)
#define FRANK_PCM_CHUNK     0x00002000U
#define FRANK_PCM_CODEC     3U
#define FRANK_PCM_STEREO_RAW 1U
#define FRANK_PCM_FLAGS_FL16 0x82U

#define FRANK_OSAI_MAP_BSS_OFF 0x0000062CU
#define FRANK_BDP_EFFSND_FIFO_BSS_OFF 0x0007653CU
#define FRANK_BDP_EFFSND_STRM_BSS_OFF 0x00076548U
#define FRANK_BDP_EFFSND_STATE_BSS_OFF 0x00001A00U
#define FRANK_BDP_DATA_SHAREMEM_OFF 0x0000096CU
#define FRANK_SHM_WP_OFF 0x00000412U
#define FRANK_SHM_RP_OFF 0x00000402U
#define FRANK_DSP_RING_BASE 0xFF800000U
#define FRANK_BDP_AUDGET_TEXT_OFF 0x0006E6D8U
#define FRANK_BDP_AUDSET_TEXT_OFF 0x0006FF14U

struct frank_kmem_fake_handle {
    uint32_t list_next;
    uint32_t list_prev;
    uint32_t count;
    uint32_t size;
    uint32_t tail_size;
    uint32_t kva;
};

struct frank_map {
    void *mapping;
    void *target;
    size_t map_len;
    uint32_t target_kva;
    uint32_t target_len;
};

struct frank_osai_map {
    uint32_t user_base0;
    uint32_t kernel_base0;
    uint32_t size0;
    uint32_t user_base1;
    uint32_t kernel_base1;
    uint32_t size1;
};

struct frank_rm_endpoint {
    uint32_t reserved0;
    uint16_t drv_type;
    uint16_t component_id;
    uint32_t reserved8;
};

struct frank_rm_rw {
    struct frank_rm_endpoint ep;
    uint32_t selector;
    void *data;
    uint32_t size;
    void *handler;
    int32_t result;
};

struct frank_effsnd_buf_info {
    uint32_t start;
    uint32_t size;
    uint8_t mode;
    uint8_t reserved[3];
};

struct frank_effsnd_wp_info {
    uint32_t write_offset;
    uint32_t writable_len;
};

struct frank_pcm_desc_raw {
    uint32_t type;
    uint32_t zero04;
    uint32_t zero08;
    uint32_t zero0c;
    uint32_t codec;
    uint32_t buf_sa;
    uint32_t buf_size;
    uint32_t chunk;
    uint32_t channels;
    uint32_t sample_rate;
    uint8_t flags;
    uint8_t pad[3];
};

struct frank_runtime {
    int kmem_fd;
    int rm_fd;
    uint32_t osai_bss;
    uint32_t bdp_bss;
    uint32_t bdp_data;
    uint32_t bdp_text;
    uint32_t aud_get;
    uint32_t aud_set;
    struct frank_osai_map osai;
    uint32_t effsnd_fifo_kva;
    uint32_t effsnd_strm_base_kva;
    uint32_t shm_base;
};

int frank_verify_exact_modules(void);
int frank_read_hex_u32_file(const char *path, uint32_t *out);
int frank_kmem_open(struct frank_runtime *rt);
void frank_kmem_close(struct frank_runtime *rt);
int frank_kmem_map_kva(struct frank_runtime *rt, uint32_t kva, uint32_t len,
                       int writable, uint32_t exact_user_va,
                       struct frank_map *out);
void frank_kmem_unmap(struct frank_map *m);
int frank_read_kernel_u32(struct frank_runtime *rt, uint32_t kva, uint32_t *out);
int frank_read_kernel_bytes(struct frank_runtime *rt, uint32_t kva, void *buf, uint32_t len);

int frank_load_runtime_sections(struct frank_runtime *rt);
int frank_load_osai_map(struct frank_runtime *rt);
int frank_validate_effectsound_globals(struct frank_runtime *rt);
int frank_resolve_audio_handlers(struct frank_runtime *rt);
uint32_t frank_osai_user_to_kernel(const struct frank_osai_map *m, uint32_t uva);
uint32_t frank_osai_kernel_to_user(const struct frank_osai_map *m, uint32_t kva);

int frank_rm_open(struct frank_runtime *rt);
void frank_rm_close(struct frank_runtime *rt);
int frank_rm_get(struct frank_runtime *rt, uint16_t component, uint32_t selector,
                 void *data, uint32_t size, int32_t *driver_result);
int frank_rm_set(struct frank_runtime *rt, uint16_t component, uint32_t selector,
                 void *data, uint32_t size, int32_t *driver_result);
int frank_rm_set_scalar(struct frank_runtime *rt, uint16_t component, uint32_t selector,
                        uint32_t value, uint32_t size, int32_t *driver_result);
int frank_get_raw_state(struct frank_runtime *rt, uint16_t component, uint32_t *state);
int frank_get_internal_effsnd_state(struct frank_runtime *rt, uint16_t component, uint8_t *state);
int frank_get_raw_wp_rp(struct frank_runtime *rt, uint16_t component, uint32_t *wp_out, uint32_t *rp_out);
int frank_get_wp_rp(struct frank_runtime *rt, uint16_t component, uint32_t *wp_out, uint32_t *rp_out);
int frank_choose_stopped_audmix(struct frank_runtime *rt, int requested_sink,
                                uint16_t *component_out, uint32_t *state_out);
int frank_get_effsnd_buffer(struct frank_runtime *rt, uint16_t component,
                           struct frank_effsnd_buf_info *bi);
int frank_validate_effsnd_buffer(struct frank_runtime *rt, uint16_t component,
                                const struct frank_effsnd_buf_info *bi,
                                uint32_t *expected_kva_out);
int frank_get_wp_ex(struct frank_runtime *rt, uint16_t component,
                    struct frank_effsnd_wp_info *wi, uint32_t *raw_writable_out);
int frank_get_wp(struct frank_runtime *rt, uint16_t component,
                 struct frank_effsnd_wp_info *wi);
int frank_wait_ring_drain(struct frank_runtime *rt, uint16_t component,
                          unsigned timeout_ms, unsigned poll_ms,
                          uint32_t *remaining_out);
int frank_set_wp(struct frank_runtime *rt, uint16_t component, uint32_t wp);
int frank_set_control(struct frank_runtime *rt, uint16_t component, uint32_t ctrl);
int frank_set_pcm_desc(struct frank_runtime *rt, uint16_t component,
                       const struct frank_pcm_desc_raw *desc);

int frank_range_free_in_self(uint32_t start, uint32_t len);
const char *frank_state_name(uint32_t raw);

#endif
