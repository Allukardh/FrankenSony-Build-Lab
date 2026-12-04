/* Native runtime qualification in the isolated legacy reference guest only. */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <net/if.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
static pid_t spawn(char *const argv[],const char *out,const char *err) {
    pid_t p=fork();
    if (p==0) {
        int o=open(out,O_CREAT|O_WRONLY|O_TRUNC,0600);
        int e=open(err,O_CREAT|O_WRONLY|O_APPEND,0600);
        if(o<0||e<0||dup2(o,1)<0||dup2(e,2)<0) _exit(126);
        close(o); close(e);
        execv(argv[0],argv);
        perror("execv"); _exit(127);
    }
    return p;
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
static int route_isolated(void) {
    char b[512],iface[32]; unsigned long dest;
    FILE *f=fopen("/proc/net/route","r");
    if(!f)return 0;
    int ok=1;
    /* Skip the textual header before interpreting hexadecimal destinations. */
    if(!fgets(b,sizeof b,f)){fclose(f);return 0;}
    while(fgets(b,sizeof b,f)) {
        if(sscanf(b,"%31s %lx",iface,&dest)==2 &&
           (dest==0||strcmp(iface,"dummy0")))ok=0;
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
static int run(void) {
    if(getuid()!=0)return 1;
    if(mount("proc","/proc","proc",0,NULL)&&errno!=EBUSY)return 2;
    if(mount("sysfs","/sys","sysfs",0,NULL)&&errno!=EBUSY)return 3;
    if(configure_interface("lo","127.0.0.1",0)||configure_interface("dummy0","192.0.2.1",1))return 4;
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
    struct stat st;
    if(rc){printf("FRANK_LEGACY_RUNTIME_FAIL=%d\n",rc);return rc;}
    if(clean||stat(LAB "/pcm.bin",&st)||st.st_size!=0){puts("FRANK_LEGACY_RUNTIME_FAIL=20");return 20;}
    puts("LEGACY_RUNTIME_PCM_BYTES=0");
    puts("FRANK_LEGACY_RUNTIME_PASS");
    return 0;
}
