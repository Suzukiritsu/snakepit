/* Completion of a Q7 seed by depth-first search with dynamic branching (no SAT). Size bound: for each of the eight
   Q4 blocks of a decomposition of Q7 (four free coordinates, three fixed), the largest induced linear forest of Q4
   inside the block's open positions (placed, or undecided, allowed and not dead), from a table built at start by
   brute force; the minimum over NDEC decompositions (environment, default 1).
   The seed A is the half x0 = 0 of a Q8 snakepit F; we search the other half B (a Q7 vertex set) such that
   F = A x {0} u B x {1} is a snakepit with exactly K components and exactly E0 edges, i.e. |B| = T = E0 + K - |A|
   and total deficit sum_u (2 - deg_F u) = 2K, with at most CMAX cross edges (positions in A n B).
   Rules: B avoids interior positions of A; B-degree <= 1 at positions of A; F induced with max degree 2 and acyclic
   (union-find over B positions and A components). A position next to a B vertex of full degree is dead (excluded).
   Bounds: deficit lower bound (decided A ends exactly; undecided A ends that are dead or isolated; placed B vertices
   that cannot reach full degree from live undecided neighbours) <= 2K; size bound by subcube caps
   (Q3 <= 5, Q4 <= 8, Q5 <= 16, Q6 <= 32) over live undecided positions.
   Branching: the live undecided neighbour of the placed B vertex with least slack, else the smallest live position.
   LEAST=1 (environment): also require coordinate 0 of Q8 to be a least-used direction of F.
   ORDER=1 (environment): branch on the undecided end positions of A first.
   QUIET (environment): print only seeds that are SAT or hit the node limit, and the summary.
   NODELIM (environment): give up on a seed after that many nodes and report LIMIT.
   Usage: complete_dfs5 SEEDS K E0 CMAX [MAXSEEDS]   (SEEDS lines: hex128 v e k [hex128 mask of allowed B positions]). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int inA[128], degA[128], compA[128], nA, kA;
static int allowed[128], capB[128];
static int inB[128], degB[128], deadc[128], decided[128];
static int aends[128], naends, plist[128];
static int par[256], rk[256], stk[8192], sp;
static int K, E0, CMAX, T, vB, cross, Dcur;    /* Dcur: deficit of decided A ends */
static int avail3[16], placed3[16];
static unsigned char LF4[65536];               /* LF4[m]: largest induced linear forest of Q4 inside mask m */
static unsigned openm[35][8];                  /* per decomposition and Q4 block: placed or (allowed, undecided, not dead) */
static int NDEC = 1, dblk[35][128], dbit[35][128];
static const int DECS[35][4] = {{0,1,2,3},{3,4,5,6},{0,1,5,6},{1,2,4,5},{0,2,4,6},{0,3,4,5},{1,2,3,6},{0,1,2,4},{2,3,5,6},{0,1,3,6},
  {0,1,2,5},{0,1,2,6},{0,1,3,4},{0,1,3,5},{0,1,4,5},{0,1,4,6},{0,2,3,4},{0,2,3,5},{0,2,3,6},{0,2,4,5},{0,2,5,6},{0,3,4,6},
  {0,3,5,6},{0,4,5,6},{1,2,3,4},{1,2,3,5},{1,2,4,6},{1,2,5,6},{1,3,4,5},{1,3,4,6},{1,3,5,6},{1,4,5,6},{2,3,4,5},{2,3,4,6},{2,4,5,6}};
static void build_decs(void) {
  for (int d = 0; d < 35; d++) { int fr[4], fx[3], nf = 0;
    for (int j = 0; j < 7; j++) { int isf = 0; for (int t = 0; t < 4; t++) if (DECS[d][t] == j) isf = 1; if (!isf) fx[nf++] = j; }
    for (int t = 0; t < 4; t++) fr[t] = DECS[d][t];
    for (int u = 0; u < 128; u++) { int b = 0, i = 0;
      for (int t = 0; t < 3; t++) b |= ((u >> fx[t]) & 1) << t;
      for (int t = 0; t < 4; t++) i |= ((u >> fr[t]) & 1) << t;
      dblk[d][u] = b; dbit[d][u] = i; } }
}

