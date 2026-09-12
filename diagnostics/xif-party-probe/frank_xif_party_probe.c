#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define LIBX2_DEFAULT "/usr/local/lib/libX2.so"
#define XIF_STATIC_SERVICE_LIST 1U
#define FRANK_FUNCTION_TV 4
#define FRANK_FUNCTION_AUDIO 9
#define PARTY_FREQ_44100 1
#define PARTY_STOP_NORMAL 0
#define PARTY_OBJECT_ALLOC 256U
#define GATE_B_SETTLE_SECONDS 1U

/* libX2.so static client-info record: 104 bytes. */
struct xif_client_info {
    char service_name[12];
    char identity[16];
    int32_t communication_type;
    char endpoint[72];
};

typedef int (*fn_xif_initialize)(void);
typedef int (*fn_xif_finalize)(void);
typedef int (*fn_getif)(const char *, void **, void *, unsigned int);
typedef int (*fn_release_if)(void *);
typedef int (*fn_info_function_get)(void *, int *, int *);
typedef int (*fn_get_client_info)(const char *, unsigned int, struct xif_client_info *);
typedef void *(*fn_operator_new)(unsigned int);
typedef void (*fn_party_ctor)(void *, const char *);
typedef void (*fn_party_delete)(void *);
typedef void (*fn_post_constructor)(void *, void *, int);
typedef int (*fn_get_interface)(void *);
typedef int (*fn_party_freq)(void *, int, int *);
typedef int (*fn_party_stop)(void *, int, int *);
typedef int (*fn_playback_party_start)(void *, int *);

struct api {
    void *h;
    fn_xif_initialize initialize;
    fn_xif_finalize finalize;
    fn_getif getif_info;
    fn_getif getif_playback;
    fn_release_if release_if;
    fn_info_function_get info_function_get;
    fn_get_client_info get_client_info;
    fn_operator_new operator_new;
    fn_party_ctor party_ctor;
    fn_party_delete party_delete;
    fn_post_constructor post_constructor;
    fn_get_interface get_interface;
    fn_party_freq party_freq;
    fn_party_stop party_stop;
    fn_playback_party_start playback_party_start;
};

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

static int load_api(struct api *a, const char *path) {
    memset(a, 0, sizeof(*a));
    printf("LIBX2=%s\n", path);

    /* RTLD_GLOBAL keeps libX2's libstdc++ dependency visible for the exact
       operator-new lookup used by the generated Sony GetIF<> pattern. */
    a->h = dlopen(path, RTLD_NOW | RTLD_GLOBAL);
    if (!a->h) {
        fprintf(stderr, "DLOPEN_FAIL %s: %s\n", path, dlerror());
        return -1;
    }

#define LOAD(field, name) do { \
    a->field = (void *)need_sym(a->h, name); \
    if (!a->field) return -1; \
} while (0)
    LOAD(initialize, "_ZN4xXIF10initializeEv");
    LOAD(finalize, "_ZN4xXIF8finalizeEv");
    LOAD(getif_info, "_ZN4xXIF5GetIFI14xXIF_CStubInfoEEiPKcPPT_P18xXIF_CErrorHandlerj");
    LOAD(getif_playback, "_ZN4xXIF5GetIFI18xXIF_CStubPlaybackEEiPKcPPT_P18xXIF_CErrorHandlerj");
    LOAD(release_if, "_ZN4xXIF9ReleaseIFEP10xXIF_CStub");
    LOAD(info_function_get, "_ZN14xXIF_CStubInfo27info_function_of_syscon_getEP18XIF_FunctionStatusPi");
    LOAD(get_client_info, "_ZN4xXIF13getClientInfoEPKcjP15xXIF_ClientInfo");

    a->operator_new = (fn_operator_new)need_sym(RTLD_DEFAULT, "_Znwj");
    if (!a->operator_new) return -1;

    LOAD(party_ctor, "_ZN15xXIF_CStubPartyC1EPKc");
    LOAD(party_delete, "_ZN15xXIF_CStubPartyD0Ev");
    LOAD(post_constructor, "_ZN10xXIF_CStub15postConstructorEP18xXIF_CErrorHandler23xXIF_COMMUNICATION_TYPE");
    LOAD(get_interface, "_ZN10xXIF_CStub12GetInterfaceEv");
    LOAD(party_freq, "_ZN15xXIF_CStubParty32config_party_audio_frequency_setE19XIF_ConfigPartyFreqPi");
    LOAD(party_stop, "_ZN15xXIF_CStubParty14pbk_party_stopE24XIF_ConfigPartyStopStatePi");
    LOAD(playback_party_start, "_ZN18xXIF_CStubPlayback24pbk_party_listener_startEPi");
