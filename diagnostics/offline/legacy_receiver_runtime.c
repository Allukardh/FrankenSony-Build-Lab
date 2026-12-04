/* Native runtime qualification in the isolated legacy reference guest only. */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <dirent.h>
#include <grp.h>
#include <fcntl.h>
#include <net/if.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/ioctl.h>
#include <sys/mount.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define DISC "/tmp/frank-discovery-sysroot"
#define LAB "/lab"
#ifndef FRANK_WIRE
#define FRANK_WIRE 0
#endif
#define FRANK_IFACE (FRANK_WIRE ? "eth0" : "dummy0")
static pid_t bus=-1, avahi=-1, receiver=-1;

static void nap(void) {
    struct timespec ts={0,100000000};
    while (nanosleep(&ts,&ts) && errno==EINTR) {}
}
static void dump(const char *path) {
    char b[1024]; FILE *f=fopen(path,"r");
    if (!f) return;
    printf("=== %s ===\n",path);
    while (fgets(b,sizeof b,f)) fputs(b,stdout);
    fclose(f);
}
static int contains(const char *path,const char *needle) {
    char b[4096]; FILE *f=fopen(path,"r"); int found=0;
    if (!f) return 0;
    while (fgets(b,sizeof b,f)) if (strstr(b,needle)) {found=1;break;}
    fclose(f); return found;
}
static pid_t spawn_as(char *const argv[],const char *out,const char *err,int restricted) {
    pid_t p=fork();
    if (p==0) {
        int o=open(out,O_CREAT|O_WRONLY|O_TRUNC,0600);
        int e=open(err,O_CREAT|O_WRONLY|O_APPEND,0600);
        if(o<0||e<0||dup2(o,1)<0||dup2(e,2)<0) _exit(126);
        close(o); close(e);
        if(restricted){
            if(chdir(LAB "/receiver-user")||
               setenv("HOME",LAB "/receiver-user",1)||
               setenv("XDG_RUNTIME_DIR",LAB "/receiver-user",1)||
               setenv("FRANK_LAB_DIR",LAB "/receiver-user",1)||
               setgroups(0,NULL)||setgid(29998)||setuid(29998)||
               getuid()!=29998||geteuid()!=29998||getgid()!=29998||getegid()!=29998){
                perror("restricted receiver setup");_exit(125);
            }
        }
        execv(argv[0],argv);
        perror("execv"); _exit(127);
    }
    return p;
}
static pid_t spawn(char *const argv[],const char *out,const char *err) {
    return spawn_as(argv,out,err,0);
}
static int alive(pid_t *p) {
    if (*p<=0) return 0;
    int st; pid_t r=waitpid(*p,&st,WNOHANG);
    if(r==0) return 1;
    printf("SERVICE_EXIT pid=%ld wait=%ld status=%d\n",(long)*p,(long)r,r>0?st:-1);
    *p=-1; return 0;
}
static int stop(pid_t *p) {
    if (*p<=0) return 0;
    int st;
    if(kill(*p,SIGTERM)&&errno!=ESRCH) return -1;
    for(int i=0;i<50;i++){
        pid_t r=waitpid(*p,&st,WNOHANG);
        if(r==*p) {
            printf("SERVICE_STOP pid=%ld status=%d\n",(long)*p,st);
            *p=-1;
            return (WIFEXITED(st)&&WEXITSTATUS(st)==0)||(WIFSIGNALED(st)&&WTERMSIG(st)==SIGTERM)?0:-1;
        }
        if(r<0&&errno!=EINTR) {*p=-1;return -1;}
        nap();
    }
    kill(*p,SIGKILL); waitpid(*p,&st,0); *p=-1;
    puts("SERVICE_STOP forced kill"); return -1;
}
static int command(char *const argv[],const char *out,int ticks) {
    pid_t p=spawn(argv,out,LAB "/client.err");
    if(p<0) return -1;
    for(int i=0;i<ticks;i++){
        int st; pid_t r=waitpid(p,&st,WNOHANG);
        if(r==p) return WIFEXITED(st)&&WEXITSTATUS(st)==0?0:-1;
        if(r<0&&errno!=EINTR)return -1;
        nap();
    }
    kill(p,SIGKILL); waitpid(p,NULL,0); return -1;
}
static int configure_interface(const char *name,const char *ip,int multi) {
    int fd=socket(AF_INET,SOCK_DGRAM,0),rc=-1;
    struct ifreq r;
    if(fd<0) return -1;
    memset(&r,0,sizeof r); snprintf(r.ifr_name,sizeof r.ifr_name,"%s",name);
    struct sockaddr_in *a=(struct sockaddr_in *)&r.ifr_addr;
    a->sin_family=AF_INET;
    if(inet_pton(AF_INET,ip,&a->sin_addr)!=1||ioctl(fd,SIOCSIFADDR,&r))goto done;
    a->sin_family=AF_INET;
    a->sin_addr.s_addr=htonl(multi?0xffffff00u:0xff000000u);
    if(ioctl(fd,SIOCSIFNETMASK,&r)||ioctl(fd,SIOCGIFFLAGS,&r))goto done;
    r.ifr_flags|=IFF_UP;
    if(multi)r.ifr_flags|=IFF_MULTICAST;
    if(ioctl(fd,SIOCSIFFLAGS,&r)||ioctl(fd,SIOCGIFFLAGS,&r))goto done;
    if(!(r.ifr_flags&IFF_UP)||(multi&&!(r.ifr_flags&IFF_MULTICAST)))goto done;
    printf("INTERFACE %s flags=0x%x address=%s\n",name,(unsigned short)r.ifr_flags,ip);
    rc=0;
done: if(rc)perror(name); close(fd); return rc;
}
static int options(void) {
    int fd=socket(AF_INET,SOCK_STREAM,0),rc=-1;
    struct sockaddr_in a={.sin_family=AF_INET,.sin_port=htons(5000)};
    struct timeval tv={3,0};
    char b[8192]; size_t n=0;
    const char req[]="OPTIONS * RTSP/1.0\r\nCSeq: 1\r\n\r\n";
    if(fd<0)return -1;
    if(setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&tv,sizeof tv)||
       setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&tv,sizeof tv))goto done;
    inet_pton(AF_INET,"192.0.2.1",&a.sin_addr);
    if(connect(fd,(struct sockaddr*)&a,sizeof a))goto done;
    for(size_t pos=0;pos<sizeof req-1;){
        ssize_t w=send(fd,req+pos,sizeof req-1-pos,MSG_NOSIGNAL);
        if(w<=0)goto done;
        pos+=(size_t)w;
    }
    b[0]=0;
    while(!strstr(b,"\r\n\r\n")&&n<sizeof b-1){
        ssize_t z=recv(fd,b+n,sizeof b-1-n,0);
        if(z<=0)goto done;
        n+=(size_t)z;b[n]=0;
    }
    if(!strstr(b,"\r\n\r\n"))goto done;
    printf("RTSP_RESPONSE:\n%s\n",b);
    if(!strncmp(b,"RTSP/1.0 200 OK\r\n",17)&&strstr(b,"\r\nCSeq: 1\r\n")
       &&strstr(b,"ANNOUNCE")&&strstr(b,"SETUP")&&strstr(b,"RECORD"))rc=0;
