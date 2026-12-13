/*
 * gen.c -- Aut(Q_n)-classes of snakepits (induced linear forests) in Q_n, n <= 7.
 *
 *   gen canon                      < lines "hex ..."   -> "canonhex v k"
 *   gen enum6 VMIN KMAX            [options]
 *   gen enum7 VMIN KMIN KMAX       [options]
 *   gen enum N VMIN KMIN KMAX      [options]   (any 1 <= N <= 7)
 *
 * Options for the enum commands:
 *   -p I -q M     piece I of M: only the parent classes A with index % M == I
 *   -L FILE       read the parent list (canonical sets of Q_{N-1}, one hex per line)
 *   -W FILE       write the parent list and stop
 *   -b B          base dimension for exhaustive enumeration (1..4, default 4)
 *   -a            print |Aut(S)| as a 4th column
 *   -s FILE       per-parent statistics (index, parent, nodes, outputs, seconds)
 *
 * Method: see METHOD.md.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;

#define MAXN 7
#define MAXAUT 645120

static const u128 ONE = 1;
static inline int pc64(u64 x) { return __builtin_popcountll(x); }
static inline int pc128(u128 x) { return pc64((u64)x) + pc64((u64)(x >> 64)); }

/* HMASK[n][d][s] = { x in Q_n : bit d of x equals s } */
static u128 HMASK[MAXN + 1][MAXN][2];
static void init_masks(void) {
    for (int n = 0; n <= MAXN; n++) {
        int N = 1 << n;
        for (int d = 0; d < n; d++) {
            u128 a = 0, b = 0;
            for (int x = 0; x < N; x++) {
                if ((x >> d) & 1) b |= ONE << x; else a |= ONE << x;
            }
            HMASK[n][d][0] = a; HMASK[n][d][1] = b;
        }
    }
}
/* { x ^ 2^d : x in S } */
static inline u128 flip(int n, u128 S, int d) {
    u128 lo = HMASK[n][d][0];
    int sh = 1 << d;
    return ((S & lo) << sh) | ((S >> sh) & lo);
}

/* 1 if S induces a linear forest in Q_n; *v = |S|, *k = number of components */
static int lf_check(int n, u128 S, int *v, int *k) {
    int vv = pc128(S), e2 = 0;
    u128 c1 = 0, c2 = 0, c3 = 0;
    for (int d = 0; d < n; d++) {
        u128 nb = S & flip(n, S, d);
        e2 += pc128(nb);
        c3 |= c2 & nb; c2 |= c1 & nb; c1 |= nb;
    }
    int comps = 0;
    u128 rest = S;
    while (rest) {
        u128 comp = rest & (~rest + 1);
        for (;;) {
            u128 g = comp;
            for (int d = 0; d < n; d++) g |= flip(n, comp, d);
            g &= S;
            if (g == comp) break;
            comp = g;
        }
        rest &= ~comp; comps++;
    }
    *v = vv; *k = comps;
    if (c3) return 0;
    if (e2 / 2 != vv - comps) return 0;
    return 1;
}

/* ------------------------------------------------------------------ */
/* Canonical form                                                      */
/* ------------------------------------------------------------------ */
/* A candidate f is (u, d[0..n-1]) with f^{-1}(z) = u ^ sum_{i: z_i=1} 2^{d[i]}.
 * The canonical form is g(S) with g(x) = (2^n-1) ^ f(x), where f minimises the
 * sequence ([f^{-1}(z) in S])_{z=0,1,...} lexicographically. */
typedef struct { uint8_t u, used; uint8_t d[MAXN]; } Cand;
static Cand *cbufA, *cbufB;
static Cand *F;   /* survivors of the last canon call: all g with g(S) = canon(S) */
static int nF;

