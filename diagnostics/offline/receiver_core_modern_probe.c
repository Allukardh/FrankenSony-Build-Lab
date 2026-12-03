/* File-free, network-free dependency smoke test; not a receiver. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <popt.h>
#include <libconfig.h>
#include <psa/crypto.h>
#include <mbedtls/ssl.h>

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
    size_t digest_len = 0;
    require(psa_crypto_init() == PSA_SUCCESS, "PSA initialization");
    require(psa_hash_compute(PSA_ALG_SHA_256, (const unsigned char *)"abc", 3,
                            digest, sizeof digest, &digest_len) == PSA_SUCCESS &&
            digest_len == sizeof expected && memcmp(digest, expected, sizeof digest) == 0,
            "PSA SHA256 reference");
    unsigned char random_bytes[32];
    require(psa_generate_random(random_bytes, sizeof random_bytes) == PSA_SUCCESS,
            "PSA random API returned success");
    mbedtls_ssl_context ssl;
    mbedtls_ssl_init(&ssl);
    mbedtls_ssl_free(&ssl);
    require(1, "Mbed TLS SSL context");
    return 0;
}