done: close(fd); return rc;
}
/* Both clients are local to the no-NIC guest. This is ownership/control
 * coverage, not independent network or encrypted-media qualification. */
static int client(const char *ip,int type) {
    int fd=socket(AF_INET,type,0);
    if(fd<0)return -1;
    struct sockaddr_in src={.sin_family=AF_INET};
    struct timeval tv={4,0};
    if(inet_pton(AF_INET,ip,&src.sin_addr)!=1 ||
       setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&tv,sizeof tv) ||
       setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&tv,sizeof tv) ||
       bind(fd,(struct sockaddr*)&src,sizeof src)) {close(fd);return -1;}
    if(type==SOCK_STREAM) {
        struct sockaddr_in dst={.sin_family=AF_INET,.sin_port=htons(5000)};
        inet_pton(AF_INET,"192.0.2.1",&dst.sin_addr);
        if(connect(fd,(struct sockaddr*)&dst,sizeof dst)){close(fd);return -1;}
    }
    return fd;
}
struct reply { int status; char session[128],transport[512],apple_response[512]; };
/* -2 means explicit TCP close/reset, -1 means failed or malformed exchange. */
static int exchange(int fd,const char *method,int seq,const char *extra,
                    const char *body,struct reply *r) {
    char req[4096],head[8192],length[64]="";
    memset(r,0,sizeof *r);
    if(body)snprintf(length,sizeof length,"Content-Length: %zu\r\n",strlen(body));
    int n=snprintf(req,sizeof req,"%s %s RTSP/1.0\r\nCSeq: %d\r\nUser-Agent: Frank-Lab-Control/1\r\n%s%s\r\n%s",
        method,!strcmp(method,"OPTIONS")?"*":"rtsp://192.0.2.1/123456",seq,
        extra?extra:"",length,body?body:"");
    if(n<0||(size_t)n>=sizeof req)return -1;
    for(size_t off=0;off<(size_t)n;){
        ssize_t z=send(fd,req+off,(size_t)n-off,MSG_NOSIGNAL);
        if(z<=0)return z==0||errno==EPIPE||errno==ECONNRESET?-2:-1;
        off+=(size_t)z;
    }
    size_t used=0;head[0]=0;
    while(!strstr(head,"\r\n\r\n")&&used<sizeof head-1){
        ssize_t z=recv(fd,head+used,1,0);
        if(z<=0)return z==0||errno==ECONNRESET?-2:-1;
        head[++used]=0;
    }
    if(!strstr(head,"\r\n\r\n")||sscanf(head,"RTSP/1.0 %d",&r->status)!=1)return -1;
    int cseq=-1;unsigned long bytes=0;
    char *line=strstr(head,"\r\n");
    if(!line)return -1;
    line+=2;
    while(*line && strncmp(line,"\r\n",2)){
        char *end=strstr(line,"\r\n");
        if(!end)return -1;
        *end=0;
        char *value=strchr(line,':');
        if(!value)return -1;
        *value++=0;while(*value==' '||*value=='\t')value++;
        if(!strcasecmp(line,"CSeq")) {
            char *tail;long v=strtol(value,&tail,10);
            if(*tail||v!=seq)return -1;
            cseq=(int)v;
        } else if(!strcasecmp(line,"Content-Length")){
            char *tail;bytes=strtoul(value,&tail,10);
            if(*tail||bytes>65536)return -1;
        } else if(!strcasecmp(line,"Session")){
            size_t len=strcspn(value,";");
            if(!len||len>=sizeof r->session)return -1;
            memcpy(r->session,value,len);r->session[len]=0;
        } else if(!strcasecmp(line,"Apple-Response")){
            if(r->apple_response[0]||!value[0]||strlen(value)>=sizeof r->apple_response)return -1;
            strcpy(r->apple_response,value);
        } else if(!strcasecmp(line,"Transport")){
            if(strlen(value)>=sizeof r->transport)return -1;
            strcpy(r->transport,value);
        }
        line=end+2;
    }
    if(cseq!=seq)return -1;
    while(bytes){
        char buf[512];ssize_t z=recv(fd,buf,bytes<sizeof buf?bytes:sizeof buf,0);
        if(z<=0)return -1;
        bytes-=(unsigned long)z;
    }
    printf("LEGACY_RTSP %s CSeq=%d status=%d\n",method,seq,r->status);
    return 0;
}
static int ok_request(int fd,const char *method,int seq,const char *extra,const char *body,struct reply *r) {
    return !exchange(fd,method,seq,extra,body,r)&&r->status==200?0:-1;
}
static int udp_port(int fd) {
    struct sockaddr_in a;socklen_t len=sizeof a;
    return getsockname(fd,(struct sockaddr*)&a,&len)?-1:ntohs(a.sin_port);
}
static int transport_port(const char *s,const char *name) {
    size_t len=strlen(name);
    for(const char *p=s; p&&*p; p=strchr(p,';')){
        if(*p==';')p++;
        while(*p==' ')p++;
        if(!strncmp(p,name,len)&&p[len]=='='){
            char *end;long v=strtol(p+len+1,&end,10);
            return v>0&&v<65536&&(!*end||*end==';')?(int)v:-1;
        }
    }
    return -1;
}
static int udp_present(int port) {
    FILE *f=fopen("/proc/net/udp","r");
    char b[512];int found=0;
    if(!f)return -1;
    if(!fgets(b,sizeof b,f)){fclose(f);return -1;}
    while(fgets(b,sizeof b,f)){
        unsigned p;
        if(sscanf(b," %*u: %*8[0-9A-Fa-f]:%x",&p)==1&&p==(unsigned)port){found=1;break;}
    }
    if(ferror(f))found=-1;
    fclose(f);return found;
}
static int acquire(const char *ip) {
    for(int i=0;i<100;i++){
        int fd=client(ip,SOCK_STREAM);struct reply r;
        if(fd>=0){
            int v=exchange(fd,"OPTIONS",1,NULL,NULL,&r);
            if(!v&&r.status==200)return fd;
            close(fd);
            if(v!=-2&&(v!=0||r.status<400))return -1;
        }
        if(!alive(&receiver))return -1;
        nap();
    }
    return -1;
}
/* Bounded, host-generated laboratory fixtures; never send media. */
static int fixture(const char *path,char *buf,size_t cap) {
    FILE *f=fopen(path,"rb");
    if(!f)return -1;
    size_t n=fread(buf,1,cap-1,f);
    int ok=n>0&&!ferror(f)&&fgetc(f)==EOF;
    fclose(f);
    if(!ok||memchr(buf,0,n))return -1;
    buf[n]=0;return 0;
}
static int append_crypto(char *sdp,size_t cap,int keylen) {
    char attrs[512];
    if(fixture(keylen==16?LAB "/rsa-valid.sdp":LAB "/rsa-invalid.sdp",attrs,sizeof attrs))return -1;
    size_t n=strlen(sdp),m=strlen(attrs);
    if(n+m>=cap)return -1;
    memcpy(sdp+n,attrs,m+1);return 0;
}
static int challenge(int fd,int seq) {
    char value[64],header[128];struct reply r;
    if(fixture(LAB "/rsa-challenge",value,sizeof value))return -1;
    if(strlen(value)!=22||strspn(value,"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")!=22)return -1;
    snprintf(header,sizeof header,"Apple-Challenge: %s\r\n",value);
    if(ok_request(fd,"OPTIONS",seq,header,NULL,&r))return -1;
    size_t n=strlen(r.apple_response);
    if((n!=342&&n!=344)||strspn(r.apple_response,"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")!=n)return -1;
    printf("LEGACY_RSA_RESPONSE=%s\n",r.apple_response);
    return 0; /* Host independently verifies exact recovered payload. */
}
static int cycle_impl(const char *ip,const char *other_ip,int ending,int crypto) {
    int own=-1,other=-1,ctl=-1,timing=-1,rc=-1,ports[3];
    struct reply r;
    char sdp[1024],transport[256],session[192];
    int seq=2;
    printf("LEGACY_CYCLE owner=%s contender=%s ending=%d\n",ip,other_ip,ending);
    for(int p=6001;p<6011;p++)if(udp_present(p)!=0)goto done;
    own=acquire(ip);
    if(own<0)goto done;
    snprintf(sdp,sizeof sdp,
        "v=0\r\no=iTunes 123456 0 IN IP4 %s\r\ns=Frank-Lab-Control\r\n"
        "c=IN IP4 192.0.2.1\r\nt=0 0\r\nm=audio 0 RTP/AVP 96\r\n"
        "a=rtpmap:96 AppleLossless\r\na=fmtp:96 352 0 16 40 10 14 2 255 0 0 44100\r\n",ip);
    if(crypto){
        if(challenge(own,seq++)||append_crypto(sdp,sizeof sdp,16))goto done;
    }
    if(ok_request(own,"ANNOUNCE",seq++,"Content-Type: application/sdp\r\n",sdp,&r))goto done;
    if(crypto)puts("PASS: legacy RSA-OAEP wrapped 16-byte AES key accepted");
    ctl=client(ip,SOCK_DGRAM);timing=client(ip,SOCK_DGRAM);
    if(ctl<0||timing<0)goto done;
    int c=udp_port(ctl),t=udp_port(timing);
    if(c<=0||t<=0)goto done;
    snprintf(transport,sizeof transport,"Transport: RTP/AVP/UDP;unicast;mode=record;control_port=%d;timing_port=%d\r\n",c,t);
    if(ok_request(own,"SETUP",seq++,transport,NULL,&r)||!r.session[0])goto done;
    snprintf(session,sizeof session,"Session: %s\r\n",r.session);
    ports[0]=transport_port(r.transport,"server_port");
    ports[1]=transport_port(r.transport,"control_port");
    ports[2]=transport_port(r.transport,"timing_port");
    for(int i=0;i<3;i++)
        if(ports[i]<6001||ports[i]>=6011||udp_present(ports[i])!=1)goto done;
    if(ports[0]==ports[1]||ports[1]==ports[2]||ports[0]==ports[2])goto done;
    printf("LEGACY_UDP_ALLOCATED %d %d %d\n",ports[0],ports[1],ports[2]);
    other=client(other_ip,SOCK_STREAM);
    if(other<0)goto done;
    int v=exchange(other,"OPTIONS",1,NULL,NULL,&r);
    if(v!=-2&&(v!=0||r.status<400))goto done;
    puts("LEGACY_CONTENDER_REFUSED");
    close(other);other=-1;
    if(ok_request(own,"OPTIONS",seq++,session,NULL,&r))goto done;
    if(ending==0){
        if(ok_request(own,"TEARDOWN",seq++,session,NULL,&r))goto done;
    }else if(ending==1){
        char x;
        if(shutdown(own,SHUT_WR)||recv(own,&x,1,0)!=0)goto done;
    }else{
        struct linger l={.l_onoff=1,.l_linger=0};
        if(setsockopt(own,SOL_SOCKET,SO_LINGER,&l,sizeof l))goto done;
    }
    close(own);own=-1;
    close(ctl);ctl=-1;close(timing);timing=-1;
    for(int i=0;i<100;i++){
        int count=0;
        for(int j=0;j<3;j++){
            int p=udp_present(ports[j]);
            if(p<0)goto done;
            count+=p;
        }
        if(!alive(&receiver))goto done;
        if(!count){printf("LEGACY_UDP_RELEASED %d %d %d ending=%d\n",ports[0],ports[1],ports[2],ending);rc=0;break;}
        nap();
    }
done:
    if(own>=0)close(own);
    if(other>=0)close(other);
    if(ctl>=0)close(ctl);
    if(timing>=0)close(timing);
    return rc;
}
static int cycle(const char *ip,const char *other_ip,int ending) {
    return cycle_impl(ip,other_ip,ending,0);
}
static int crypto_lifecycle(void) {
    const char *a="127.0.0.2",*b="127.0.0.3";
    struct reply r;
    char sdp[1024]="v=0\r\no=iTunes 123456 0 IN IP4 127.0.0.2\r\ns=Frank-Lab-Control\r\nc=IN IP4 192.0.2.1\r\nt=0 0\r\nm=audio 0 RTP/AVP 96\r\na=rtpmap:96 AppleLossless\r\na=fmtp:96 352 0 16 40 10 14 2 255 0 0 44100\r\n";
    if(append_crypto(sdp,sizeof sdp,15))return -1;
    for(int p=6001;p<6011;p++)if(udp_present(p)!=0)return -1;
    int fd=acquire(a);
    if(fd<0)return -1;
    int rc=exchange(fd,"ANNOUNCE",2,"Content-Type: application/sdp\r\n",sdp,&r);
    close(fd);
    if(rc||r.status!=456)return -1;
    for(int p=6001;p<6011;p++)if(udp_present(p)!=0)return -1;
    puts("PASS: legacy RSA-OAEP wrapped 15-byte AES key rejected with 456");
    if(cycle_impl(b,a,0,1))return -1;
    if(!alive(&receiver)||!alive(&bus)||!alive(&avahi))return -1;
    struct stat st;
    if(stat(LAB "/pcm.bin",&st)||st.st_size!=0)return -1;
    puts("PASS: legacy encrypted control teardown and UDP release");
    return 0;
}
static int lifecycle(void) {
    const char *a="127.0.0.2",*b="127.0.0.3";
    if(cycle(a,b,0)||cycle(b,a,0)||cycle(a,b,1)||cycle(b,a,2)||cycle(a,b,0))return -1;
    puts("PASS: legacy native session ownership and FIN/RST recovery");
    return 0;
}
/* Exercise discovery-daemon loss without replacing the live receiver/bus.
 * Only local dummy-interface registration is in scope. */