static u128 canon(int n, u128 S) {
    int N = 1 << n;
    uint8_t memb[128];
    for (int x = 0; x < N; x++) memb[x] = (uint8_t)((S >> x) & 1);
    Cand *cur = cbufA, *nxt = cbufB;
    int ncur = 0;
    int mn = 1;
    for (int x = 0; x < N; x++) if (!memb[x]) { mn = 0; break; }
    for (int x = 0; x < N; x++)
        if (memb[x] == mn) { cur[ncur].u = (uint8_t)x; cur[ncur].used = 0; ncur++; }
    uint8_t best[64], bits[64];
    int off[64];
    for (int j = 0; j < n; j++) {
        int L = 1 << j, nn = 0, have = 0;
        for (int c = 0; c < ncur; c++) {
            Cand *cc = &cur[c];
            off[0] = 0;
            for (int w = 1; w < L; w++) off[w] = off[w & (w - 1)] ^ (1 << cc->d[__builtin_ctz(w)]);
            for (int dd = 0; dd < n; dd++) {
                if ((cc->used >> dd) & 1) continue;
                int base = cc->u ^ (1 << dd);
                int state = have ? 0 : 1, w;
                for (w = 0; w < L; w++) {
                    int b = memb[base ^ off[w]];
                    if (state == 0) {
                        if (b > best[w]) break;
                        if (b < best[w]) state = 1;
                    }
                    bits[w] = (uint8_t)b;
                }
                if (w < L) continue;
                if (state == 1) { memcpy(best, bits, (size_t)L); have = 1; nn = 0; }
                Cand *t = &nxt[nn++];
                *t = *cc; t->d[j] = (uint8_t)dd; t->used |= (uint8_t)(1 << dd);
            }
        }
        Cand *tmp = cur; cur = nxt; nxt = tmp; ncur = nn;
    }
    F = cur; nF = ncur;
    u128 C = 0;
    Cand *g = &cur[0];
    for (int z = 0; z < N; z++) {
        int x = g->u;
        for (int i = 0; i < n; i++) if ((z >> i) & 1) x ^= 1 << g->d[i];
        if (memb[x]) C |= ONE << ((N - 1) ^ z);
    }
    return C;
}

/* g(x) for g = (N-1) ^ f */
static inline int gapply(int n, const Cand *g, int x) {
    int t = x ^ g->u, y = 0;
    for (int i = 0; i < n; i++) y |= (((t >> g->d[i]) & 1) ^ 1) << i;
    return y;
}
/* index 2*i+s of g(H(d,s)) */
static inline int ghalf(int n, const Cand *g, int d, int s) {
    int i = 0;
    while (g->d[i] != d) i++;
    (void)n;
    return 2 * i + (1 ^ s ^ ((g->u >> d) & 1));
}

/* key of each half H(d,s) (index 2d+s): 256*|S cap H| + #edges inside S cap H */
static void halfkeys(int n, u128 S, int *key) {
    u128 E[MAXN];
    for (int d = 0; d < n; d++) E[d] = S & flip(n, S, d) & HMASK[n][d][0];
    for (int d = 0; d < n; d++)
        for (int s = 0; s < 2; s++) {
            u128 H = HMASK[n][d][s];
            int ed = 0;
            for (int d2 = 0; d2 < n; d2++) if (d2 != d) ed += pc128(E[d2] & H);
            key[2 * d + s] = 256 * pc128(S & H) + ed;
        }
}

/* ------------------------------------------------------------------ */
/* hex I/O                                                             */
/* ------------------------------------------------------------------ */
static void sethex(char *buf, int n, u128 S) {
    int nd = (1 << n) / 4; if (nd < 1) nd = 1;
    for (int i = 0; i < nd; i++) {
        int sh = 4 * (nd - 1 - i);
        int h = (int)((S >> sh) & 15);
        buf[i] = "0123456789abcdef"[h];
    }
    buf[nd] = 0;
}
static int parsehex(const char *s, int len, u128 *out) {
    u128 v = 0;
    for (int i = 0; i < len; i++) {
        int c = s[i], h;
        if (c >= '0' && c <= '9') h = c - '0';
        else if (c >= 'a' && c <= 'f') h = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') h = c - 'A' + 10;
        else return 0;
        v = (v << 4) | (u128)h;
    }
    *out = v; return 1;
}

