#define _GNU_SOURCE
#include <dlfcn.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include <unistd.h>

#define LIBX2_DEFAULT "/usr/local/lib/libX2.so"
#define LIBPTHREAD_DEFAULT "/lib/libpthread.so.0"
#define XIF_STATIC_SERVICE_LIST 1U
#define FRANK_FUNCTION_TV 4
#define FRANK_FUNCTION_AUDIO 9
#define HOST_BOUNDARY_SRM_RC 90
#define HOST_BOUNDARY_SMSG_RC 91
#define HOST_PTHREAD_MISSING_RC 88

typedef int (*fn_xif_initialize)(void);
typedef int (*fn_xif_finalize)(void);
typedef int (*fn_getif_info)(const char *, void **, void *, unsigned int);
typedef int (*fn_release_if)(void *);
typedef int (*fn_info_function_get)(void *, int *, int *);
typedef int (*fn_pthread_mutex_init)(void *, const void *);

struct api {
    void *h;
    fn_xif_initialize initialize;
    fn_xif_finalize finalize;
    fn_getif_info getif_info;
    fn_release_if release_if;
    fn_info_function_get info_function_get;
};

static volatile const char *g_stage = "startup";
static volatile uintptr_t g_libx2_base = 0;
static void *g_pthread_h = NULL;
static fn_pthread_mutex_init g_pthread_mutex_init = NULL;

static size_t safe_len(const char *s) {
    size_t n = 0;
    if (!s) return 0;
    while (s[n]) n++;
    return n;
}

static void safe_write_str(const char *s) {
    if (!s) return;
    (void)write(STDERR_FILENO, s, safe_len(s));
}

static void safe_write_hex(const char *label, uintptr_t value) {
    static const char hex[] = "0123456789abcdef";
    char buf[2 + (sizeof(uintptr_t) * 2) + 1];
    size_t i;

    safe_write_str(label);
    buf[0] = '0';
    buf[1] = 'x';
    for (i = 0; i < sizeof(uintptr_t) * 2; i++) {
        unsigned int shift = (unsigned int)((sizeof(uintptr_t) * 2 - 1 - i) * 4);
        buf[2 + i] = hex[(value >> shift) & 0xfU];
    }
    buf[2 + sizeof(uintptr_t) * 2] = '\n';
    (void)write(STDERR_FILENO, buf, sizeof(buf));
}

static __attribute__((noreturn)) void host_boundary_stop(const char *name, int rc) {
    safe_write_str("\nGATE_A_HOST_RUNTIME_BOUNDARY\n");
    safe_write_str("HOST_RUNTIME_BOUNDARY=");
    safe_write_str(name);
    safe_write_str("\nHOST_RUNTIME_EMULATION=NOT_ATTEMPTED\n");
    if (rc == HOST_BOUNDARY_SRM_RC)
        safe_write_str("HOST_RUNTIME_RC=90\n");
    else if (rc == HOST_BOUNDARY_SMSG_RC)
        safe_write_str("HOST_RUNTIME_RC=91\n");
    safe_write_str("GATE_A_HOST_RUNTIME_BOUNDARY_END\n");
    _exit(rc);
}

/*
 * Minimal bdpprog host ABI surface for the standalone libX2 diagnostic.
 *
 * These names are exported with the exact C++ mangled symbols imported by
 * libX2 from Sony's host executable. Only wrappers proven trivial from the
 * M16.R.0257 bdpprog disassembly are reproduced. Complex Sony runtime
 * services are NOT emulated: they terminate at a deterministic boundary.
 */
__attribute__((used, visibility("default")))
int frank_sPL_InitializeMutex(void *mutex, void *attr)
    __asm__("_Z19sPL_InitializeMutexP11sPL_Mutex_tP12sMutexAttr_t");

int frank_sPL_InitializeMutex(void *mutex, void *attr) {
    (void)attr;
    safe_write_str("HOST_SHIM=sPL_InitializeMutex\n");
    if (!g_pthread_mutex_init) {
        safe_write_str("HOST_PTHREAD_NOT_READY\n");
        _exit(HOST_PTHREAD_MISSING_RC);
    }
    (void)g_pthread_mutex_init(mutex, NULL);
    /* Sony bdpprog ignores pthread_mutex_init's return and returns 0. */
    return 0;
}

__attribute__((used, visibility("default")))
void *frank_sPL_Malloc(unsigned int size)
    __asm__("_Z10sPL_Mallocj");

void *frank_sPL_Malloc(unsigned int size) {
    return malloc((size_t)size);
}

__attribute__((used, visibility("default")))
void frank_sPL_Free(void *ptr)
    __asm__("_Z8sPL_FreePv");

void frank_sPL_Free(void *ptr) {
    free(ptr);
}

__attribute__((used, visibility("default"), noreturn))
int frank_sRM_GetGlobalUniqueMsgGrpName(char *buf, int len)
    __asm__("_Z29sRM_GetGlobalUniqueMsgGrpNamePci");