static int deferral_count(void) {
    FILE *f=fopen(LAB "/receiver.err","r");
    char line[4096];int n=0;
    if(!f)return -1;
    while(fgets(line,sizeof line,f))
        if(strstr(line,"deferring primary TXT update until entry group exists."))n++;
    if(ferror(f))n=-1;
    fclose(f);return n;
}
static int discovery_recovery(char *const a[],char *const q[],char *const br[]) {
    pid_t original_receiver=receiver,original_bus=bus;
    char *owner[]={DISC "/bin/dbus-send","--system","--print-reply",
        "--dest=org.freedesktop.DBus","/org/freedesktop/DBus",
        "org.freedesktop.DBus.NameHasOwner","string:org.freedesktop.Avahi",NULL};
    if(stop(&avahi))return -1;
    int ready=0;
    for(int i=0;i<50;i++){
        if(!alive(&receiver)||!alive(&bus))return -1;
        if(!command(owner,LAB "/bus-down",20)&&contains(LAB "/bus-down","boolean false")&&
           contains(LAB "/receiver.err","avahi client disconnected -- reconnection attempted.")){ready=1;break;}
        nap();
    }
    if(!ready)return -1;
    dump(LAB "/bus-down");puts("PASS: legacy Avahi owner absent");
    int before=deferral_count();
    if(before<0||options())return -1;
    ready=0;
    for(int i=0;i<50;i++){
        if(!alive(&receiver)||!alive(&bus))return -1;
        int after=deferral_count();
        if(after>before){printf("LEGACY_TXT_DEFERRALS before=%d after=%d\n",before,after);ready=1;break;}
        nap();
    }
    if(!ready)return -1;
    puts("PASS: legacy OPTIONS and TXT deferral during Avahi outage");
    avahi=spawn(a,LAB "/avahi-restart.log",LAB "/avahi-restart.err");
    if(avahi<0)return -1;
    ready=0;
    for(int i=0;i<30;i++){
        if(!alive(&bus)||!alive(&avahi)||!alive(&receiver))return -1;
        if(!command(q,LAB "/dbus-restart-reply",20)&&contains(LAB "/dbus-restart-reply","avahi 0.9-rc5")){ready=1;break;}
        nap();
    }
    if(!ready)return -1;
    dump(LAB "/dbus-restart-reply");
    ready=0;
    for(int i=0;i<6;i++){
        if(!alive(&bus)||!alive(&avahi)||!alive(&receiver))return -1;
        if(!command(br,LAB "/browse-restart",100)&&contains(LAB "/browse-restart","=;dummy0;IPv4;")&&
           contains(LAB "/browse-restart","\\064Frank-Lab;_raop._tcp;local;")&&
           contains(LAB "/browse-restart",";192.0.2.1;5000;")){ready=1;break;}
        nap();
    }
    if(!ready)return -1;
    dump(LAB "/browse-restart");
    if(cycle("127.0.0.3","127.0.0.2",0))return -1;
    if(receiver!=original_receiver||bus!=original_bus||
       !alive(&receiver)||!alive(&bus)||!alive(&avahi))return -1;
    struct stat st;
    if(stat(LAB "/pcm.bin",&st)||st.st_size!=0)return -1;
    puts("PASS: legacy native Avahi outage recovery and fresh session");
    return 0;
}
static int route_isolated(void) {
    char b[512],iface[32]; unsigned long dest;
    FILE *f=fopen("/proc/net/route","r");
    if(!f)return 0;
    int ok=1;
    /* Skip the textual header before interpreting hexadecimal destinations. */
    if(!fgets(b,sizeof b,f)){fclose(f);return 0;}
    while(fgets(b,sizeof b,f)) {
        if(sscanf(b,"%31s %lx",iface,&dest)==2 &&
           (dest==0||strcmp(iface,FRANK_IFACE)))ok=0;
    }
    fclose(f); return ok;
}
static void snapshot(pid_t p,const char *label) {
    char path[128],line[512];
    snprintf(path,sizeof path,"/proc/%ld/status",(long)p);
    FILE *f=fopen(path,"r"); if(!f)return;
    printf("RESOURCE_SNAPSHOT %s\n",label);
    while(fgets(line,sizeof line,f))
        if(!strncmp(line,"VmRSS:",6)||!strncmp(line,"VmSize:",7)||!strncmp(line,"Threads:",8))fputs(line,stdout);
    fclose(f);
}
/* Track settled counts, not a guessed Sony physical memory budget. */
struct resources { int fds,threads; unsigned long rss,vmsize; };
static int resources(pid_t p,struct resources *v) {
    char path[128],line[512]; int seen=0;
    memset(v,0,sizeof *v);
    snprintf(path,sizeof path,"/proc/%ld/fd",(long)p);
    DIR *d=opendir(path);
    if(!d)return -1;
    struct dirent *e;
    errno=0;
    while((e=readdir(d)))if(strcmp(e->d_name,".")&&strcmp(e->d_name,".."))v->fds++;
    int err=errno;
    closedir(d);
    if(err||v->fds<3)return -1;
    snprintf(path,sizeof path,"/proc/%ld/status",(long)p);
    FILE *f=fopen(path,"r");
    if(!f)return -1;
    while(fgets(line,sizeof line,f)){
        if(sscanf(line,"Threads: %d",&v->threads)==1)seen|=1;
        if(sscanf(line,"VmRSS: %lu",&v->rss)==1)seen|=2;
        if(sscanf(line,"VmSize: %lu",&v->vmsize)==1)seen|=4;
    }
    err=ferror(f);
    fclose(f);
    return !err&&seen==7&&v->threads>0&&v->rss>0&&v->vmsize>0?0:-1;
}
static void resource_log(const char *label,int iteration,const struct resources *v) {
    printf("LEGACY_RESOURCE %s iteration=%d fds=%d threads=%d rss_kib=%lu vmsize_kib=%lu\n",
           label,iteration,v->fds,v->threads,v->rss,v->vmsize);
}
static int same_counts(const struct resources *a,const struct resources *b) {
    return a->fds==b->fds&&a->threads==b->threads;
}
static int settled(struct resources *result,const struct resources *baseline) {
    struct resources last={0},v;
    int stable=0;
    for(int i=0;i<60;i++){
        if(!alive(&receiver)||resources(receiver,&v))return -1;
        if((!baseline||same_counts(&v,baseline))&&same_counts(&last,&v))stable++;
        else stable=0;
        if(stable>=3){*result=v;return 0;}
        last=v;nap();
    }
    resource_log("unsettled",-1,&last);
    return -1;
}
static int repeated_resources(const char *label,int count) {
    const char *a="127.0.0.2",*b="127.0.0.3";
    struct resources baseline,v;
    if(cycle(a,b,0)||cycle(b,a,0)||settled(&baseline,NULL))return -1;
    resource_log(label,0,&baseline);
    for(int i=1;i<=count;i++){
        if(cycle(i%2?a:b,i%2?b:a,i%3)||settled(&v,&baseline))return -1;
        resource_log(label,i,&v);
    }
    return 0;
}
static int restricted_identity(pid_t p) {
    char path[128],line[512];int seen=0;
    snprintf(path,sizeof path,"/proc/%ld/status",(long)p);
    FILE *f=fopen(path,"r");
    if(!f)return -1;
    while(fgets(line,sizeof line,f)){
        unsigned a,b,c,d;unsigned long long cap;
        if(sscanf(line,"Uid: %u %u %u %u",&a,&b,&c,&d)==4){
            fputs(line,stdout);if(a==29998&&b==29998&&c==29998&&d==29998)seen|=1;
        }else if(sscanf(line,"Gid: %u %u %u %u",&a,&b,&c,&d)==4){
            fputs(line,stdout);if(a==29998&&b==29998&&c==29998&&d==29998)seen|=2;
        }else if(sscanf(line,"CapInh: %llx",&cap)==1){
            fputs(line,stdout);if(!cap)seen|=4;
        }else if(sscanf(line,"CapPrm: %llx",&cap)==1){
            fputs(line,stdout);if(!cap)seen|=8;
        }else if(sscanf(line,"CapEff: %llx",&cap)==1){
            fputs(line,stdout);if(!cap)seen|=16;
        }else if(!strncmp(line,"Groups:",7)){
            fputs(line,stdout);if(strspn(line+7," \t\r\n")==strlen(line+7))seen|=32;
        }
    }
    int err=ferror(f);
    fclose(f);return !err&&seen==63?0:-1;
}
static int restricted_receiver(char *const br[]) {
    pid_t original_bus=bus,original_avahi=avahi;
    struct stat st;
    if(stop(&receiver)||stat(LAB "/pcm.bin",&st)||st.st_size!=0)return -1;
    if(mkdir(LAB "/receiver-user",0700)||chown(LAB "/receiver-user",29998,29998))return -1;
    char *r[]={"/shairport-sync","-c",LAB "/shairport-user.conf","-v",NULL};
    receiver=spawn_as(r,LAB "/pcm-user.bin",LAB "/receiver-user.err",1);
    if(receiver<0)return -1;
    int ready=0;
    for(int i=0;i<100;i++){
        if(!alive(&receiver)||!alive(&bus)||!alive(&avahi))return -1;
        if(!options()){ready=1;break;}
        nap();
    }
    if(!ready||restricted_identity(receiver))return -1;
    puts("PASS: legacy receiver runs with non-root UID/GID and no effective permitted or inheritable capabilities");
    ready=0;
    for(int i=0;i<6;i++){
        if(!alive(&receiver)||!alive(&bus)||!alive(&avahi))return -1;
        if(!command(br,LAB "/browse-user",100)&&contains(LAB "/browse-user","=;dummy0;IPv4;")&&
           contains(LAB "/browse-user","\\064Frank-Lab;_raop._tcp;local;")&&
           contains(LAB "/browse-user",";192.0.2.1;5000;")){ready=1;break;}
        nap();
    }
    if(!ready)return -1;
    dump(LAB "/browse-user");
    if(repeated_resources("restricted",6)||restricted_identity(receiver))return -1;
    if(original_bus!=bus||original_avahi!=avahi||!alive(&bus)||!alive(&avahi))return -1;
    if(stop(&receiver)||stat(LAB "/pcm-user.bin",&st)||st.st_size!=0)return -1;
    puts("PASS: restricted legacy receiver registration and repeated control with settled FD/thread counts; zero PCM");
    return 0;
}
/* Second boot only: acknowledge completion from the actual external
 * laboratory peer, never use this listener in the receiver/product path. */