/* ------------------------------------------------------------------ */
/* Enumeration                                                         */
/* ------------------------------------------------------------------ */
typedef struct { u128 *a; long n, cap; } Vec;
static void vpush(Vec *v, u128 x) {
    if (v->n == v->cap) { v->cap = v->cap ? 2 * v->cap : 1024; v->a = realloc(v->a, (size_t)v->cap * sizeof(u128)); }
    v->a[v->n++] = x;
}
static int cmp128(const void *p, const void *q) {
    u128 a = *(const u128 *)p, b = *(const u128 *)q;
    return a < b ? -1 : a > b;
}

/* block table for the bound: T[U] = max |L|, L subset of U, L a linear forest of Q_b */
static int Tb[65536];
static int tb_b = -1;
static void build_T(int b) {
    if (tb_b == b) return;
    int P = 1 << b, NS = 1 << P;
    for (int U = 0; U < NS; U++) { int v, k; Tb[U] = lf_check(b, (u128)U, &v, &k) ? v : 0; }
    for (int i = 0; i < P; i++)
        for (int U = 0; U < NS; U++) if ((U >> i) & 1) { int w = Tb[U ^ (1 << i)]; if (w > Tb[U]) Tb[U] = w; }
    tb_b = b;
}

/* search context */
static int gn, gm, gM;
static u64 gA; static int gAsz;
static int capv[MAXN][2], bcnt[MAXN][2];
static int need, gkmin, gkmax, gvmin;
static int degv[128];
static uint8_t oth[128];
static int nbc[64];
static u64 nbrm[64];
static u64 HM[MAXN][2];
static u64 finmask[64];
static int blkb, nblk, blkP;
static u64 blkmask;
static int nautA; static uint8_t autperm[46080 + 8][64], autinv[46080 + 8][64];
static u64 gA0, gA1;   /* vertices of A of A-degree 0, 1 */
static int lbA;        /* 2|A0| + |A1| */
static int printaut;
static long long nodes, outs;
static FILE *outfp;
static Vec *collect;   /* if non-NULL, store outputs instead of printing */
static long long cnt_vk[129][129];
static u128 orb_vk[129][129];   /* sum of |Aut(Q_n)|/|Aut(S)| */
static long long autorder[MAXN + 1];

static void emit(u128 C, int v, int k, int aut) {
    outs++;
    if (collect) { vpush(collect, C); return; }
    cnt_vk[v][k]++;
    orb_vk[v][k] += (u128)(autorder[gn] / aut);
    char buf[40]; sethex(buf, gn, C);
    if (printaut) fprintf(outfp, "%s %d %d %d\n", buf, v, k, aut);
    else fprintf(outfp, "%s %d %d\n", buf, v, k);
}

static void leaf(u64 B, int nB, int edges) {
    if (nB < need) return;
    int v = gAsz + nB, k = v - edges;
    if (k < gkmin || k > gkmax) return;
    /* B must be the first set of its Aut(A)-orbit in the order <* (X <* Y iff the
       smallest position where X and Y differ lies in X) */
    for (int a = 1; a < nautA; a++) {
        u64 gb = 0, t = B;
        const uint8_t *pm = autperm[a];
        while (t) { int y = __builtin_ctzll(t); t &= t - 1; gb |= 1ULL << pm[y]; }
        u64 d = gb ^ B;
        if (d && ((gb >> __builtin_ctzll(d)) & 1)) return;
    }
    u128 S = (u128)gA | ((u128)B << gM);
    int key[2 * MAXN];
    halfkeys(gn, S, key);
    int hstar = 2 * (gn - 1), mx = key[hstar], ties = 0;
    for (int h = 0; h < 2 * gn; h++) {
        if (key[h] > mx) return;      /* equal count (caps) but more edges */
        if (key[h] == mx) ties++;
    }
    u128 C = canon(gn, S);
    if (ties > 1) {
        int kc[2 * MAXN];
        halfkeys(gn, C, kc);
        int bi = 0;
        for (int h = 1; h < 2 * gn; h++) if (kc[h] > kc[bi]) bi = h;
        int ok = 0;
        for (int f = 0; f < nF && !ok; f++) if (ghalf(gn, &F[f], gn - 1, 0) == bi) ok = 1;
        if (!ok) return;
    }
    emit(C, v, k, nF);
}