int frank_sRM_GetGlobalUniqueMsgGrpName(char *buf, int len) {
    (void)buf;
    (void)len;
    host_boundary_stop("sRM_GetGlobalUniqueMsgGrpName", HOST_BOUNDARY_SRM_RC);
}

__attribute__((used, visibility("default"), noreturn))
int frank_sMsg_CreateMsgQueue(unsigned int size)
    __asm__("_ZN4sMsg14CreateMsgQueueEj");

int frank_sMsg_CreateMsgQueue(unsigned int size) {
    (void)size;
    host_boundary_stop("sMsg::CreateMsgQueue", HOST_BOUNDARY_SMSG_RC);
}

static void crash_handler(int sig, siginfo_t *si, void *ctxv) {
    ucontext_t *uc = (ucontext_t *)ctxv;
    uintptr_t pc = 0;
    uintptr_t lr = 0;
    uintptr_t sp = 0;
    uintptr_t fault = si ? (uintptr_t)si->si_addr : 0;
    uintptr_t base = g_libx2_base;

#if defined(__arm__)
    if (uc) {
        pc = (uintptr_t)uc->uc_mcontext.arm_pc;
        lr = (uintptr_t)uc->uc_mcontext.arm_lr;
        sp = (uintptr_t)uc->uc_mcontext.arm_sp;
    }
#endif

    safe_write_str("\nGATE_A_CRASH_CAUGHT\n");
    safe_write_hex("CRASH_SIGNAL=", (uintptr_t)sig);
    safe_write_str("CRASH_STAGE=");
    safe_write_str((const char *)g_stage);
    safe_write_str("\n");
    safe_write_hex("CRASH_ADDR=", fault);
    safe_write_hex("CRASH_PC=", pc);
    safe_write_hex("CRASH_LR=", lr);
    safe_write_hex("CRASH_SP=", sp);
    safe_write_hex("LIBX2_BASE=", base);
    if (base && pc >= base)
        safe_write_hex("CRASH_LIBX2_OFFSET=", pc - base);
    if (base && lr >= base)
        safe_write_hex("CRASH_LR_LIBX2_OFFSET=", lr - base);
    safe_write_str("GATE_A_CRASH_END\n");
    _exit(128 + sig);
}

static int install_crash_handlers(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = crash_handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_SIGINFO;

    if (sigaction(SIGSEGV, &sa, NULL) != 0) return -1;
    if (sigaction(SIGBUS,  &sa, NULL) != 0) return -1;
    if (sigaction(SIGILL,  &sa, NULL) != 0) return -1;
    if (sigaction(SIGABRT, &sa, NULL) != 0) return -1;
    return 0;
}

static void set_stage(const char *stage) {
    g_stage = stage;
    printf("STAGE=%s\n", stage);
    fflush(stdout);
}

static void *need_sym(void *h, const char *name) {
    dlerror();
    void *p = dlsym(h, name);
    const char *e = dlerror();
    if (e || !p) {
        fprintf(stderr, "SYMBOL_FAIL %s: %s\n", name, e ? e : "not found");
        return NULL;
    }
    return p;
}

static int load_frank_pthread(void) {
    set_stage("DLOPEN_LIBPTHREAD");
    g_pthread_h = dlopen(LIBPTHREAD_DEFAULT, RTLD_NOW | RTLD_GLOBAL);
    if (!g_pthread_h) {
        fprintf(stderr, "DLOPEN_PTHREAD_FAIL %s: %s\n",
                LIBPTHREAD_DEFAULT, dlerror());
        return -1;
    }

    g_pthread_mutex_init =
        (fn_pthread_mutex_init)need_sym(g_pthread_h, "pthread_mutex_init");
    if (!g_pthread_mutex_init) return -1;

    printf("FRANK_PTHREAD=%s\n", LIBPTHREAD_DEFAULT);
    printf("PTHREAD_MUTEX_INIT_PTR=%p\n", (void *)g_pthread_mutex_init);
    fflush(stdout);
    return 0;
}