static int ilf4(unsigned m) {
  int par[16]; for (int u = 0; u < 16; u++) par[u] = u;
  for (int u = 0; u < 16; u++) if ((m >> u) & 1) { int d = 0;
    for (int j = 0; j < 4; j++) { int w = u ^ (1 << j); if ((m >> w) & 1) { d++;
      if (u < w) { int a = u, b = w; while (par[a] != a) a = par[a]; while (par[b] != b) b = par[b]; if (a == b) return 0; par[a] = b; } } }
    if (d > 2) return 0; }
  return 1;
}
static void build_lf4(void) {
  for (unsigned m = 0; m < 65536; m++) LF4[m] = ilf4(m) ? (unsigned char)__builtin_popcount(m) : 0;
  for (int b = 0; b < 16; b++) for (unsigned m = 0; m < 65536; m++)
    if (((m >> b) & 1) && LF4[m ^ (1u << b)] > LF4[m]) LF4[m] = LF4[m ^ (1u << b)];
}
static inline void open_clr(int z) { for (int d = 0; d < NDEC; d++) openm[d][dblk[d][z]] &= ~(1u << dbit[d][z]); }
static inline void open_set(int z) { for (int d = 0; d < NDEC; d++) openm[d][dblk[d][z]] |= 1u << dbit[d][z]; }
static long long nodes, nodelim = -1; static int found, aborted; static int witness[128];

static int uf_find(int x) { while (par[x] != x) x = par[x]; return x; }
static int uf_union(int a, int b) { a = uf_find(a); b = uf_find(b); if (a == b) return 0;
  if (rk[a] < rk[b]) { int t = a; a = b; b = t; } par[b] = a; stk[sp++] = b;
  if (rk[a] == rk[b]) { rk[a]++; stk[sp++] = -1 - a; } else stk[sp++] = 1000000; return 1; }
static void uf_rollback(int to) { while (sp > to) { int x = stk[--sp]; if (x == 1000000) { int b = stk[--sp]; par[b] = b; }
  else { int a = -1 - x; rk[a]--; int b = stk[--sp]; par[b] = b; } } }

static inline int live(int z) { return allowed[z] && !decided[z] && !deadc[z]; }

static int bound_rest(void) {
  int best = 1 << 30;
  for (int d = 0; d < NDEC; d++) { int tot = 0; for (int b = 0; b < 8; b++) tot += LF4[openm[d][b]]; if (tot < best) best = tot; }
  return best - vB;
}

static inline void killz(int z, int d) { if (!allowed[z] || decided[z]) return;
  if (d > 0) { if (deadc[z]++ == 0) { avail3[z >> 3]--; open_clr(z); } } else { if (--deadc[z] == 0) { avail3[z >> 3]++; open_set(z); } } }
static void full_mark(int y, int d) { for (int j = 0; j < 7; j++) killz(y ^ (1 << j), d); }

static int ORDER = 0;   /* 1: decide the end positions of A before growing B */
static int LEAST = 0;   /* 1: coordinate 0 of Q8 is a least-used direction of F */
static int dirA[7], dirB[7];

/* least-used prune: every Q7 direction j of F carries dirA[j] + dirB[j] >= c edges, c >= cmin, and
   e(B) = T - k(B) = T - (c + K - kA) <= T - cmin - K + kA */
static int least_ok(void) {
  int cmin = cross; if (2 * kA - 2 * K > cmin) cmin = 2 * kA - 2 * K;
  if (cmin > CMAX) return 0;
  int need = 0;
  for (int j = 0; j < 7; j++) { int t = cmin - dirA[j]; need += dirB[j] > t ? dirB[j] : t; }
  return need <= T - cmin - K + kA;
}

/* deficit lower bound; also returns the branching choice */
static int deficit_lb(int *choice) {
  int lb = Dcur, best = 1 << 30, bz = -1;
  for (int i = 0; i < naends; i++) { int x = aends[i]; if (decided[x]) continue;
    if (!live(x)) lb += 2 - degA[x]; else if (degA[x] == 0) lb += 1; }
  for (int i = 0; i < vB; i++) { int y = plist[i]; int need = capB[y] - degB[y]; if (need <= 0) continue;
    int pot = 0, z0 = -1; for (int j = 0; j < 7; j++) { int z = y ^ (1 << j); if (live(z)) { pot++; if (z0 < 0) z0 = z; } }
    if (pot < need) lb += need - pot;
    if (pot > 0 && pot - need < best) { best = pot - need; bz = z0; } }
  if (ORDER == 1) { for (int i = 0; i < naends; i++) { int x = aends[i]; if (live(x)) { bz = x; break; } } }
  *choice = bz;
  return lb;
}