static inline u64 flipm(u64 X, int i) { int sh = 1 << i; return ((X & HM[i][0]) << sh) | ((X >> sh) & HM[i][0]); }

static void dfs(int x, u64 B, int nB, u64 allowed, int edges) {
    nodes++;
    if (x == gM) { leaf(B, nB, edges); return; }
    /* orbit test on the decided positions 0..x-1 */
    for (int a = 1; a < nautA; a++) {
        const uint8_t *iv = autinv[a];
        for (int p = 0; p < x; p++) {
            int q = iv[p];
            if (q >= x) break;
            int b1 = (int)((B >> p) & 1), b2 = (int)((B >> q) & 1);
            if (b1 != b2) { if (b2) return; break; }
        }
    }
    /* lower bound on 2k: every vertex w of S ends with degree <= deg(w) + (number of its
       neighbours that may still join) */
    if (gkmax < (1 << 19)) {
        u64 c1 = gA, c2 = 0, n1 = 0, n2 = 0;
        for (int i = 0; i < gm; i++) {
            u64 sb = flipm(B, i), sa = flipm(allowed, i);
            c2 |= c1 & sb; c1 |= sb;
            n2 |= n1 & sa; n1 |= sa;
        }
        u64 g1 = c1 | n1, g2 = c2 | n2 | (c1 & n1);
        int lb = lbA - pc64((gA0 | gA1) & (B | allowed)) + 2 * nB - pc64(B & g1) - pc64(B & g2);
        if (lb > 2 * gkmax) return;
    }
    /* upper bound on the final |B| */
    {
        u64 av = B | allowed;
        int ub = 0, tb[4];
        for (int b = 0; b < nblk; b++) { tb[b] = Tb[(av >> (b * blkP)) & blkmask]; ub += tb[b]; }
        for (int i = 0; i < gm; i++) {
            int s0, s1;
            if (i >= blkb) {
                int bit = i - blkb; s0 = s1 = 0;
                for (int b = 0; b < nblk; b++) { if ((b >> bit) & 1) s1 += tb[b]; else s0 += tb[b]; }
            } else {
#ifndef NO_HALFT
                s0 = s1 = 0;
                for (int b = 0; b < nblk; b++) {
                    u64 w = (av >> (b * blkP)) & blkmask;
                    s0 += Tb[w & HM[i][0] & blkmask]; s1 += Tb[w & HM[i][1] & blkmask];
                }
#else
                s0 = pc64(av & HM[i][0]); s1 = pc64(av & HM[i][1]);
#endif
            }
            if (s0 > capv[i][0]) s0 = capv[i][0];
            if (s1 > capv[i][1]) s1 = capv[i][1];
            if (s0 + s1 < ub) ub = s0 + s1;
        }
        if (ub < need) return;
    }
    u64 xb = 1ULL << x;
    int X = gM + x;
    /* include x */
    if (allowed & xb) {
        int nbv[3], cnt = 0, ok = 1;
        if ((gA >> x) & 1) nbv[cnt++] = x;
        u64 nbB = nbrm[x] & B;
        if (pc64(nbB) + cnt > 2) ok = 0;
        if (ok) {
            while (nbB) { nbv[cnt++] = gM + __builtin_ctzll(nbB); nbB &= nbB - 1; }
            for (int t = 0; t < cnt; t++) if (degv[nbv[t]] >= 2) ok = 0;
            if (ok && cnt == 2 && oth[nbv[0]] == nbv[1]) ok = 0;
            if (nB + 1 > gAsz) ok = 0;
            for (int i = 0; i < gm && ok; i++) { int s = (x >> i) & 1; if (bcnt[i][s] >= capv[i][s]) ok = 0; }
        }
        if (ok) {
            int sidx[2], sval[2], ns = 0;
            if (cnt == 0) { sidx[ns] = X; sval[ns++] = oth[X]; oth[X] = (uint8_t)X; }
            else if (cnt == 1) {
                int y = nbv[0], o = oth[y];
                sidx[ns] = X; sval[ns++] = oth[X];
                sidx[ns] = o; sval[ns++] = oth[o];
                oth[X] = (uint8_t)o; oth[o] = (uint8_t)X;
            } else {
                int o1 = oth[nbv[0]], o2 = oth[nbv[1]];
                sidx[ns] = o1; sval[ns++] = oth[o1];
                sidx[ns] = o2; sval[ns++] = oth[o2];
                oth[o1] = (uint8_t)o2; oth[o2] = (uint8_t)o1;
            }
            degv[X] = cnt;
            for (int t = 0; t < cnt; t++) degv[nbv[t]]++;
            for (int i = 0; i < gm; i++) bcnt[i][(x >> i) & 1]++;
            u64 up = nbrm[x] & ~(xb - 1) & ~xb;     /* undecided upper neighbours */
            for (u64 t = up; t; t &= t - 1) nbc[__builtin_ctzll(t)]++;
            u64 na = allowed & ~xb;
            for (int t = 0; t < cnt; t++) if (nbv[t] >= gM && degv[nbv[t]] == 2) na &= ~nbrm[nbv[t] - gM];
            if (cnt == 2) na &= ~nbrm[x];
            for (u64 t = up & na; t; t &= t - 1) { int z = __builtin_ctzll(t); if (nbc[z] >= 3) na &= ~(1ULL << z); }
            for (int i = 0; i < gm; i++) { int s = (x >> i) & 1; if (bcnt[i][s] >= capv[i][s]) na &= ~HM[i][s]; }
            if (nB + 1 >= gAsz) na = 0;
            dfs(x + 1, B | xb, nB + 1, na, edges + cnt);
            for (u64 t = up; t; t &= t - 1) nbc[__builtin_ctzll(t)]--;
            for (int i = 0; i < gm; i++) bcnt[i][(x >> i) & 1]--;
            for (int t = 0; t < cnt; t++) degv[nbv[t]]--;
            degv[X] = 0;
            while (ns > 0) { ns--; oth[sidx[ns]] = (uint8_t)sval[ns]; }
        }
    }
    /* exclude x */
    dfs(x + 1, B, nB, allowed & ~xb, edges);
}