static int wire_peer_ack(void) {
    int fd=socket(AF_INET,SOCK_STREAM,0),peer=-1,rc=-1;
    struct sockaddr_in addr={.sin_family=AF_INET,.sin_port=htons(15001)},from;
    socklen_t len=sizeof from;
    struct pollfd p={.fd=fd,.events=POLLIN};
    struct timeval tv={5,0};
    const char token[]="FRANK_WIRE_PEER_PASS\n";
    char buf[sizeof token-1];
    if(fd<0)return -1;
    if(inet_pton(AF_INET,"192.0.2.1",&addr.sin_addr)!=1||
       bind(fd,(struct sockaddr*)&addr,sizeof addr)||listen(fd,1))goto done;
    puts("LEGACY_WIRE_READY");
    if(poll(&p,1,60000)!=1||!(p.revents&POLLIN))goto done;
    peer=accept(fd,(struct sockaddr*)&from,&len);
    if(peer<0||from.sin_family!=AF_INET||ntohl(from.sin_addr.s_addr)!=0xc0000202u||
       setsockopt(peer,SOL_SOCKET,SO_RCVTIMEO,&tv,sizeof tv))goto done;
    for(size_t n=0;n<sizeof buf;){
        ssize_t z=recv(peer,buf+n,sizeof buf-n,0);
        if(z<=0)goto done;
        n+=(size_t)z;
    }
    if(memcmp(buf,token,sizeof buf)||!alive(&receiver)||!alive(&bus)||!alive(&avahi))goto done;
    struct stat st;
    if(stat(LAB "/pcm.bin",&st)||st.st_size!=0)goto done;
    puts("PASS: legacy external peer acknowledged; receiver alive; zero PCM");
    rc=0;
done:
    if(peer>=0)close(peer);
    close(fd);
    return rc;
}
static int run(void) {
    if(getuid()!=0)return 1;
    if(mount("proc","/proc","proc",0,NULL)&&errno!=EBUSY)return 2;
    if(mount("sysfs","/sys","sysfs",0,NULL)&&errno!=EBUSY)return 3;
    if(configure_interface("lo","127.0.0.1",0)||configure_interface(FRANK_IFACE,"192.0.2.1",1))return 4;
    dump("/proc/net/route");
    if(!route_isolated())return 5;
    if(setenv("HOME",LAB,1)||setenv("XDG_RUNTIME_DIR",LAB,1)||
       setenv("FRANK_LAB_DIR",LAB,1)||setenv("DBUS_SYSTEM_BUS_ADDRESS","unix:path=" LAB "/bus.sock",1))return 6;
    unsetenv("DBUS_SESSION_BUS_ADDRESS");
    char *b[]={DISC "/bin/dbus-daemon","--nofork","--config-file=" LAB "/bus.conf",NULL};
    char *a[]={DISC "/sbin/avahi-daemon","--no-drop-root","--no-rlimits","-f",LAB "/avahi.conf",NULL};
    char *q[]={DISC "/bin/dbus-send","--system","--print-reply","--dest=org.freedesktop.Avahi","/","org.freedesktop.Avahi.Server.GetVersionString",NULL};
    char *r[]={"/shairport-sync","-c",LAB "/shairport.conf","-v",NULL};
    char *br[]={DISC "/bin/avahi-browse","-r","-t","-p","_raop._tcp",NULL};
    bus=spawn(b,LAB "/dbus.log",LAB "/dbus.err");
    if(bus<0)return 7;
    struct stat st;
    int ready=0;
    for(int i=0;i<100;i++){
        if(!alive(&bus))return 8;
        if(!stat(LAB "/bus.sock",&st)&&S_ISSOCK(st.st_mode)){ready=1;break;}
        nap();
    }
    if(!ready)return 9;
    avahi=spawn(a,LAB "/avahi.log",LAB "/avahi.err");
    if(avahi<0)return 10;
    ready=0;
    for(int i=0;i<30;i++){
        if(!alive(&bus)||!alive(&avahi))return 11;
        if(!command(q,LAB "/dbus-reply",20)&&contains(LAB "/dbus-reply","avahi 0.9-rc5")){ready=1;break;}
        nap();
    }
    if(!ready)return 12;
    dump(LAB "/dbus-reply"); puts("PASS: legacy native D-Bus and Avahi reply");
    receiver=spawn(r,LAB "/pcm.bin",LAB "/receiver.err");
    if(receiver<0)return 13;
    ready=0;
    for(int i=0;i<100;i++){
        if(!alive(&bus)||!alive(&avahi)||!alive(&receiver))return 14;
        if(!options()){ready=1;break;}
        nap();
    }
    if(!ready)return 15;
    puts("PASS: legacy native RTSP OPTIONS");
    if(FRANK_WIRE)return wire_peer_ack()?25:0;
    ready=0;
    for(int i=0;i<6;i++){
        if(!alive(&bus)||!alive(&avahi)||!alive(&receiver))return 16;
        if(!command(br,LAB "/browse",100)&&contains(LAB "/browse","=;dummy0;IPv4;")&&
           contains(LAB "/browse","\\064Frank-Lab;_raop._tcp;local;")&&
           contains(LAB "/browse",";192.0.2.1;5000;")){ready=1;break;}
        nap();
    }
    if(!ready)return 17;
    dump(LAB "/browse"); puts("PASS: legacy native local RAOP resolution");
    if(!alive(&bus)||!alive(&avahi)||!alive(&receiver))return 18;
    snapshot(bus,"dbus");snapshot(avahi,"avahi");snapshot(receiver,"receiver");
    if(lifecycle())return 21;
    if(!alive(&bus)||!alive(&avahi)||!alive(&receiver))return 22;
    snapshot(receiver,"receiver_after_sessions");
    if(discovery_recovery(a,q,br))return 23;
    snapshot(receiver,"receiver_after_avahi_recovery");
    if(crypto_lifecycle())return 24;
    snapshot(receiver,"receiver_after_crypto");
    if(repeated_resources("root",12))return 26;
    puts("PASS: legacy root receiver repeated control returns FD/thread counts to warmed baseline");
    if(restricted_receiver(br))return 27;
    if(stat(LAB "/pcm.bin",&st)||st.st_size!=0)return 19;
    return 0;
}
int main(void) {
    setvbuf(stdout,NULL,_IONBF,0); setvbuf(stderr,NULL,_IONBF,0);
    if(chdir(LAB))return 1;
    int rc=run();
    int clean=stop(&receiver); clean|=stop(&avahi);clean|=stop(&bus);
    dump(LAB "/dbus.err");dump(LAB "/avahi.err");dump(LAB "/receiver.err");
    dump(LAB "/client.err");dump(LAB "/browse");
    dump(LAB "/avahi-restart.err");dump(LAB "/browse-restart");
    dump(LAB "/receiver-user.err");dump(LAB "/browse-user");
    struct stat st;
    if(rc){printf("FRANK_LEGACY_RUNTIME_FAIL=%d\n",rc);return rc;}
    if(clean||stat(LAB "/pcm.bin",&st)||st.st_size!=0){puts("FRANK_LEGACY_RUNTIME_FAIL=20");return 20;}
    puts("LEGACY_RUNTIME_PCM_BYTES=0");
    puts("FRANK_LEGACY_RUNTIME_PASS");
    return 0;
}