static void dfs(void) {
  nodes++;
  if (found || aborted) return;
  if (nodelim > 0 && nodes > nodelim) { aborted = 1; return; }
  int z;
  if (deficit_lb(&z) > 2 * K) return;
  if (vB + bound_rest() < T) return;
  if (LEAST && !least_ok()) return;
  if (z < 0) { for (int u = 0; u < 128; u++) if (live(u)) { z = u; break; } }
  if (z < 0) { if (vB == T) { int d; if (deficit_lb(&d) == 2 * K) { found = 1; memcpy(witness, inB, sizeof inB); } } return; }
  int b3 = z >> 3;
  /* include z */
  if (vB < T && !(inA[z] && cross >= CMAX)) {
    int nb[7], nd[7], nn = 0, ok = 1;
    for (int j = 0; j < 7; j++) { int w = z ^ (1 << j); if (inB[w]) { nd[nn] = j; nb[nn++] = w; } }
    if (nn > capB[z]) ok = 0;
    for (int i = 0; i < nn && ok; i++) if (degB[nb[i]] + 1 > capB[nb[i]]) ok = 0;
    int save = sp;
    for (int i = 0; i < nn && ok; i++) if (!uf_union(z, nb[i])) ok = 0;
    if (ok && inA[z]) if (!uf_union(z, 128 + compA[z])) ok = 0;
    if (ok) {
      decided[z] = 1; avail3[b3]--; placed3[b3]++; inB[z] = 1; degB[z] = nn; plist[vB++] = z; cross += inA[z];
      int dA = inA[z] ? 2 - degA[z] - 1 : 0; Dcur += dA;
      for (int i = 0; i < nn; i++) { dirB[nd[i]]++; degB[nb[i]]++; if (degB[nb[i]] == capB[nb[i]]) full_mark(nb[i], 1); }
      if (degB[z] == capB[z]) full_mark(z, 1);
      dfs();
      if (degB[z] == capB[z]) full_mark(z, -1);
      for (int i = 0; i < nn; i++) { if (degB[nb[i]] == capB[nb[i]]) full_mark(nb[i], -1); degB[nb[i]]--; dirB[nd[i]]--; }
      Dcur -= dA; cross -= inA[z]; vB--; degB[z] = 0; inB[z] = 0; placed3[b3]--; avail3[b3]++; decided[z] = 0;
    }
    uf_rollback(save);
    if (found || aborted) return;
  }
  /* exclude z */
  decided[z] = 1; avail3[b3]--; open_clr(z);
  int dA = inA[z] ? 2 - degA[z] : 0; Dcur += dA;
  dfs();
  Dcur -= dA; avail3[b3]++; decided[z] = 0; open_set(z);
}

