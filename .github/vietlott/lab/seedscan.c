// Seed scan: does a common generator, reseeded with any second of the draw day (Unix time), reproduce the draw?
// stdin lines: day_start_unix N balls b1..bN (last = bonus when balls==7). Prints: day gen sampler second.
#include <stdio.h>
#include <stdint.h>
#include <string.h>
typedef struct { int g, p; uint32_t m; uint64_t j; uint32_t q[31]; } G;
static uint32_t K[400][31];
static void initK(void) {
  static uint32_t t[744][31];
  for (int i = 0; i < 31; i++) t[i][i] = 1;
  for (int i = 31; i < 34; i++) memcpy(t[i], t[i - 31], sizeof t[0]);
  for (int i = 34; i < 744; i++) for (int c = 0; c < 31; c++) t[i][c] = t[i - 31][c] + t[i - 3][c];
  for (int i = 0; i < 400; i++) memcpy(K[i], t[344 + i], sizeof t[0]);
}
static void seed(G *g, uint32_t s) {
  if (g->g == 0) g->m = s;                                              // MSVC rand
  else if (g->g == 2) g->j = ((uint64_t)s ^ 0x5DEECE66DULL) & ((1ULL << 48) - 1);  // java.util.Random
  else {                                                                // glibc rand
    int64_t w = (int32_t)(s ? s : 1); g->q[0] = (uint32_t)w; g->p = 0;
    for (int i = 1; i < 31; i++) { w = (w * 16807) % 2147483647; if (w < 0) w += 2147483647; g->q[i] = (uint32_t)w; }
  }
}
static uint32_t nx(G *g, uint32_t n) {
  if (g->g == 0) { g->m = g->m * 214013u + 2531011u; return ((g->m >> 16) & 0x7fff) % n; }
  if (g->g == 1) { uint32_t x = 0; if (g->p >= 400) return 0; for (int c = 0; c < 31; c++) x += K[g->p][c] * g->q[c]; g->p++; return (x >> 1) % n; }
  for (;;) {
    g->j = (g->j * 0x5DEECE66DULL + 0xB) & ((1ULL << 48) - 1); uint32_t b = g->j >> 17, v;
    if ((n & (0u - n)) == n) return (uint32_t)(((uint64_t)n * b) >> 31);
    v = b % n; if ((uint64_t)b - v + (n - 1) < (1ULL << 31)) return v;
  }
}
static int same(G *g, const int *T, int N, int balls, int shuffle) {
  uint64_t S = 0, u = 0; int a[64];
  for (int i = 0; i < 6; i++) S |= 1ULL << T[i];
  if (shuffle) for (int i = 0; i < N; i++) a[i] = i + 1;
  for (int c = 0; c < balls;) {
    int x;
    if (shuffle) { int k = c + nx(g, N - c); x = a[k]; a[k] = a[c]; a[c] = x; }
    else { x = nx(g, N) + 1; if (u >> x & 1) continue; u |= 1ULL << x; }
    if (c < 6 ? !(S >> x & 1) : x != T[6]) return 0;
    c++;
  }
  return 1;
}
int main(void) {
  static const char *names[] = {"msvc", "glibc", "java"}; long base; int N, balls, T[7]; G g; initK();
  while (scanf("%ld %d %d", &base, &N, &balls) == 3) {
    for (int i = 0; i < balls; i++) if (scanf("%d", T + i) != 1) return 1;
    for (int k = 0; k < 3; k++) for (int m = 0; m < 2; m++) for (long s = 0; s < 86400; s++) {
      g.g = k; seed(&g, (uint32_t)(base + s));
      if (same(&g, T, N, balls, m)) printf("%ld %s %s %ld\n", base, names[k], m ? "shuffle" : "reject", s);
    }
  }
  return 0;
}
