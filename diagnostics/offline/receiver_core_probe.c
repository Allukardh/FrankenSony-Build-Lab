/* File-free, network-free dependency smoke test; not a receiver. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <popt.h>
#include <libconfig.h>
#include <mbedtls/sha256.h>
#include <mbedtls/entropy.h>

static void require(int condition, const char *name) {
    if (!condition) { fprintf(stderr, "FAIL: %s\n", name); exit(1); }
    printf("PASS: %s\n", name);
}
int main(void) {
    int parsed = 0;
    const char *args[] = {"probe", "--value", "563", NULL};
    const struct poptOption options[] = {
        {"value", 'v', POPT_ARG_INT, &parsed, 0, NULL, NULL},
        POPT_TABLEEND
    };
    poptContext p = poptGetContext("probe", 3, args, options, 0);
    require(p != NULL, "popt context");
    require(poptGetNextOpt(p) == -1 && parsed == 563, "popt integer parsing");
    poptFreeContext(p);
    config_t config;
    config_init(&config);
    require(config_read_string(&config, "value = 563;") == CONFIG_TRUE, "libconfig parse");
    int value = 0;
    require(config_lookup_int(&config, "value", &value) && value == 563, "libconfig lookup");
    config_destroy(&config);
    static const unsigned char expected[32] = {
        0xba,0x78,0x16,0xbf,0x8f,0x01,0xcf,0xea,0x41,0x41,0x40,0xde,0x5d,0xae,0x22,0x23,
        0xb0,0x03,0x61,0xa3,0x96,0x17,0x7a,0x9c,0xb4,0x10,0xff,0x61,0xf2,0x00,0x15,0xad
    };
    unsigned char digest[32];
    require(mbedtls_sha256((const unsigned char *)"abc", 3, digest, 0) == 0 &&
            memcmp(digest, expected, sizeof digest) == 0, "Mbed TLS SHA256 reference");
    mbedtls_entropy_context entropy;
    unsigned char random_bytes[32];
    mbedtls_entropy_init(&entropy);
    require(mbedtls_entropy_func(&entropy, random_bytes, sizeof random_bytes) == 0,
            "Mbed TLS entropy API returned success");
    mbedtls_entropy_free(&entropy);
    return 0;
}