static int load_api(struct api *a, const char *path) {
    memset(a, 0, sizeof(*a));
    printf("LIBX2=%s\n", path);
    printf("LIBX2_BINDING=LAZY\n");
    printf("GATE_A_HOST_SHIM_BOUNDARY=1\n");

    /*
     * libX2.so was built as a bdpprog sibling dependency and contains host
     * imports supplied by the Sony executable. Gate A uses lazy binding plus
     * the smallest proven host ABI surface. Complex Sony sRM/sMsg services
     * terminate at explicit diagnostic traps rather than being guessed.
     */
    set_stage("DLOPEN_LIBX2");
    a->h = dlopen(path, RTLD_LAZY | RTLD_GLOBAL);
    if (!a->h) {
        fprintf(stderr, "DLOPEN_FAIL %s: %s\n", path, dlerror());
        return -1;
    }
    printf("DLOPEN_OK handle=%p\n", a->h);

#define LOAD(field, name) do { \
    a->field = (void *)need_sym(a->h, name); \
    if (!a->field) return -1; \
} while (0)
    set_stage("DLSYM_XIF_API");
    LOAD(initialize, "_ZN4xXIF10initializeEv");
    LOAD(finalize, "_ZN4xXIF8finalizeEv");
    LOAD(getif_info, "_ZN4xXIF5GetIFI14xXIF_CStubInfoEEiPKcPPT_P18xXIF_CErrorHandlerj");
    LOAD(release_if, "_ZN4xXIF9ReleaseIFEP10xXIF_CStub");
    LOAD(info_function_get, "_ZN14xXIF_CStubInfo27info_function_of_syscon_getEP18XIF_FunctionStatusPi");
#undef LOAD

    Dl_info di;
    memset(&di, 0, sizeof(di));
    if (dladdr((void *)a->initialize, &di) != 0 && di.dli_fbase) {
        g_libx2_base = (uintptr_t)di.dli_fbase;
        printf("LIBX2_BASE=%p\n", di.dli_fbase);
    }
    printf("XIF_INIT_PTR=%p\n", (void *)a->initialize);
    printf("GETIF_INFO_PTR=%p\n", (void *)a->getif_info);
    fflush(stdout);
    return 0;
}

static const char *function_name(int fn) {
    if (fn == FRANK_FUNCTION_TV) return "TV";
    if (fn == FRANK_FUNCTION_AUDIO) return "AUDIO";
    return "OTHER";
}

static int read_function(struct api *a, int *fn) {
    void *info = NULL;

    set_stage("GETIF_INFO");
    int rc = a->getif_info("Info", &info, NULL, XIF_STATIC_SERVICE_LIST);
    printf("GETIF_INFO_RETURN rc=%d ptr=%p\n", rc, info);
    fflush(stdout);
    if (rc != 0 || !info) {
        fprintf(stderr, "GETIF_INFO_FAIL rc=%d ptr=%p\n", rc, info);
        return 20;
    }

    int value = -1;
    int server_rc = -9999;
    set_stage("INFO_FUNCTION_GET");
    int xif_rc = a->info_function_get(info, &value, &server_rc);
    printf("INFO_FUNCTION_GET_RETURN xif=%d server=%d value=%d\n",
           xif_rc, server_rc, value);
    fflush(stdout);

    set_stage("RELEASE_INFO");
    int release_rc = a->release_if(info);
    printf("RELEASE_INFO_RETURN rc=%d\n", release_rc);
    fflush(stdout);

    if (release_rc != 0)
        fprintf(stderr, "RELEASE_INFO_WARN rc=%d\n", release_rc);

    if (xif_rc != 0 || server_rc != 0) {
        fprintf(stderr, "FUNCTION_GET_FAIL xif=%d server=%d value=%d\n",
                xif_rc, server_rc, value);
        return 21;
    }

    *fn = value;
    return 0;
}

static void usage(const char *argv0) {
    fprintf(stderr, "Usage: %s [--libx2 PATH]\n", argv0);
}

int main(int argc, char **argv) {
    const char *lib = LIBX2_DEFAULT;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--libx2") && i + 1 < argc) {
            lib = argv[++i];
        } else {
            usage(argv[0]);
            return 2;
        }
    }

    if (install_crash_handlers() != 0) {
        fprintf(stderr, "CRASH_HANDLER_INSTALL_FAIL\n");
        return 3;
    }
    printf("GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR\n");

    if (load_frank_pthread() != 0) return 4;

    struct api a;
    if (load_api(&a, lib) != 0) return 10;

    set_stage("XIF_INITIALIZE");
    int init_rc = a.initialize();
    printf("XIF_INITIALIZE_RETURN rc=%d\n", init_rc);
    fflush(stdout);
    if (init_rc != 0) {
        fprintf(stderr, "XIF_INIT_FAIL rc=%d\n", init_rc);
        dlclose(a.h);
        return 11;
    }

    int fn = -1;
    int rc = read_function(&a, &fn);

    set_stage("XIF_FINALIZE");
    int fin_rc = a.finalize();
    printf("XIF_FINALIZE_RETURN rc=%d\n", fin_rc);
    fflush(stdout);
    if (fin_rc != 0)
        fprintf(stderr, "XIF_FINALIZE_WARN rc=%d\n", fin_rc);

    set_stage("DLCLOSE_LIBX2");
    dlclose(a.h);
    if (g_pthread_h) dlclose(g_pthread_h);

    if (rc != 0) return rc;

    printf("FRANK_FUNCTION=%d (%s)\n", fn, function_name(fn));
    printf("GATE_A_STATUS_PASS\n");
    return 0;
}