/* set up the per-level tables for Q_n built from halves Q_m, m = n-1 */
static void setup_level(int n) {
    gn = n; gm = n - 1; gM = 1 << gm;
    for (int x = 0; x < gM; x++) {
        u64 nb = 0;
        for (int i = 0; i < gm; i++) nb |= 1ULL << (x ^ (1 << i));
        nbrm[x] = nb;
    }
    for (int i = 0; i < gm; i++) { HM[i][0] = (u64)HMASK[gm][i][0]; HM[i][1] = (u64)HMASK[gm][i][1]; }
    for (int p = 0; p < gM; p++) finmask[p] = 0;
    for (int y = 0; y < gM; y++) {
        int last = y;
        for (int i = 0; i < gm; i++) { int z = y ^ (1 << i); if (z > last) last = z; }
        finmask[last] |= 1ULL << y;
    }
    blkb = gm < 4 ? gm : 4;
    blkP = 1 << blkb; nblk = gM / blkP;
    blkmask = (blkP == 64) ? ~0ULL : ((1ULL << blkP) - 1);
    build_T(blkb);
}

static void search_parent(u64 A) {
    gA = A; gAsz = pc64(A);
    need = gvmin - gAsz; if (need < 0) need = 0;
    if (need > gAsz) return;                 /* |B| <= |A| */
    for (int v = 0; v < 2 * gM; v++) { degv[v] = 0; oth[v] = (uint8_t)v; }
    int edges = 0;
    for (int x = 0; x < gM; x++) if ((A >> x) & 1) { degv[x] = pc64(nbrm[x] & A); edges += degv[x]; }
    edges /= 2;
    /* path ends of A */
    u64 seen = 0;
    for (int x = 0; x < gM; x++) {
        if (!((A >> x) & 1) || ((seen >> x) & 1)) continue;
        if (degv[x] == 2) continue;
        /* walk from end x */
        int prev = -1, cur = x;
        seen |= 1ULL << x;
        for (;;) {
            u64 nb = nbrm[cur] & A;
            int nxt = -1;
            while (nb) { int y = __builtin_ctzll(nb); nb &= nb - 1; if (y != prev) { nxt = y; break; } }
            if (nxt < 0) break;
            prev = cur; cur = nxt; seen |= 1ULL << cur;
        }
        oth[x] = (uint8_t)cur; oth[cur] = (uint8_t)x;
    }
    for (int i = 0; i < gm; i++) {
        int a0 = pc64(A & HM[i][0]), a1 = pc64(A & HM[i][1]);
        capv[i][0] = a1; capv[i][1] = a0; bcnt[i][0] = bcnt[i][1] = 0;
    }
    u64 allowed = (gM == 64) ? ~0ULL : ((1ULL << gM) - 1);
    for (int x = 0; x < gM; x++) {
        nbc[x] = (int)((A >> x) & 1);
        if (((A >> x) & 1) && degv[x] >= 2) allowed &= ~(1ULL << x);
    }
    /* Aut(A) in Q_m; A is canonical, so the survivors are exactly Aut(A) */
    u128 CA = canon(gm, (u128)A);
    if (CA != (u128)A) { fprintf(stderr, "parent not canonical\n"); exit(1); }
    nautA = nF;
    int idpos = -1;
    for (int a = 0; a < nF; a++) {
        int isid = 1;
        for (int x = 0; x < gM; x++) { int y = gapply(gm, &F[a], x); autperm[a][x] = (uint8_t)y; if (y != x) isid = 0; }
        if (isid) idpos = a;
    }
    if (idpos < 0) { fprintf(stderr, "identity missing\n"); exit(1); }
    if (idpos != 0) { memcpy(autperm[idpos], autperm[0], 64); for (int x = 0; x < gM; x++) autperm[0][x] = (uint8_t)x; }
    /* slot 0 = identity, skipped by the orbit tests */
    for (int a = 0; a < nautA; a++) for (int x = 0; x < gM; x++) autinv[a][autperm[a][x]] = (uint8_t)x;
    gA0 = gA1 = 0;
    for (int x = 0; x < gM; x++) if ((A >> x) & 1) { if (degv[x] == 0) gA0 |= 1ULL << x; else if (degv[x] == 1) gA1 |= 1ULL << x; }
    lbA = 2 * pc64(gA0) + pc64(gA1);
    dfs(0, 0, 0, allowed, edges);
}

