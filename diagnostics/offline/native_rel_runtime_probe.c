/* Original laboratory fixture only; never pass a Sony or unknown module. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>

struct probe_header { void *loader_word; uint32_t version, size; };
typedef void *(*entry_fn)(void *, uint32_t);

static int probe(void *handle) {
    const uint32_t *flag = dlsym(handle, "___frankabiprobe_export_flag");
    void *symbol = dlsym(handle, "___frankabiprobe_indexfunc_0");
    entry_fn *table = dlsym(handle, "___frankabiprobe_index_functions");
    entry_fn entry = NULL;
    if (!flag || !symbol || !table || sizeof(entry) != sizeof(symbol)) return 1;
    memcpy(&entry, &symbol, sizeof(entry));
    if (*flag != 0 || table[0] != entry || table[1] != NULL) return 2;
    if (entry(NULL, 0) || entry(NULL, 1) || entry(NULL, 2) || entry(NULL, 4)) return 3;
    struct probe_header *header = table[0](NULL, 3);
    if (!header || header->loader_word || header->version != 1 ||
        header->size != sizeof(*header)) return 4;
    /* Emulate the reserved loader word, not a Sony handle or admission call. */
    unsigned char marker = 0;
    header->loader_word = &marker;
    if (entry(NULL, 3) != header || header->loader_word != &marker ||
        header->version != 1 || header->size != sizeof(*header)) return 5;
    header->loader_word = NULL;
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2) return 64;
    void *handle = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
    if (!handle) { fprintf(stderr, "dlopen: %s\n", dlerror()); return 65; }
    int status = probe(handle);
    if (dlclose(handle) != 0) return 66;
    if (status) { fprintf(stderr, "fixture invariant %d failed\n", status); return status; }
    printf("FRANK_REL_FIXTURE_OK pointer_bytes=%zu header_bytes=%zu\n",
           sizeof(void *), sizeof(struct probe_header));
    return 0;
}
