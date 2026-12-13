/* Classify Q6 snakepits with at least VMIN vertices and at most KMAX components, up to Aut(Q6).
   Every Q6 pit S, split along a least-used coordinate with its heavier half first, is (P0, P1) with P0, P1 Q5 pits,
   v(P0) >= v(P1); after an automorphism fixing that coordinate, P0 is a Q5 class representative. So it suffices to
   take P0 over Q5 representatives with v(P0) >= ceil(VMIN/2) and P1 over all Q5 pits with VMIN - v(P0) <= v(P1) <= v(P0),
   keep unions that are pits whose coordinate 5 is least used, and deduplicate by canonical form.
   Usage: q6layers VMIN KMAX OUTFILE [REP_START REP_STEP]   (output: one line "mask_hex v e k" per class) */
#include "pit.h"

typedef struct { int mask, low, e, c, v; signed char comp[16]; int dc[4]; } Q4P;
static Q4P q4[20000]; static int nq4 = 0;
static int fnd(int *p, int x) { while (p[x] != x) x = p[x] = p[p[x]]; return x; }

typedef struct { uint64_t *key; size_t cap, n; } h64;
static void h_init(h64 *h, size_t cap) { h->cap = cap; h->n = 0; h->key = calloc(cap, 8); }
static int h_add(h64 *h, uint64_t k);
static void h_grow(h64 *h) { h64 g; h_init(&g, h->cap * 2); for (size_t i = 0; i < h->cap; i++) if (h->key[i]) h_add(&g, h->key[i]); free(h->key); *h = g; }
static int h_add(h64 *h, uint64_t k) { /* k != 0 */
  if (h->n * 2 >= h->cap) h_grow(h);
  uint64_t x = k * 0x9E3779B97F4A7C15ULL; x ^= x >> 31; size_t i = x & (h->cap - 1);
  while (h->key[i]) { if (h->key[i] == k) return 0; i = (i + 1) & (h->cap - 1); }
  h->key[i] = k; h->n++; return 1;
}

int main(int argc, char **argv) {
  int VMIN = atoi(argv[1]), KMAX = atoi(argv[2]); const char *out = argv[3];
  int RS = argc > 4 ? atoi(argv[4]) : 0, RT = argc > 5 ? atoi(argv[5]) : 1;
  for (int m = 0; m < (1 << 16); m++) {
    int par[16], deg[16] = {0}, e = 0, bad = 0, dc[4] = {0};
    for (int v = 0; v < 16; v++) par[v] = v;
    for (int v = 0; v < 16 && !bad; v++) if (m >> v & 1)
      for (int i = 0; i < 4; i++) { int w = v ^ (1 << i); if (m >> w & 1) { deg[v]++;
        if (v < w) { e++; dc[i]++; int a = fnd(par, v), b = fnd(par, w); if (a == b) bad = 1; else par[a] = b; } } }
    for (int v = 0; v < 16; v++) if ((m >> v & 1) && deg[v] > 2) bad = 1;
    if (bad) continue;
    Q4P *s = &q4[nq4++]; s->mask = m; s->e = e; s->low = 0; s->c = 0; s->v = __builtin_popcount(m); memcpy(s->dc, dc, sizeof dc);
    memset(s->comp, -1, 16);
    for (int v = 0; v < 16; v++) if (m >> v & 1) { if (deg[v] <= 1) s->low |= 1 << v; }
    int id[16]; for (int v = 0; v < 16; v++) id[v] = -1;
    for (int v = 0; v < 16; v++) if (m >> v & 1) { int r = fnd(par, v); if (id[r] < 0) id[r] = s->c++; s->comp[v] = id[r]; }
  }
  /* Q5 representatives with v >= ceil(VMIN/2) */
  int v0min = (VMIN + 1) / 2;
  static uint32_t reps[100000]; int nrep = 0;
  for (int a = 0; a < nq4; a++) for (int b = 0; b < nq4; b++) {
    Q4P *x = &q4[a], *y = &q4[b];
    if (x->v + y->v < v0min) continue;
    int I = x->mask & y->mask; if (I & ~(x->low & y->low)) continue;
    int p[32]; for (int t = 0; t < x->c + y->c; t++) p[t] = t; int cyc = 0;
    for (int v = 0; v < 16 && !cyc; v++) if (I >> v & 1) { int r1 = fnd(p, x->comp[v]), r2 = fnd(p, x->c + y->comp[v]); if (r1 == r2) cyc = 1; else p[r1] = r2; }
    if (cyc) continue;
    m128 S = {(uint64_t)(uint32_t)(x->mask | (y->mask << 16)), 0}; pitinfo P; pit_analyse(5, S, &P);
    m128 c = canon(5, S, &P); if (m_eq(c, S)) reps[nrep++] = (uint32_t)S.lo;
  }
  fprintf(stderr, "Q5 reps with v >= %d: %d\n", v0min, nrep);
  g_n = 0;
  h64 H; h_init(&H, 1 << 20);
  long long tried = 0, pits = 0;
  pitinfo P0, P;
  for (int r = RS; r < nrep; r += RT) {
    uint32_t m0 = reps[r]; m128 S0 = {m0, 0}; pit_analyse(5, S0, &P0);
    uint32_t interior = m0 & ~(uint32_t)P0.low.lo;
    int v0 = P0.v, v1min = VMIN - v0 > 0 ? VMIN - v0 : 0;
    /* filter Q4 pits for each half of P1 */
    static int L0[20000], L1[20000]; int n0 = 0, n1 = 0;
    for (int a = 0; a < nq4; a++) { if (!(q4[a].mask & (interior & 0xFFFF))) L0[n0++] = a; if (!(q4[a].mask & (interior >> 16))) L1[n1++] = a; }
    for (int ia = 0; ia < n0; ia++) for (int ib = 0; ib < n1; ib++) {
      Q4P *x = &q4[L0[ia]], *y = &q4[L1[ib]];
      int v1 = x->v + y->v; if (v1 < v1min || v1 > v0) continue;
      int I = x->mask & y->mask; if (I & ~(x->low & y->low)) continue;
      int p[32]; for (int t = 0; t < x->c + y->c; t++) p[t] = t; int cyc = 0;
      for (int v = 0; v < 16 && !cyc; v++) if (I >> v & 1) { int r1 = fnd(p, x->comp[v]), r2 = fnd(p, x->c + y->comp[v]); if (r1 == r2) cyc = 1; else p[r1] = r2; }
      if (cyc) continue;
      uint32_t m1 = (uint32_t)(x->mask | (y->mask << 16));
      tried++;
      m128 S = {(uint64_t)m0 | ((uint64_t)m1 << 32), 0};
      pit_analyse(6, S, &P);
      if (!P.ok || P.k > KMAX) continue;
      int least = 1; for (int j = 0; j < 5; j++) if (P.dc[j] < P.dc[5]) least = 0;
      if (!least) continue;
      pits++;
      m128 c = canon(6, S, &P);
      h_add(&H, c.lo);
    }
    if ((r - RS) / RT % 10 == 0) fprintf(stderr, "rep %d/%d v0=%d tried %lld pits %lld classes %zu\n", r, nrep, v0, tried, pits, H.n);
  }
  FILE *f = fopen(out, "w");
  for (size_t i = 0; i < H.cap; i++) if (H.key[i]) { m128 S = {H.key[i], 0}; pit_analyse(6, S, &P); fprintf(f, "%016llx %d %d %d\n", (unsigned long long)H.key[i], P.v, P.e, P.k); }
  fclose(f);
  fprintf(stderr, "done: tried %lld pits %lld classes %zu\n", tried, pits, H.n);
  return 0;
}