static int base_dim = 4;

/* all classes of Q_n with v >= vmin, kmin <= k <= kmax; collected (sorted) if out != NULL */
static void enumerate(int n, int vmin, int kmin, int kmax, Vec *out, long piece, long npieces,
                      const char *alist_in, const char *alist_out, FILE *statfp);

static void enum_base(int n, int vmin, int kmin, int kmax, Vec *out) {
    int N = 1 << n;
    Vec all = {0};
    u64 lim = 1ULL << N;
    for (u64 U = 0; U < lim; U++) {
        int v, k;
        if (pc64(U) < vmin) continue;
        if (!lf_check(n, (u128)U, &v, &k)) continue;
        if (k < kmin || k > kmax) continue;
        u128 C = canon(n, (u128)U);
        if (C == (u128)U) vpush(&all, C);
    }
    qsort(all.a, (size_t)all.n, sizeof(u128), cmp128);
    gn = n;
    for (long i = 0; i < all.n; i++) {
        int v, k;
        lf_check(n, all.a[i], &v, &k);
        canon(n, all.a[i]);
        if (out) vpush(out, all.a[i]);
        else { Vec *sv = collect; collect = NULL; emit(all.a[i], v, k, nF); collect = sv; }
    }
    free(all.a);
}

static void enumerate(int n, int vmin, int kmin, int kmax, Vec *out, long piece, long npieces,
                      const char *alist_in, const char *alist_out, FILE *statfp) {
    if (vmin < 0) vmin = 0;
    if (n <= base_dim) { enum_base(n, vmin, kmin, kmax, out); return; }
    int m = n - 1;
    Vec par = {0};
    if (alist_in) {
        FILE *fp = fopen(alist_in, "r");
        if (!fp) { perror(alist_in); exit(1); }
        char line[256];
        while (fgets(line, sizeof line, fp)) {
            int len = 0; while (line[len] && line[len] != ' ' && line[len] != '\n') len++;
            if (len == 0) continue;
            u128 x; if (!parsehex(line, len, &x)) { fprintf(stderr, "bad parent line\n"); exit(1); }
            vpush(&par, x);
        }
        fclose(fp);
    } else {
        enumerate(m, (vmin + 1) / 2, 0, 1 << 20, &par, 0, 1, NULL, NULL, NULL);
    }
    if (alist_out) {
        FILE *fp = fopen(alist_out, "w");
        char buf[40];
        for (long i = 0; i < par.n; i++) { sethex(buf, m, par.a[i]); fprintf(fp, "%s\n", buf); }
        fclose(fp);
        fprintf(stderr, "# parents written: %ld\n", par.n);
        exit(0);
    }
    setup_level(n);
    gvmin = vmin; gkmin = kmin; gkmax = kmax;
    Vec *savecollect = collect;
    collect = out;
    for (long i = 0; i < par.n; i++) {
        if (i % npieces != piece) continue;
        long long n0 = nodes, o0 = outs;
        clock_t t0 = clock();
        search_parent((u64)par.a[i]);
        if (statfp) {
            char buf[40]; sethex(buf, m, par.a[i]);
            fprintf(statfp, "%ld %s %d %lld %lld %.4f\n", i, buf, pc64((u64)par.a[i]), nodes - n0, outs - o0,
                    (double)(clock() - t0) / CLOCKS_PER_SEC);
            fflush(statfp);
        }
    }
    collect = savecollect;
    free(par.a);
    if (out) qsort(out->a, (size_t)out->n, sizeof(u128), cmp128);
}

