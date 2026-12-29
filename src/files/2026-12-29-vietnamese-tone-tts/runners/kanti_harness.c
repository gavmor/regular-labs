#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <time.h>
#include "kt.h"
#include "g2p.h"

static void le(FILE *f, uint32_t x, int n) { while (n--) { fputc(x & 255, f); x >>= 8; } }
static void header(FILE *f, uint32_t n) {
    fwrite("RIFF", 1, 4, f); le(f, 36+n, 4); fwrite("WAVEfmt ", 1, 8, f);
    le(f, 16, 4); le(f, 1, 2); le(f, 1, 2); le(f, 24000, 4);
    le(f, 48000, 4); le(f, 2, 2); le(f, 16, 2);
    fwrite("data", 1, 4, f); le(f, n, 4);
}
static void sink(const int16_t *p, int n, void *ctx) {
    FILE *f = ctx; for (int i=0; i<n; i++) le(f, (uint16_t)p[i], 2);
}
static double seconds(struct timespec t) { return t.tv_sec + t.tv_nsec / 1e9; }
int main(int argc, char **argv) {
    if (argc != 5 || (strcmp(argv[1], "text") && strcmp(argv[1], "ids"))) return 2;
    char *end; unsigned long seed = strtoul(argv[2], &end, 10);
    if (*end || seed > UINT32_MAX) return 2;
    struct timespec a,b,c; clock_gettime(CLOCK_MONOTONIC, &a); kt_init(); clock_gettime(CLOCK_MONOTONIC, &b);
    FILE *out = fopen(argv[4], "wb"); if (!out) { perror("fopen"); return 1; }
    header(out, 0); struct timespec start; clock_gettime(CLOCK_MONOTONIC, &start);
    int n;
    if (!strcmp(argv[1], "ids")) {
        const uint8_t ids[] = {ESP_PH_PAD, ESP_PH_NG, ESP_PH_AO, ESP_PH_LONG, ESP_PH_J, ESP_PH_PAD};
        n = kt_ids(ids, (int)sizeof ids, (uint32_t)seed, sink, out);
    } else n = kt_say(argv[3], (uint32_t)seed, sink, out);
    clock_gettime(CLOCK_MONOTONIC, &c);
    if (n <= 0 || ferror(out) || fseek(out, 0, SEEK_SET)) { fclose(out); remove(argv[4]); fprintf(stderr,"synthesis failed: %d\n",n); return 1; }
    header(out, (uint32_t)n * 2); int err = ferror(out); if (fclose(out)) err = 1;
    if (err) { remove(argv[4]); return 1; }
    struct rusage r; if (getrusage(RUSAGE_SELF, &r)) { remove(argv[4]); return 1; }
    printf("{\"samples\":%d,\"sample_rate\":24000,\"setup_seconds\":%.9f,\"synthesis_seconds\":%.9f,\"peak_rss_bytes\":%ld}\n", n, seconds(b)-seconds(a), seconds(c)-seconds(start), r.ru_maxrss*1024L);
    return 0;
}