#undef LOAD
    return 0;
}

static int acquire_builtin(fn_getif getter, const char *name, void **out) {
    *out = NULL;
    int rc = getter(name, out, NULL, XIF_STATIC_SERVICE_LIST);
    if (rc != 0 || !*out) {
        fprintf(stderr, "GETIF_%s_FAIL rc=%d ptr=%p\n", name, rc, *out);
        return -1;
    }
    return 0;
}

static int acquire_party(struct api *a, void **out) {
    struct xif_client_info ci;
    memset(&ci, 0, sizeof(ci));
    *out = NULL;

    int rc = a->get_client_info("Party", XIF_STATIC_SERVICE_LIST, &ci);
    if (rc != 0) {
        fprintf(stderr, "PARTY_CLIENT_INFO_FAIL rc=%d\n", rc);
        return -1;
    }

    ci.service_name[sizeof(ci.service_name) - 1] = '\0';
    ci.endpoint[sizeof(ci.endpoint) - 1] = '\0';
    printf("PARTY_CLIENT_INFO service=%s comm=%d endpoint=%s\n",
           ci.service_name, (int)ci.communication_type, ci.endpoint);

    void *obj = a->operator_new(PARTY_OBJECT_ALLOC);
    if (!obj) {
        fprintf(stderr, "PARTY_ALLOC_FAIL\n");
        return -1;
    }

    /* This mirrors libX2 GetIF<> exactly: 1-arg generated-stub ctor,
       postConstructor(errorHandler, communicationType), then GetInterface(). */
    a->party_ctor(obj, ci.endpoint);
    a->post_constructor(obj, NULL, ci.communication_type);
    rc = a->get_interface(obj);
    if (rc != 0) {
        fprintf(stderr, "PARTY_GETINTERFACE_FAIL rc=%d\n", rc);
        /* GetIF<> uses the generated stub's deleting destructor directly on
           this pre-registration failure path; do not call ReleaseIF here. */
        a->party_delete(obj);
        return -1;
    }

    *out = obj;
    return 0;
}

static int get_function(struct api *a, void *info, int *fn) {
    int server_rc = -9999;
    int value = -1;
    int xif_rc = a->info_function_get(info, &value, &server_rc);
    if (xif_rc != 0 || server_rc != 0) {
        fprintf(stderr, "FUNCTION_GET_FAIL xif=%d server=%d value=%d\n",
                xif_rc, server_rc, value);
        return -1;
    }
    *fn = value;
    return 0;
}

static const char *function_name(int fn) {
    if (fn == FRANK_FUNCTION_TV) return "TV";
    if (fn == FRANK_FUNCTION_AUDIO) return "AUDIO";
    return "OTHER";
}

static int stop_party_once(struct api *a, void *party, const char *tag) {
    int server_rc = -9999;
    int xif_rc = a->party_stop(party, PARTY_STOP_NORMAL, &server_rc);
    printf("%s state=%d xif=%d server=%d\n",
           tag, PARTY_STOP_NORMAL, xif_rc, server_rc);
    return (xif_rc == 0 && server_rc == 0) ? 0 : -1;
}