static void print_u128(FILE *fp, u128 x) {
    char s[50]; int i = 49; s[i] = 0;
    if (x == 0) s[--i] = '0';
    while (x) { s[--i] = (char)('0' + (int)(x % 10)); x /= 10; }
    fputs(s + i, fp);
}

static void do_canon(void) {
    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        char *p = line; while (*p == ' ' || *p == '\t') p++;
        int len = 0; while (p[len] && p[len] != ' ' && p[len] != '\n' && p[len] != '\r' && p[len] != '\t') len++;
        if (len == 0) continue;
        int n;
        if (len == 32) n = 7; else if (len == 16) n = 6; else if (len == 8) n = 5;
        else if (len == 4) n = 4; else { fprintf(stderr, "bad length %d\n", len); exit(1); }
        u128 S;
        if (!parsehex(p, len, &S)) { fprintf(stderr, "bad hex\n"); exit(1); }
        int v, k, lf = lf_check(n, S, &v, &k);
        u128 C = canon(n, S);
        char buf[40]; sethex(buf, n, C);
        printf("%s %d %d%s\n", buf, v, k, lf ? "" : " notsnakepit");
    }
}

int main(int argc, char **argv) {
    init_masks();
    autorder[0] = 1;
    for (int n = 1; n <= MAXN; n++) autorder[n] = autorder[n - 1] * 2 * n;
    cbufA = malloc(sizeof(Cand) * MAXAUT);
    cbufB = malloc(sizeof(Cand) * MAXAUT);
    outfp = stdout;
    if (argc < 2) { fprintf(stderr, "usage: see header of gen.c\n"); return 1; }
    if (!strcmp(argv[1], "canon")) { do_canon(); return 0; }
    int n, vmin, kmin, kmax, ai;
    if (!strcmp(argv[1], "enum6") && argc >= 4) { n = 6; vmin = atoi(argv[2]); kmin = 0; kmax = atoi(argv[3]); ai = 4; }
    else if (!strcmp(argv[1], "enum7") && argc >= 5) { n = 7; vmin = atoi(argv[2]); kmin = atoi(argv[3]); kmax = atoi(argv[4]); ai = 5; }
    else if (!strcmp(argv[1], "enum") && argc >= 6) { n = atoi(argv[2]); vmin = atoi(argv[3]); kmin = atoi(argv[4]); kmax = atoi(argv[5]); ai = 6; }
    else { fprintf(stderr, "usage: see header of gen.c\n"); return 1; }
    long piece = 0, npieces = 1;
    const char *lin = NULL, *lout = NULL;
    FILE *statfp = NULL;
    for (; ai < argc; ai++) {
        if (!strcmp(argv[ai], "-p") && ai + 1 < argc) piece = atol(argv[++ai]);
        else if (!strcmp(argv[ai], "-q") && ai + 1 < argc) npieces = atol(argv[++ai]);
        else if (!strcmp(argv[ai], "-L") && ai + 1 < argc) lin = argv[++ai];
        else if (!strcmp(argv[ai], "-W") && ai + 1 < argc) lout = argv[++ai];
        else if (!strcmp(argv[ai], "-b") && ai + 1 < argc) base_dim = atoi(argv[++ai]);
        else if (!strcmp(argv[ai], "-a")) printaut = 1;
        else if (!strcmp(argv[ai], "-s") && ai + 1 < argc) statfp = fopen(argv[++ai], "w");
        else { fprintf(stderr, "bad option %s\n", argv[ai]); return 1; }
    }
    if (n < 1 || n > MAXN || base_dim < 1 || base_dim > 4 || piece < 0 || piece >= npieces) { fprintf(stderr, "bad arguments\n"); return 1; }
    clock_t t0 = clock();
    enumerate(n, vmin, kmin, kmax, NULL, piece, npieces, lin, lout, statfp);
    fflush(outfp);
    double sec = (double)(clock() - t0) / CLOCKS_PER_SEC;
    long long tot = 0;
    for (int v = 0; v <= 128; v++)
        for (int k = 0; k <= 128; k++)
            if (cnt_vk[v][k]) {
                fprintf(stderr, "# v %d k %d classes %lld labelled ", v, k, cnt_vk[v][k]);
                print_u128(stderr, orb_vk[v][k]);
                fprintf(stderr, "\n");
                tot += cnt_vk[v][k];
            }
    fprintf(stderr, "# total %lld classes, %lld nodes, %.2f s cpu, piece %ld of %ld\n", tot, nodes, sec, piece, npieces);
    if (statfp) fclose(statfp);
    return 0;
}
