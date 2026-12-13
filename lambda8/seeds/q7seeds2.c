/* Q7 seeds: all Q7 snakepits A with v(A) >= VAMIN and KAMIN <= k(A) <= KAMAX, up to Aut(Q7).
   Each such A, split along a least-used coordinate (moved to coordinate 6) with its heavier half L at coordinate 6 = 0,
   has L a Q6 pit with v(L) >= ceil(VAMIN/2) and k(L) <= KAMAX + floor(c/2), c <= floor(e(A)/7). After an automorphism
   fixing coordinate 6, L is the representative from the Q6 class list. For each representative L we enumerate every
   Q6 pit M (the other half) by depth-first search, keep A = L x {0} u M x {1} when it satisfies the conditions and
   coordinate 6 is least used, and deduplicate by canonical form.
   Prunes: deficit bound 2k(A) = sum (2 - deg) over finalised vertices; cross edges c <= 7.
   Usage: q7seeds2 Q6LIST VAMIN KAMIN KAMAX OUT [START STEP]  (Q6LIST lines: mask_hex v e k) */
#include "pit.h"

static uint64_t Lm, Lint, Lend;          /* layer L: mask, interior (deg 2), ends (deg <= 1) */
static int Ldeg[64], Lcomp[64], Lk, Lv;
static int Mdeg[64], inM[64];
static int par[200], rk[200];            /* union-find with rollback: 0..63 = M positions, 64 + c = component c of L */
static int stk[4000], sp;
static int TM, TMAX;
static int VAMIN, KAMIN, KAMAX;
static hset H; static long long leaves, nodes, kept;
static int availQ3[8];                   /* positions still undecided and allowed, per Q3 block (bits 3..5) */
static int placedQ3[8];
static int Dfix;                         /* sum of (2 - final degree) over vertices whose degree is final */
static int isoSuf[65];                   /* isolated vertices of L at positions >= p (each keeps deficit >= 1) */
static int cnt, CMAX = 7;                /* cross edges so far (M vertices at L-end positions) */
static long long NLMAX = -1;
static int COUNTONLY = 0;   /* environment COUNTONLY: count kept seeds per layer, store nothing */

static int uf_find(int x) { while (par[x] != x) x = par[x]; return x; }
static int uf_union(int a, int b) { a = uf_find(a); b = uf_find(b); if (a == b) return 0;
  if (rk[a] < rk[b]) { int t = a; a = b; b = t; } par[b] = a; stk[sp++] = b; if (rk[a] == rk[b]) { rk[a]++; stk[sp++] = -1 - a; } else stk[sp++] = 1000000; return 1; }
static void uf_rollback(int to) { while (sp > to) { int x = stk[--sp]; if (x == 1000000) { int b = stk[--sp]; par[b] = b; }
  else { int a = -1 - x; rk[a]--; int b = stk[--sp]; par[b] = b; } } }

static int bound_rest(int p) {
  /* max number of further M vertices from positions >= p: Q3 blocks hold <= 5, Q4 <= 8, Q5 <= 16 pit vertices */
  int tot = 0;
  for (int h = 0; h < 2; h++) { int s5 = 0, pl5 = 0;
    for (int q = 0; q < 2; q++) { int s4 = 0, pl4 = 0;
      for (int b = 0; b < 2; b++) { int blk = h * 4 + q * 2 + b; int a = availQ3[blk], pl = placedQ3[blk];
        int c = 5 - pl; if (a < c) c = a; s4 += c; pl4 += pl; }
      if (s4 > 8 - pl4) s4 = 8 - pl4; s5 += s4; pl5 += pl4; }
    if (s5 > 16 - pl5) s5 = 16 - pl5; tot += s5; }
  return tot;
}

static void leaf(int vM) {
  leaves++;
  m128 A = {Lm, 0};
  for (int u = 0; u < 64; u++) if (inM[u]) A.hi |= 1ULL << u;
  pitinfo P; pit_analyse(7, A, &P);
  if (!P.ok) { fprintf(stderr, "BUG: not a pit\n"); exit(1); }
  if (P.v < VAMIN || P.k < KAMIN || P.k > KAMAX) return;
  for (int j = 0; j < 6; j++) if (P.dc[j] < P.dc[6]) return;      /* coordinate 6 least used */
  kept++;
  if (!COUNTONLY) hs_add(&H, canon(7, A, &P));
}

/* deficit of vertex w (position in M) once all its M-neighbours are decided */
static inline int mdef(int w) { return 2 - Mdeg[w] - (int)((Lend >> w) & 1); }

/* finalise after position p is decided: L vertex at p, and M vertices whose last neighbour is p */
static int fin_at(int p) {
  int d = 0;
  if ((Lend >> p) & 1) d += 2 - Ldeg[p] - inM[p];
  if (p == 63 && inM[p]) d += mdef(p);
  for (int j = 5; j >= 0; j--) { if (!((p >> j) & 1)) break; int w = p ^ (1 << j); if (inM[w]) d += mdef(w); }
  return d;
}

