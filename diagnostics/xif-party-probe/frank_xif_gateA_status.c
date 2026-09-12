#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

#define LIBX2_DEFAULT "/usr/local/lib/libX2.so"
#define XIF_STATIC_SERVICE_LIST 1U
#define FRANK_FUNCTION_TV 4
#define FRANK_FUNCTION_AUDIO 9

typedef int (*fn_xif_initialize)(void);
typedef int (*fn_xif_finalize)(void);
typedef int (*fn_getif_info)(const char *, void **, void *, unsigned int);
typedef int (*fn_release_if)(void *);
typedef int (*fn_info_function_get)(void *, int *, int *);

struct api {
    void *h;
    fn_xif_initialize initialize;
    fn_xif_finalize finalize;
    fn_getif_info getif_info;
    fn_release_if release_if;
    fn_info_function_get info_function_get;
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
    printf("LIBX2_BINDING=LAZY\n");

    /*
     * libX2.so was built as a bdpprog sibling dependency and contains PLT
     * references to host-provided libraries (for example SQLite/graphics)
     * that are not listed in libX2.so's own DT_NEEDED set.  The Gate A Info
     * path does not use those unrelated subsystems.  RTLD_LAZY therefore
     * matches the narrow standalone-client use: resolve only symbols that are
     * actually called, while keeping libX2 global for its generated stubs.
     */
    a->h = dlopen(path, RTLD_LAZY | RTLD_GLOBAL);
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
    LOAD(release_if, "_ZN4xXIF9ReleaseIFEP10xXIF_CStub");
    LOAD(info_function_get, "_ZN14xXIF_CStubInfo27info_function_of_syscon_getEP18XIF_FunctionStatusPi");
#undef LOAD
    return 0;
}

static const char *function_name(int fn) {
    if (fn == FRANK_FUNCTION_TV) return "TV";
    if (fn == FRANK_FUNCTION_AUDIO) return "AUDIO";
    return "OTHER";
}

static int read_function(struct api *a, int *fn) {
    void *info = NULL;
    int rc = a->getif_info("Info", &info, NULL, XIF_STATIC_SERVICE_LIST);
    if (rc != 0 || !info) {
        fprintf(stderr, "GETIF_INFO_FAIL rc=%d ptr=%p\n", rc, info);
        return 20;
    }

    int value = -1;
    int server_rc = -9999;
    int xif_rc = a->info_function_get(info, &value, &server_rc);
    int release_rc = a->release_if(info);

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

    struct api a;
    if (load_api(&a, lib) != 0) return 10;

    int init_rc = a.initialize();
    if (init_rc != 0) {
        fprintf(stderr, "XIF_INIT_FAIL rc=%d\n", init_rc);
        dlclose(a.h);
        return 11;
    }

    int fn = -1;
    int rc = read_function(&a, &fn);

    int fin_rc = a.finalize();
    if (fin_rc != 0)
        fprintf(stderr, "XIF_FINALIZE_WARN rc=%d\n", fin_rc);
    dlclose(a.h);

    if (rc != 0) return rc;

    printf("FRANK_FUNCTION=%d (%s)\n", fn, function_name(fn));
    printf("GATE_A_STATUS_PASS\n");
    return 0;
}