static uint64_t mlo = ~0ULL, mhi = ~0ULL;      /* optional restriction of B to a mask (tests only) */
static int solve(uint64_t lo, uint64_t hi) {
  for (int u = 0; u < 128; u++) inA[u] = u < 64 ? (int)((lo >> u) & 1) : (int)((hi >> (u - 64)) & 1);
  nA = 0; for (int u = 0; u < 128; u++) nA += inA[u];
  int pp[128]; for (int u = 0; u < 128; u++) pp[u] = u;
  for (int u = 0; u < 128; u++) { degA[u] = 0; if (!inA[u]) continue;
    for (int j = 0; j < 7; j++) { int w = u ^ (1 << j); if (inA[w]) degA[u]++; } }
  for (int u = 0; u < 128; u++) if (inA[u]) for (int j = 0; j < 7; j++) { int w = u ^ (1 << j);
    if (w > u && inA[w]) { int a = u, b = w; while (pp[a] != a) a = pp[a]; while (pp[b] != b) b = pp[b]; if (a != b) pp[a] = b; } }
  int id[128]; for (int u = 0; u < 128; u++) id[u] = -1; kA = 0;
  for (int u = 0; u < 128; u++) if (inA[u]) { int r = u; while (pp[r] != r) r = pp[r]; if (id[r] < 0) id[r] = kA++; compA[u] = id[r]; }
  T = E0 + K - nA;
  for (int u = 0; u < 128; u++) { allowed[u] = !(inA[u] && degA[u] == 2); capB[u] = inA[u] ? 1 : 2;
    if (!(u < 64 ? (mlo >> u) & 1 : (mhi >> (u - 64)) & 1)) allowed[u] = 0; }
  naends = 0; for (int u = 0; u < 128; u++) if (inA[u] && degA[u] <= 1) aends[naends++] = u;
  for (int i = 0; i < 256; i++) { par[i] = i; rk[i] = 0; } sp = 0;
  memset(inB, 0, sizeof inB); memset(degB, 0, sizeof degB); memset(deadc, 0, sizeof deadc); memset(decided, 0, sizeof decided);
  for (int b = 0; b < 16; b++) { avail3[b] = 0; placed3[b] = 0; for (int u = 8 * b; u < 8 * b + 8; u++) avail3[b] += allowed[u]; }
  memset(openm, 0, sizeof openm);
  for (int u = 0; u < 128; u++) if (allowed[u]) open_set(u);
  vB = 0; cross = 0; Dcur = 0; nodes = 0; found = 0; aborted = 0;
  for (int j = 0; j < 7; j++) { dirA[j] = 0; dirB[j] = 0; }
  for (int u = 0; u < 128; u++) if (inA[u]) for (int j = 0; j < 7; j++) if (!((u >> j) & 1) && inA[u ^ (1 << j)]) dirA[j]++;
  if (T < 0 || T > 64) return 0;
  dfs();
  return found;
}

int main(int argc, char **argv) {
  if (argc < 5) { fprintf(stderr, "usage: complete_dfs5 SEEDS K E0 CMAX [MAXSEEDS]\n"); return 1; }
  FILE *f = fopen(argv[1], "r"); K = atoi(argv[2]); E0 = atoi(argv[3]); CMAX = atoi(argv[4]);
  long long maxs = argc > 5 ? atoll(argv[5]) : -1, ns = 0, nsat = 0, nlim = 0, totnodes = 0;
  int QUIET = getenv("QUIET") != NULL;
  build_lf4(); build_decs();
  if (getenv("NDEC")) NDEC = atoi(getenv("NDEC"));
  if (NDEC < 1 || NDEC > 35) NDEC = 1;
  if (getenv("NODELIM")) nodelim = atoll(getenv("NODELIM"));
  if (getenv("ORDER")) ORDER = atoi(getenv("ORDER"));
  if (getenv("LEAST")) LEAST = atoi(getenv("LEAST"));
  char hex[64], mhex[64], line[512]; int v, e, k; double tall = 0;
  while (fgets(line, sizeof line, f)) {
    int nf = sscanf(line, "%63s %d %d %d %63s", hex, &v, &e, &k, mhex);
    if (nf < 4) continue;
    if (nf == 5) { char a2[17], b2[17]; memcpy(a2, mhex, 16); a2[16] = 0; memcpy(b2, mhex + 16, 16); b2[16] = 0;
      mhi = strtoull(a2, 0, 16); mlo = strtoull(b2, 0, 16); } else { mlo = mhi = ~0ULL; }
    if (maxs >= 0 && ns >= maxs) break;
    char hh[17], ll[17]; memcpy(hh, hex, 16); hh[16] = 0; memcpy(ll, hex + 16, 16); ll[16] = 0;
    uint64_t hi = strtoull(hh, 0, 16), lo = strtoull(ll, 0, 16);
    clock_t t0 = clock(); int r = solve(lo, hi); double dt = (double)(clock() - t0) / CLOCKS_PER_SEC; tall += dt;
    ns++; nsat += r; totnodes += nodes;
    if (!QUIET || r || aborted) printf("%s v=%d k=%d T=%d %s nodes=%lld t=%.3f\n", hex, v, k, T, r ? "SAT" : aborted ? "LIMIT" : "UNSAT", nodes, dt);
    nlim += aborted;
    if (r) { printf("witnessB"); for (int u = 0; u < 128; u++) if (witness[u]) printf(" %d", u); printf("\n"); }
    fflush(stdout);
  }
  fprintf(stderr, "seeds %lld SAT %lld LIMIT %lld total %.2fs mean %.4fs nodes %lld\n", ns, nsat, nlim, tall, ns ? tall / ns : 0, totnodes);
  return 0;
}
