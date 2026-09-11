#define _POSIX_C_SOURCE 200809L
#include "frank_v2_common.h"
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define FRANK_MAINDISP_COMPONENT          0U
#define FRANK_SEL_SE_DEFAULT_FS          0x00200152U
#define FRANK_DEFAULT_FS_44100           4U
#define FRANK_DEFAULT_FS_48000           5U

#define FRANK_BDP_EFFSND_SETTINGEX_BSS_OFF 0x00001B00U
#define FRANK_EFFSND_SETTINGEX_ENTRY_SIZE  0x34U
#define FRANK_EFFSND_FLASHLITE_BYTE_OFF    0x31U

static void sleep_ms(unsigned ms){struct timespec t={(long)(ms/1000U),(long)(ms%1000U)*1000000L};nanosleep(&t,0);}

static int read_fl_flag(struct frank_runtime *rt,uint16_t comp,uint8_t *flag){
  uint32_t kva;if(!rt||!flag||comp>14U)return -1;
  kva=rt->bdp_bss+FRANK_BDP_EFFSND_SETTINGEX_BSS_OFF+(uint32_t)comp*FRANK_EFFSND_SETTINGEX_ENTRY_SIZE+FRANK_EFFSND_FLASHLITE_BYTE_OFF;
  return frank_read_kernel_bytes(rt,kva,flag,1);
}
static int get_wp_raw(struct frank_runtime *rt,uint16_t comp,struct frank_effsnd_wp_info *wi){int32_t dr=0;if(!wi)return -1;memset(wi,0,sizeof(*wi));return frank_rm_get(rt,comp,FRANK_SEL_GET_WP,wi,sizeof(*wi),&dr);}
static void swap_le16_to_be16(uint8_t *p,uint32_t n){uint32_t i;for(i=0;i+1<n;i+=2){uint8_t a=p[i];p[i]=p[i+1];p[i+1]=a;}}
static void ring_copy(uint8_t *ring,uint32_t wp,const uint8_t *src,uint32_t n){uint32_t first=FRANK_PCM_RING_SIZE-wp;if(n<=first)memcpy(ring+wp,src,n);else{memcpy(ring+wp,src,first);memcpy(ring,src+first,n-first);}}

/* Read up to n bytes, accumulating pipe fragments. Returns bytes read, 0=EOF, -1=error. */
static int read_chunk(uint8_t *p,uint32_t n){uint32_t done=0;while(done<n){ssize_t r=read(0,p+done,n-done);if(r==0)break;if(r<0){if(errno==EINTR)continue;return -1;}done+=(uint32_t)r;}return (int)done;}
static void usage(const char*p){fprintf(stderr,"Usage: %s --yes-really-write-audio [--sink 0..7] [--rate 44100|48000]\n",p);}

