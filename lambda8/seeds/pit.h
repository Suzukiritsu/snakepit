/* Snakepit utilities for Q_n, n <= 7, vertex sets as 128-bit masks (lo = vertices 0..63, hi = 64..127). */
#ifndef PIT_H
#define PIT_H
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

typedef struct { uint64_t lo, hi; } m128;

static inline int m_get(m128 m, int v) { return v < 64 ? (int)((m.lo >> v) & 1) : (int)((m.hi >> (v - 64)) & 1); }
static inline void m_set(m128 *m, int v) { if (v < 64) m->lo |= 1ULL << v; else m->hi |= 1ULL << (v - 64); }
static inline int m_eq(m128 a, m128 b) { return a.lo == b.lo && a.hi == b.hi; }
static inline int m_gt(m128 a, m128 b) { return a.hi != b.hi ? a.hi > b.hi : a.lo > b.lo; }
static inline int m_pop(m128 m) { return __builtin_popcountll(m.lo) + __builtin_popcountll(m.hi); }

typedef struct {
  int n, v, e, k, ok;            /* ok = induced linear forest */
  int deg[128];
  int comp[128];                 /* component id, -1 if not in set */
  int csize[128];                /* edges of component id */
  int dc[8];                     /* edges per direction */
  m128 low;                      /* vertices of degree <= 1 */
} pitinfo;

static int pf_find(int *p, int x) { while (p[x] != x) x = p[x] = p[p[x]]; return x; }

/* Full analysis of a vertex set in Q_n. */
static void pit_analyse(int n, m128 S, pitinfo *P) {
  int N = 1 << n, par[128];
  P->n = n; P->v = 0; P->e = 0; P->k = 0; P->ok = 1; P->low.lo = P->low.hi = 0;
  memset(P->dc, 0, sizeof P->dc);
  for (int u = 0; u < N; u++) { par[u] = u; P->deg[u] = 0; P->comp[u] = -1; }
  for (int u = 0; u < N; u++) if (m_get(S, u)) {
    P->v++;
    for (int j = 0; j < n; j++) { int w = u ^ (1 << j); if (m_get(S, w)) { P->deg[u]++;
      if (u < w) { P->e++; P->dc[j]++; int a = pf_find(par, u), b = pf_find(par, w); if (a == b) P->ok = 0; else par[a] = b; } } }
    if (P->deg[u] > 2) P->ok = 0;
    if (P->deg[u] <= 1) m_set(&P->low, u);
  }
  int id[128]; for (int u = 0; u < N; u++) id[u] = -1;
  for (int u = 0; u < N; u++) if (m_get(S, u)) { int r = pf_find(par, u); if (id[r] < 0) { id[r] = P->k; P->csize[P->k] = 0; P->k++; } P->comp[u] = id[r]; }
  for (int u = 0; u < N; u++) if (m_get(S, u)) P->csize[P->comp[u]] += P->deg[u];
  for (int c = 0; c < P->k; c++) P->csize[c] /= 2;
}

/* ---------- canonical form under Aut(Q_n) = translations x coordinate permutations ---------- */
/* image of S under v -> pi(v ^ t), where pi permutes coordinates: bit j of v goes to bit perm[j]. */
static int g_n = 0, g_np = 0;
static int g_perm[5040][7];
static int g_pv[5040][128];      /* pi applied to each vertex */

static void canon_init(int n) {
  if (g_n == n) return;
  g_n = n; g_np = 0;
  int p[7]; for (int i = 0; i < n; i++) p[i] = i;
  /* iterate permutations in lexicographic order */
  for (;;) {
    for (int i = 0; i < n; i++) g_perm[g_np][i] = p[i];
    for (int v = 0; v < (1 << n); v++) { int w = 0; for (int j = 0; j < n; j++) if ((v >> j) & 1) w |= 1 << p[j]; g_pv[g_np][v] = w; }
    g_np++;
    int i = n - 2; while (i >= 0 && p[i] > p[i + 1]) i--;
    if (i < 0) break;
    int j = n - 1; while (p[j] < p[i]) j--;
    int t = p[i]; p[i] = p[j]; p[j] = t;
    for (int a = i + 1, b = n - 1; a < b; a++, b--) { t = p[a]; p[a] = p[b]; p[b] = t; }
  }
}

/* Vertex invariant used to choose anchors: smaller is preferred. */
static long anchor_key(const pitinfo *P, int u) {
  /* degree first (ends and isolated vertices first), then size of component, then pit degree count of neighbours */
  int n = P->n, nd = 0;
  for (int j = 0; j < n; j++) { int w = u ^ (1 << j); if (P->comp[w] >= 0) nd += 1 + P->deg[w]; }
  return ((long)P->deg[u] << 24) | ((long)P->csize[P->comp[u]] << 12) | nd;
}

/* Canonical form: max image over (t in anchors, pi consistent with sorting directions by (dc desc)). */
static m128 canon(int n, m128 S, const pitinfo *P) {
  canon_init(n);
  int N = 1 << n;
  long best = -1; int anchors[128], na = 0;
  for (int u = 0; u < N; u++) if (P->comp[u] >= 0) { long key = anchor_key(P, u);
    if (best < 0 || key < best) { best = key; na = 0; } if (key == best) anchors[na++] = u; }
  /* allowed permutations: perm[j] = position of coordinate j; positions sorted so that dc decreasing:
     require dc[j] > dc[j'] => perm[j] < perm[j'] */
  static int allowed[5040]; int nal = 0;
  for (int q = 0; q < g_np; q++) { int ok = 1;
    for (int a = 0; a < n && ok; a++) for (int b = 0; b < n && ok; b++) if (P->dc[a] > P->dc[b] && g_perm[q][a] > g_perm[q][b]) ok = 0;
    if (ok) allowed[nal++] = q; }
  int verts[128], nv = 0; for (int u = 0; u < N; u++) if (P->comp[u] >= 0) verts[nv++] = u;
  m128 bestm = {0, 0}; int first = 1;
  for (int ai = 0; ai < na; ai++) { int t = anchors[ai];
    for (int qi = 0; qi < nal; qi++) { const int *pv = g_pv[allowed[qi]]; m128 im = {0, 0};
      for (int i = 0; i < nv; i++) m_set(&im, pv[verts[i] ^ t]);
      if (first || m_gt(im, bestm)) { bestm = im; first = 0; } } }
  return bestm;
}

/* ---------- hash set of m128 ---------- */
typedef struct { m128 *key; uint8_t *used; size_t cap, n; } hset;
static void hs_init(hset *h, size_t cap) { h->cap = cap; h->n = 0; h->key = calloc(cap, sizeof(m128)); h->used = calloc(cap, 1); }
static inline size_t hs_hash(m128 m) { uint64_t x = m.lo * 0x9E3779B97F4A7C15ULL ^ (m.hi + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; x ^= x >> 29; return (size_t)x; }
static void hs_grow(hset *h);
static int hs_add(hset *h, m128 m) {  /* returns 1 if new */
  if (h->n * 2 >= h->cap) hs_grow(h);
  size_t i = hs_hash(m) & (h->cap - 1);
  while (h->used[i]) { if (m_eq(h->key[i], m)) return 0; i = (i + 1) & (h->cap - 1); }
  h->used[i] = 1; h->key[i] = m; h->n++; return 1;
}
static void hs_grow(hset *h) {
  hset g; hs_init(&g, h->cap * 2);
  for (size_t i = 0; i < h->cap; i++) if (h->used[i]) hs_add(&g, h->key[i]);
  free(h->key); free(h->used); *h = g;
}
#endif