static int cmd_cycle(struct api *a) {
    void *info = NULL;
    void *playback = NULL;
    void *party = NULL;
    int fn_before = -1;
    int fn_running = -1;
    int fn_after_stop = -1;
    int server_rc = -9999;
    int started = 0;
    int stop_attempted = 0;
    int ret = 1;

    if (acquire_builtin(a->getif_info, "Info", &info) != 0) return 30;
    if (get_function(a, info, &fn_before) != 0) {
        ret = 31;
        goto out;
    }

    printf("FUNCTION_BEFORE=%d (%s)\n", fn_before, function_name(fn_before));
    if (fn_before != FRANK_FUNCTION_AUDIO) {
        fprintf(stderr, "REFUSE_CYCLE: Frank is not on AUDIO(9)\n");
        ret = 32;
        goto out;
    }

    if (acquire_builtin(a->getif_playback, "Playback", &playback) != 0) {
        ret = 33;
        goto out;
    }
    if (acquire_party(a, &party) != 0) {
        ret = 34;
        goto out;
    }

    server_rc = -9999;
    int xif_rc = a->party_freq(party, PARTY_FREQ_44100, &server_rc);
    printf("PARTY_FREQ_44100 xif=%d server=%d\n", xif_rc, server_rc);
    if (xif_rc != 0 || server_rc != 0) {
        ret = 35;
        goto out;
    }

    server_rc = -9999;
    xif_rc = a->playback_party_start(playback, &server_rc);
    printf("PARTY_START xif=%d server=%d\n", xif_rc, server_rc);
    if (xif_rc != 0 || server_rc != 0) {
        ret = 36;
        goto out;
    }
    started = 1;

    /* The XIF server posts the playback request into bdpprog's app manager.
       Give that asynchronous path time to settle before observing the source. */
    sleep(GATE_B_SETTLE_SECONDS);

    if (get_function(a, info, &fn_running) != 0) {
        ret = 37;
        goto rollback;
    }
    printf("FUNCTION_WHILE_PARTY=%d (%s)\n", fn_running, function_name(fn_running));
    if (fn_running != FRANK_FUNCTION_AUDIO) {
        fprintf(stderr, "SOURCE_INVARIANT_FAIL: PARTY start changed source\n");
        ret = 38;
        goto rollback;
    }

    stop_attempted = 1;
    if (stop_party_once(a, party, "PARTY_STOP_NORMAL") != 0) {
        fprintf(stderr, "PARTY_STOP_FAIL\n");
        ret = 39;
        goto out;
    }
    started = 0;

    sleep(GATE_B_SETTLE_SECONDS);

    if (get_function(a, info, &fn_after_stop) != 0) {
        ret = 40;
        goto out;
    }
    printf("FUNCTION_AFTER_STOP=%d (%s)\n",
           fn_after_stop, function_name(fn_after_stop));
    if (fn_after_stop != FRANK_FUNCTION_AUDIO) {
        fprintf(stderr, "SOURCE_AFTER_STOP_FAIL: source is not AUDIO(9)\n");
        ret = 41;
        goto out;
    }

    printf("GATE_B_CYCLE_PASS\n");
    ret = 0;
    goto out;

rollback:
    if (started && party && !stop_attempted) {
        stop_attempted = 1;
        if (stop_party_once(a, party, "ROLLBACK_PARTY_STOP") == 0)
            started = 0;
        else
            fprintf(stderr, "ROLLBACK_PARTY_STOP_FAIL\n");
    }

out:
    if (started && party && !stop_attempted) {
        /* Last-resort cleanup for any future branch added after a successful
           start. Exactly one stop attempt is made; never double-stop blindly. */
        stop_attempted = 1;
        if (stop_party_once(a, party, "CLEANUP_PARTY_STOP") == 0)
            started = 0;
        else
            fprintf(stderr, "CLEANUP_PARTY_STOP_FAIL\n");
    }

    if (party) a->release_if(party);
    if (playback) a->release_if(playback);
    if (info) a->release_if(info);
    return ret;
}

static int cmd_emergency_stop(struct api *a) {
    void *party = NULL;
    if (acquire_party(a, &party) != 0) return 50;

    int rc = stop_party_once(a, party, "EMERGENCY_PARTY_STOP");
    a->release_if(party);
    if (rc != 0) return 51;

    printf("EMERGENCY_STOP_PASS\n");
    return 0;
}

static void usage(const char *argv0) {
    fprintf(stderr,
            "Usage: %s [--libx2 PATH] --active cycle\n"
            "       %s [--libx2 PATH] --active emergency-stop\n"
            "\n"
            "This is Gate B lifecycle bench code. Gate A uses the separate\n"
            "frank_xif_gateA_status binary. No PCM API is present here.\n",
            argv0, argv0);
}

int main(int argc, char **argv) {
    const char *lib = LIBX2_DEFAULT;
    const char *cmd = NULL;
    int active = 0;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--libx2") && i + 1 < argc)
            lib = argv[++i];
        else if (!strcmp(argv[i], "--active"))
            active = 1;
        else if (!cmd)
            cmd = argv[i];
        else {
            usage(argv[0]);
            return 2;
        }
    }

    if (!cmd || !active) {
        fprintf(stderr, "REFUSE_ACTIVE: Gate B requires an explicit --active command\n");
        usage(argv[0]);
        return 3;
    }

    struct api a;
    if (load_api(&a, lib) != 0) return 10;

    int init_rc = a.initialize();
    if (init_rc != 0) {
        fprintf(stderr, "XIF_INIT_FAIL rc=%d\n", init_rc);
        dlclose(a.h);
        return 11;
    }

    int rc;
    if (!strcmp(cmd, "cycle"))
        rc = cmd_cycle(&a);
    else if (!strcmp(cmd, "emergency-stop"))
        rc = cmd_emergency_stop(&a);
    else {
        usage(argv[0]);
        rc = 2;
    }

    int fin_rc = a.finalize();
    if (fin_rc != 0)
        fprintf(stderr, "XIF_FINALIZE_WARN rc=%d\n", fin_rc);
    dlclose(a.h);
    return rc;
}