static void dfs(int p, int vM) {
  nodes++;
  if (vM + bound_rest(p) < TM) return;
  if (Dfix + isoSuf[p] > 2 * KAMAX) return;
  if (p == 64) { if (vM >= TM && vM <= TMAX && Dfix >= 2 * KAMIN) leaf(vM); return; }
  int blk = p >> 3;
  /* option: exclude p */
  int allowed = !((Lint >> p) & 1);
  if (allowed) availQ3[blk]--;
  { int d = fin_at(p); Dfix += d; dfs(p + 1, vM); Dfix -= d; }
  if (!allowed || vM >= TMAX || (((Lend >> p) & 1) && cnt >= CMAX)) { if (allowed) availQ3[blk]++; return; }
  /* option: include p */
  int cap = ((Lend >> p) & 1) ? 1 : 2;                     /* M-degree allowed for p (one slot goes to the cross edge) */
  int nb[6], nn = 0, ok = 1;
  for (int j = 0; j < 6; j++) { int w = p ^ (1 << j); if (w < p && inM[w]) nb[nn++] = w; }
  if (nn > cap) ok = 0;
  for (int i = 0; i < nn && ok; i++) { int w = nb[i]; int capw = ((Lend >> w) & 1) ? 1 : 2; if (Mdeg[w] + 1 > capw) ok = 0; }
  if (ok) {
    int save = sp;
    for (int i = 0; i < nn && ok; i++) if (!uf_union(p, nb[i])) ok = 0;
    if (ok && ((Lend >> p) & 1)) if (!uf_union(p, 64 + Lcomp[p])) ok = 0;
    if (ok) {
      int isL = (int)((Lend >> p) & 1);
      inM[p] = 1; Mdeg[p] = nn; for (int i = 0; i < nn; i++) Mdeg[nb[i]]++; placedQ3[blk]++; cnt += isL;
      int d = fin_at(p); Dfix += d;
      dfs(p + 1, vM + 1);
      Dfix -= d;
      cnt -= isL; placedQ3[blk]--; for (int i = 0; i < nn; i++) Mdeg[nb[i]]--; Mdeg[p] = 0; inM[p] = 0;
    }
    uf_rollback(save);
  }
  availQ3[blk]++;
}

int main(int argc, char **argv) {
  const char *list = argv[1]; VAMIN = atoi(argv[2]); KAMIN = atoi(argv[3]); KAMAX = atoi(argv[4]); const char *out = argv[5];
  int RS = argc > 6 ? atoi(argv[6]) : 0, RT = argc > 7 ? atoi(argv[7]) : 1;
  int LKMAX = KAMAX + 3;
  if (getenv("NLMAX")) NLMAX = atoll(getenv("NLMAX"));
  if (getenv("COUNTONLY")) COUNTONLY = 1;   /* c <= 7 for e(A) <= 52 */
  FILE *f = fopen(list, "r"); if (!f) { perror(list); return 1; }
  hs_init(&H, 1 << 16);
  char hex[64]; int v, e, k, idx = -1; long long nl = 0;
  pitinfo P;
  while (fscanf(f, "%s %d %d %d", hex, &v, &e, &k) == 4) {
    idx++;
    if (idx % RT != RS) continue;
    if (2 * v < VAMIN || k > LKMAX) continue;
    nl++;
    Lm = strtoull(hex, 0, 16);
    m128 S = {Lm, 0}; pit_analyse(6, S, &P);
    Lint = 0; Lend = 0; Lk = P.k; Lv = P.v;
    for (int u = 0; u < 64; u++) { Ldeg[u] = P.deg[u]; Lcomp[u] = P.comp[u]; if (P.comp[u] >= 0) { if (P.deg[u] == 2) Lint |= 1ULL << u; else Lend |= 1ULL << u; } }
    TM = VAMIN - Lv; if (TM < 0) TM = 0; TMAX = Lv;
    for (int b = 0; b < 8; b++) { availQ3[b] = 0; placedQ3[b] = 0; for (int u = 8 * b; u < 8 * b + 8; u++) if (!((Lint >> u) & 1)) availQ3[b]++; }
    for (int i = 0; i < 200; i++) { par[i] = i; rk[i] = 0; } sp = 0;
    memset(inM, 0, sizeof inM); memset(Mdeg, 0, sizeof Mdeg);
    isoSuf[64] = 0; for (int u = 63; u >= 0; u--) isoSuf[u] = isoSuf[u + 1] + (P.comp[u] >= 0 && P.deg[u] == 0);
    Dfix = 0; cnt = 0;
    long long kept0 = kept, nodes0 = nodes;
    dfs(0, 0);
    if (getenv("PERL")) fprintf(stderr, "perL %d v %d k %d kept %lld nodes %lld\n", idx, Lv, Lk, kept - kept0, nodes - nodes0);
    if (NLMAX >= 0 && nl >= NLMAX) break;
    if (nl % 200 == 0) fprintf(stderr, "L %d (used %lld): nodes %lld leaves %lld kept %lld seeds %zu\n", idx, nl, nodes, leaves, kept, H.n);
  }
  FILE *g = fopen(out, "w");
  for (size_t i = 0; i < H.cap; i++) if (H.used[i]) { m128 A = H.key[i]; pit_analyse(7, A, &P);
    fprintf(g, "%016llx%016llx %d %d %d\n", (unsigned long long)A.hi, (unsigned long long)A.lo, P.v, P.e, P.k); }
  fclose(g);
  fprintf(stderr, "done: L used %lld nodes %lld leaves %lld kept %lld seeds %zu\n", nl, nodes, leaves, kept, H.n);
  return 0;
}