int main(int argc,char **argv){
  struct frank_runtime rt;struct frank_effsnd_buf_info bi,bi2;struct frank_map ringmap;struct frank_pcm_desc_raw desc;
  struct frank_effsnd_wp_info wi;uint8_t pcm[FRANK_PCM_CHUNK];uint16_t comp=0;uint32_t st,kva,kva2,ctrl,gain=0x2000;
  uint32_t input_bytes=0,published_bytes=0;int requested=-1,rate=44100,armed=0,configured=0,playing=0,rc=1,i;int32_t dr=0;
  memset(&rt,0,sizeof(rt));rt.kmem_fd=-1;rt.rm_fd=-1;memset(&ringmap,0,sizeof(ringmap));
  for(i=1;i<argc;i++){if(!strcmp(argv[i],"--yes-really-write-audio"))armed=1;else if(!strcmp(argv[i],"--sink")&&i+1<argc)requested=atoi(argv[++i]);else if(!strcmp(argv[i],"--rate")&&i+1<argc)rate=atoi(argv[++i]);else{usage(argv[0]);return 2;}}
  if(!armed||requested<-1||requested>7||(rate!=44100&&rate!=48000)){usage(argv[0]);return 2;}
  puts("Frank AirPlay feeder v4B -- stdin S16_LE stereo -> Sony FL BE16 -- native default-FS -- M16.R.0257");
  printf("[input] expecting %d Hz stereo S16_LE from Shairport stdout\n",rate);
  if(frank_verify_exact_modules()!=0||frank_load_runtime_sections(&rt)!=0||frank_kmem_open(&rt)!=0||frank_load_osai_map(&rt)!=0||frank_validate_effectsound_globals(&rt)!=0||frank_resolve_audio_handlers(&rt)!=0||frank_rm_open(&rt)!=0)goto out;
  {
    uint32_t default_fs=(rate==44100)?FRANK_DEFAULT_FS_44100:FRANK_DEFAULT_FS_48000;
    dr=-1;
    if(frank_rm_set_scalar(&rt,(uint16_t)FRANK_MAINDISP_COMPONENT,FRANK_SEL_SE_DEFAULT_FS,default_fs,4,&dr)!=0){
      fprintf(stderr,"[default-fs] transport failure component=0 selector=0x00200152 value=%u\n",(unsigned)default_fs);goto out;
    }
    if(dr!=0){fprintf(stderr,"[default-fs] driver failure=%d value=%u\n",(int)dr,(unsigned)default_fs);goto out;}
    printf("SONY_DEFAULT_FS_PASS component=0 selector=0x00200152 rate=%d value=%u driver_result=0\n",rate,(unsigned)default_fs);
  }
  if(frank_choose_stopped_audmix(&rt,requested,&comp,&st)!=0)goto out;
  if(frank_get_raw_state(&rt,comp,&st)!=0||st!=FRANK_STATE_STOP_RAW){fprintf(stderr,"[state] not STOP before GET0x14B; REFUSE\n");goto out;}
  if(frank_get_effsnd_buffer(&rt,comp,&bi)!=0||frank_get_raw_state(&rt,comp,&st)!=0||st!=FRANK_STATE_STOP_RAW||frank_validate_effsnd_buffer(&rt,comp,&bi,&kva)!=0)goto out;
  if(frank_kmem_map_kva(&rt,kva,bi.size,1,bi.start,&ringmap)!=0)goto out;
  printf("[ring] U=%08"PRIx32" K=%08"PRIx32" size=%08"PRIx32"\n",bi.start,kva,bi.size);

  memset(&desc,0,sizeof(desc));desc.type=2;desc.codec=FRANK_PCM_CODEC;desc.buf_sa=bi.start;desc.buf_size=FRANK_PCM_RING_SIZE;desc.chunk=FRANK_PCM_CHUNK;desc.channels=FRANK_PCM_STEREO_RAW;desc.sample_rate=(uint32_t)rate;desc.flags=FRANK_PCM_FLAGS_FL16;
  configured=1;if(frank_set_pcm_desc(&rt,comp,&desc)!=0)goto cleanup;
  {uint8_t fl=0xff;if(read_fl_flag(&rt,comp,&fl)!=0||fl!=1U){fprintf(stderr,"[fl] flag after SET117 is %u; REFUSE\n",(unsigned)fl);goto cleanup;}printf("[fl] SET117 flags=0x82, flag=%u\n",(unsigned)fl);}

  /* v3H baseline: NO SET0x118. Rearm pointer coordinates with the proven second GET0x14B. */
  memset(&bi2,0,sizeof(bi2));
  if(frank_get_raw_state(&rt,comp,&st)!=0||st!=FRANK_STATE_STOP_RAW||frank_get_effsnd_buffer(&rt,comp,&bi2)!=0||frank_get_raw_state(&rt,comp,&st)!=0||st!=FRANK_STATE_STOP_RAW||frank_validate_effsnd_buffer(&rt,comp,&bi2,&kva2)!=0)goto cleanup;
  if(bi2.start!=bi.start||bi2.size!=FRANK_PCM_RING_SIZE||bi2.mode!=0||kva2!=kva){fprintf(stderr,"[post14b] identity changed; REFUSE\n");goto cleanup;}
  {uint8_t fl=0xff;if(read_fl_flag(&rt,comp,&fl)!=0||fl!=1U){fprintf(stderr,"[post14b] FL lost; REFUSE\n");goto cleanup;}}
  if(get_wp_raw(&rt,comp,&wi)!=0||wi.write_offset!=0U||wi.writable_len!=FRANK_PCM_RING_SIZE-4U){fprintf(stderr,"[post14b] WP/WL domain gate failed: wp=%08"PRIx32" wl=%08"PRIx32"\n",wi.write_offset,wi.writable_len);goto cleanup;}
  puts("POST_FL_14B_DOMAIN_GATE_PASS");
  if(frank_rm_set(&rt,comp,FRANK_SEL_SET_GAIN,&gain,4,&dr)!=0){fprintf(stderr,"[gain] failed\n");goto cleanup;}

  /* Preload exactly the proven near-full ring, but with real PCM from stdin. */
  {
    uint32_t off=0,n0=FRANK_PCM_RING_SIZE-4U;
    printf("[preload] waiting for 0x%05"PRIx32" bytes of real PCM...\n",n0);
    while(off<n0){uint32_t n=FRANK_PCM_CHUNK;if(n>n0-off)n=n0-off;int rr=read_chunk(pcm,n);if(rr!=(int)n){fprintf(stderr,"[preload] stdin ended before first PLAY (%d/%u)\n",rr,(unsigned)n);goto cleanup;}input_bytes+=n;swap_le16_to_be16(pcm,n);memcpy((uint8_t*)ringmap.target+off,pcm,n);off+=n;}
    __sync_synchronize();if(frank_set_wp(&rt,comp,n0)!=0)goto cleanup;published_bytes+=n0;
    if(get_wp_raw(&rt,comp,&wi)!=0||wi.write_offset!=n0||wi.writable_len!=0U){fprintf(stderr,"[preload] post-WP gate failed\n");goto cleanup;}
    ctrl=FRANK_STATE_PLAY_RAW;if(frank_set_control(&rt,comp,ctrl)!=0)goto cleanup;playing=1;
    printf("AIRPLAY_PCM_PLAY_START rate=%d preload_bytes=%u\n",rate,(unsigned)published_bytes);
  }

  /* Continuous producer: each Shairport block is converted LE16->BE16 and published only when the DSP reports enough writable space. */
  {
    uint32_t chunks=0;
    for(;;){
      int rr=read_chunk(pcm,FRANK_PCM_CHUNK);if(rr==0){puts("[stdin] clean EOF");rc=0;break;}if(rr<0){fprintf(stderr,"[stdin] read error\n");break;}if((rr&3)!=0){fprintf(stderr,"[stdin] non-frame-aligned tail=%d; REFUSE\n",rr);break;}
      {uint32_t n=(uint32_t)rr;input_bytes+=n;swap_le16_to_be16(pcm,n);
      for(;;){uint32_t raw,logical;if(get_wp_raw(&rt,comp,&wi)!=0)goto cleanup;raw=wi.writable_len;logical=raw&FRANK_PCM_RING_MASK;if(wi.write_offset>=FRANK_PCM_RING_SIZE||(wi.write_offset&3U)||(raw&3U)||raw>FRANK_PCM_RING_SIZE-4U||raw!=logical){fprintf(stderr,"[stream] WP/WL domain mismatch wp=%08"PRIx32" rawWL=%08"PRIx32"\n",wi.write_offset,raw);goto cleanup;}if(raw>=n)break;sleep_ms(2);}
      {uint32_t wp=wi.write_offset,newwp=(wp+n)%FRANK_PCM_RING_SIZE;ring_copy((uint8_t*)ringmap.target,wp,pcm,n);__sync_synchronize();if(frank_set_wp(&rt,comp,newwp)!=0)goto cleanup;published_bytes+=n;chunks++;if((chunks&31U)==0||n!=FRANK_PCM_CHUNK){uint32_t rs=0;uint8_t is=0xff;frank_get_raw_state(&rt,comp,&rs);frank_get_internal_effsnd_state(&rt,comp,&is);printf("[stream] chunks=%u KiB=%u n=%u wp=%05"PRIx32" state=%u/%u\n",chunks,(unsigned)(published_bytes >> 10),(unsigned)n,newwp,(unsigned)is,rs);if(rs==FRANK_STATE_STOP_RAW||is!=3U){fprintf(stderr,"[stream] unexpected state transition; REFUSE\n");goto cleanup;}}}}
      if(rr<(int)FRANK_PCM_CHUNK){puts("[stdin] EOF after aligned tail");rc=0;break;}
    }
  }
cleanup:
  if(configured){if(playing){uint32_t rem=0;frank_wait_ring_drain(&rt,comp,1500,20,&rem);printf("[drain] remaining=%08"PRIx32"\n",rem);}ctrl=FRANK_STATE_STOP_RAW;if(frank_set_control(&rt,comp,ctrl)!=0){fprintf(stderr,"[cleanup] STOP failed\n");rc=1;}else printf("[cleanup] STOP. input=%u published=%u\n",(unsigned)input_bytes,(unsigned)published_bytes);}
out:
  frank_kmem_unmap(&ringmap);frank_rm_close(&rt);frank_kmem_close(&rt);return rc;
}
