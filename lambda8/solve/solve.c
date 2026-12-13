/* Exact solver for the completion problem of SPEC.md.
   Usage: solve [-n NODES] [-t SECONDS] [-v] [FILE]
   Reads instances (hexA [hexM] K E0 Cmax), one per line, from FILE or stdin, and prints
   "SAT b1 b2 ... time", "UNSAT time" or "LIMIT time" per line. The rules are listed and
   proved in METHOD.md; the rule numbers below refer to it. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;
#define BIT(i) (((u128)1) << (i))

/* ---------- bit operations on vertex sets of Q7 (bit v = vertex v) ---------- */
static u128 MK[6];   /* MK[k]: positions whose index has bit k = 0 */
static u128 NB[128]; /* neighbourhoods in Q7 */
static u128 EVEN7;   /* vertices of even Hamming weight */

static inline u128 flip(u128 x, int k) { /* {v : v ^ (1<<k) in x} */
    if (k == 6) return (x >> 64) | (x << 64);
    int s = 1 << k;
    return ((x >> s) & MK[k]) | ((x & MK[k]) << s);
}
static inline u128 nbrof(u128 x) {
    return flip(x,0)|flip(x,1)|flip(x,2)|flip(x,3)|flip(x,4)|flip(x,5)|flip(x,6);
}
static inline int pc(u128 x) { return __builtin_popcountll((u64)x) + __builtin_popcountll((u64)(x >> 64)); }
static inline int ctz(u128 x) { u64 lo = (u64)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((u64)(x >> 64)); }

/* number of neighbours in x of every vertex, as threshold masks */
typedef struct { u128 ge1, ge2, ge3; } Cnt;
static inline Cnt count(u128 x) {
    u128 c0 = 0, c1 = 0, c2 = 0;
    for (int k = 0; k < 7; k++) {
        u128 y = flip(x, k);
        u128 t = c0 & y; c0 ^= y;
        u128 t2 = c1 & t; c1 ^= t;
        c2 |= t2;
    }
    Cnt c; c.ge1 = c0 | c1 | c2; c.ge2 = c1 | c2; c.ge3 = c2 | (c1 & c0);
    return c;
}

/* ---------- Q4 table (rules R8, R10) ----------
   F4[m] = size of a largest set S inside the vertex set m of Q4 (m a 16-bit mask) such that S
   induces a linear forest. LF16[m] = 1 if m itself induces a linear forest. */
static unsigned char F4[65536], LF16[65536];
static void init_tables(void) {
    for (int m = 0; m < 65536; m++) {
        int ok = 1, e = 0;
        for (int v = 0; v < 16 && ok; v++) if (m >> v & 1) {
            int d = 0; for (int k = 0; k < 4; k++) d += m >> (v ^ (1 << k)) & 1;
            if (d > 2) ok = 0;
            e += d;
        }
        if (ok) { /* acyclic iff edges = vertices - components */
            e /= 2; int seen = 0, c = 0;
            for (int v = 0; v < 16; v++) if ((m >> v & 1) && !(seen >> v & 1)) {
                c++; int st[16], sp = 0; st[sp++] = v; seen |= 1 << v;
                while (sp) {
                    int x = st[--sp];
                    for (int k = 0; k < 4; k++) { int y = x ^ (1 << k); if ((m >> y & 1) && !(seen >> y & 1)) { seen |= 1 << y; st[sp++] = y; } }
                }
            }
            if (__builtin_popcount(m) - e != c) ok = 0;
        }
        LF16[m] = (unsigned char)ok;
        /* every proper subset of m lies in some m minus one vertex, and those come earlier */
        if (ok) F4[m] = (unsigned char)__builtin_popcount(m);
        else {
            int best = 0;
            for (int v = 0; v < 16; v++) if (m >> v & 1) { int t = F4[m & ~(1 << v)]; if (t > best) best = t; }
            F4[m] = (unsigned char)best;
        }
    }
}

/* The 35 partitions of Q7 into eight Q4 subcubes, one per 4-set D of coordinates. An index-bit
   permutation (a few delta swaps) moves D to coordinates 0..3, so the subcubes become the eight
   16-bit chunks; it preserves Hamming weight. */
static int npart, pns[35], psh[35][4];
static u128 pmask[35][4];
static void init_parts(void) {
    npart = 0;
    for (int a = 0; a < 7; a++) for (int b = a + 1; b < 7; b++) for (int c = b + 1; c < 7; c++) for (int d = c + 1; d < 7; d++) {
        int D[4] = {a, b, c, d}, n = 0;
        for (int t = 0; t < 4; t++) if (D[t] != t) {
            int i = t, j = D[t];
            u128 m = 0;
            for (int p = 0; p < 128; p++) if ((p >> i & 1) && !(p >> j & 1)) m |= BIT(p);
            psh[npart][n] = (1 << j) - (1 << i); pmask[npart][n] = m; n++;
        }
        pns[npart] = n; npart++;
    }
}
static inline u128 permute(u128 x, int p) {
    for (int s = 0; s < pns[p]; s++) {
        int sh = psh[p][s]; u128 m = pmask[p][s];
        u128 t = ((x >> sh) ^ x) & m; x ^= t ^ (t << sh);
    }
    return x;
}

/* ---------- instance ---------- */
static u128 Am, Mm, R, AEND, AISO;
static int Adeg[128], cA, eA, K, E0, Cmax, N, dlo, dhi;

/* rule R8: upper bound on |B| for every B inside x, from the 35 partitions into Q4 subcubes */
static int qbest_p;
static int q4bound(u128 x) {
    int best = 999;
    for (int p = 0; p < npart; p++) {
        u128 y = permute(x, p);
        int s = 0;
        for (int c = 0; c < 8; c++) s += F4[(int)(y >> (16 * c)) & 0xFFFF];
        if (s < best) { best = s; qbest_p = p; }
    }
    return best;
}
/* rule R9: |B| = 2|B_odd| + delta <= 2|x_odd| + dhi and |B| = 2|B_even| - delta <= 2|x_even| - dlo */
static inline int paritybound(u128 x) {
    int po = 2 * pc(x & ~EVEN7) + dhi, pe = 2 * pc(x & EVEN7) - dlo;
    return po < pe ? po : pe;
}


/* ---------- rule R10: Q4 bound with degree needs ----------
   For a partition into Q4 subcubes and a vertex v of U in subcube Q, ext(v) = number of neighbours
   of v outside Q (in Q7) that are in I|U, plus 1 if v is in A. A new vertex v of B has final
   deficiency >= need(v) - deg_{B cap Q}(v), need(v) = max(0, 2 - ext(v)). The new vertices'
   deficiencies sum to at most sigma = 2K - (lower bound R4). best[j] (per subcube) = largest
   |S|, I cap Q <= S <= (I|U) cap Q, S a linear forest, with total violation <= j. */
#define NDCAP 15
static int NB16[16];
typedef struct { u64 key; unsigned char cap, best[NDCAP + 1]; } NEnt;
#define NCBITS 20
static NEnt *ncache;
static int nd_nu, nd_uv[16], nd_n1, nd_n2, nd_best[NDCAP + 1], nd_cap;
/* S: chosen so far; rem: undecided vertices after position k */
static void nd_dfs(int S, int k, int rem) {
    /* lower bound on the violation of S: degrees can only use vertices of S | rem */
    int avail = S | rem, viol = 0, m = S & nd_n1;
    while (m) { int l = __builtin_ctz(m); m &= m - 1; if (!(avail & NB16[l])) viol++; }
    m = S & nd_n2;
    while (m) { int l = __builtin_ctz(m); m &= m - 1; int d = __builtin_popcount(avail & NB16[l]); if (d < 2) viol += 2 - d; }
    if (viol > nd_cap) return;
    if (k == nd_nu) {
        int sz = __builtin_popcount(S);
        for (int j = viol; j <= nd_cap; j++) if (sz > nd_best[j]) nd_best[j] = sz;
        return;
    }
    /* the largest linear forest inside S | rem bounds every completion */
    if (F4[avail] <= nd_best[viol]) return;
    int v = nd_uv[k], r2 = rem & ~(1 << v);
    int S2 = S | (1 << v);
    if (LF16[S2]) nd_dfs(S2, k + 1, r2);
    nd_dfs(S, k + 1, r2);
}
static const unsigned char *needbest(int i16, int u16, int n1, int n2, int cap) {
    u64 key = (u64)i16 | ((u64)u16 << 16) | ((u64)n1 << 32) | ((u64)n2 << 48);
    NEnt *e = &ncache[(key * 0x9E3779B97F4A7C15ULL) >> (64 - NCBITS)];
    if (e->key == key && e->cap != 255 && e->cap >= cap) return e->best;
    if (cap < 3) cap = 3;
    nd_nu = 0;
    for (int m = u16; m; m &= m - 1) nd_uv[nd_nu++] = __builtin_ctz(m);
    nd_n1 = n1; nd_n2 = n2; nd_cap = cap;
    for (int j = 0; j <= cap; j++) nd_best[j] = -1;
    if (LF16[i16]) nd_dfs(i16, 0, u16);
    e->key = key; e->cap = (unsigned char)cap;
    for (int j = 0; j <= cap; j++) e->best[j] = (unsigned char)(nd_best[j] < 0 ? 0 : nd_best[j]);
    return e->best;
}
static int needbound(u128 I, u128 U, int p, int sig) {
    u128 yi = permute(I, p), yu = permute(U, p), ya = permute(Am, p), yx = yi | yu;
    u128 f4 = flip(yx, 4), f5 = flip(yx, 5), f6 = flip(yx, 6);
    u128 any = f4 | f5 | f6 | ya;
    u128 ge2 = (f4 & f5) | (f4 & f6) | (f5 & f6) | (ya & (f4 | f5 | f6));
    u128 n1 = yu & any & ~ge2, n2 = yu & ~any;
    int tot[NDCAP + 1];
    for (int c = 0; c < 8; c++) {
        int sh = 16 * c;
        const unsigned char *b = needbest((int)(yi >> sh) & 0xFFFF, (int)(yu >> sh) & 0xFFFF,
                                          (int)(n1 >> sh) & 0xFFFF, (int)(n2 >> sh) & 0xFFFF, sig);
        if (c == 0) { for (int j = 0; j <= sig; j++) tot[j] = b[j]; continue; }
        for (int j = sig; j >= 0; j--) {
            int bestv = 0;
            for (int a = 0; a <= j; a++) { int v = tot[j - a] + b[a]; if (v > bestv) bestv = v; }
            tot[j] = bestv;
        }
    }
    return tot[sig];
}

/* ---------- search state ---------- */
typedef struct {
    u128 I, U;              /* B so far; undecided vertices still allowed */
    int nI, Xc, ecur;       /* |I|, cross edges so far, edges of F so far */
    int qb, qn, qp;         /* last value of q4bound(I|U), |I|+|U| at that time, its best partition */
    unsigned char part[256];/* for an end x of a component of F: its other end (itself if isolated) */
} St;                       /* F vertices: 0..127 lower (A), 128..255 upper (128 + b) */

static long long nodes, nodelimit, stat[16];
static double tlimit, t0;
static int limit_hit, verbose;
static u128 solB;
#define FAIL(i) do { stat[i]++; return 0; } while (0)

static double now(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

/* put upper vertex u into B; 0 if F stops being a linear forest (R1, R2) or a count rule (R3) breaks */
static int add(St *s, int u) {
    u128 nb = NB[u] & s->I;
    int isA = (int)((Am >> u) & 1);
    int d = pc(nb) + isA;
    if (d > 2) return 0;
    int ends[2], n = 0;
    while (nb) {
        int v = ctz(nb); nb &= nb - 1;
        int fd = pc(NB[v] & s->I) + (int)((Am >> v) & 1);
        if (fd >= 2) return 0;
        ends[n++] = 128 + v;
    }
    if (isA) { if (Adeg[u] >= 2) return 0; ends[n++] = u; }
    int X = 128 + u;
    if (d == 0) s->part[X] = (unsigned char)X;
    else if (d == 1) { int p = s->part[ends[0]]; s->part[X] = (unsigned char)p; s->part[p] = (unsigned char)X; }
    else {
        if (s->part[ends[0]] == ends[1]) return 0; /* both ends of one path: cycle */
        int p = s->part[ends[0]], q = s->part[ends[1]];
        s->part[p] = (unsigned char)q; s->part[q] = (unsigned char)p;
    }
    s->I |= BIT(u); s->U &= ~BIT(u);
    s->nI++; s->ecur += d; s->Xc += isA;
    if (s->Xc > Cmax || s->ecur > E0 || s->nI > N) return 0;
    return 1;
}

/* Rule R7 (systems). Components of the current F are grouped through the regions (components of
   Q7[U]) that their open end slots touch; each group ends as at least one final component.
   Returns 0 = prune, 1 = nothing, 2 = U changed. */
static int stampv, stamp[256], cidx[256];
static int systems(St *s, Cnt ci, Cnt cu, u128 sat) {
    u128 I = s->I, U = s->U;
    int nc = 0, dead[256], uf[256], endc[256], ne = 0;
    u128 endv[256];
    stampv++;
#define COMP(key) (stamp[key] != stampv ? (stamp[key] = stampv, dead[nc] = 2, uf[nc] = nc, cidx[key] = nc++) : cidx[key])
    u128 ue = I & ~sat;                       /* upper ends */
    while (ue) {
        int x = ctz(ue); ue &= ue - 1;
        int X = 128 + x, p = s->part[X], key = X < p ? X : p;
        int c = COMP(key);
        int fd = (int)((ci.ge1 >> x) & 1) + (int)((Am >> x) & 1);   /* 0 or 1 */
        int slots = 2 - fd;
        int pot = (int)((cu.ge1 >> x) & 1) + (int)((cu.ge2 >> x) & 1);
        int open = slots < pot ? slots : pot;
        dead[c] -= open;
        if (open) { endc[ne] = c; endv[ne] = NB[x] & U; ne++; }
    }
    u128 le = (AEND & ~I) | (AISO & I);       /* lower ends */
    while (le) {
        int a = ctz(le); le &= le - 1;
        int p = s->part[a], key = a < p ? a : p;
        int c = COMP(key);
        if ((U >> a) & 1) { dead[c] -= 1; endc[ne] = c; endv[ne] = BIT(a); ne++; }
    }
#undef COMP
    u128 left = U, slotless = 0;
    while (left) {
        u128 z = left & (~left + 1), prev = 0;
        while (z != prev) { prev = z; z |= nbrof(z) & U; }
        left &= ~z;
        int first = -1;
        for (int i = 0; i < ne; i++) if (endv[i] & z) {
            int c = endc[i];
            while (uf[c] != c) c = uf[c];
            if (first < 0) first = c;
            else if (c != first) uf[c] = first;
        }
        if (first < 0) slotless |= z;
    }
    int sum[256], lb = 0;
    for (int c = 0; c < nc; c++) sum[c] = -1;
    for (int c = 0; c < nc; c++) {
        int r = c; while (uf[r] != r) r = uf[r];
        sum[r] = (sum[r] < 0 ? 0 : sum[r]) + dead[c];
    }
    for (int c = 0; c < nc; c++) if (sum[c] >= 0) lb += sum[c] > 2 ? sum[c] : 2;
    if (lb > 2 * K) FAIL(1);
    if (slotless && 2 * K - lb < 2) { s->U &= ~slotless; return 2; }
    return 1;
}

static int propagate(St *s) {
    for (;;) {
        u128 I = s->I, U = s->U;
        if (s->nI == N) { s->U = 0; return 1; }                      /* R3 */
        if (s->nI + pc(U) < N) FAIL(2);                              /* R3 */
        Cnt ci = count(I);
        if (I & ((Am & ci.ge2) | ci.ge3)) FAIL(3);
        u128 sat = I & ((Am & ci.ge1) | ci.ge2);
        u128 kill = U & (nbrof(sat) | (Am & ci.ge2) | ci.ge3);      /* R1 */
        if (s->Xc >= Cmax) kill |= U & Am;                           /* R3 */
        if (s->ecur >= E0) kill |= U & (ci.ge1 | Am);                /* R3 */
        u128 op = I & ~sat;                                          /* R2 */
        while (op) {
            int x = ctz(op); op &= op - 1;
            int p = s->part[128 + x];
            if (p >= 128) { if (p != 128 + x) kill |= U & NB[x] & NB[p - 128]; }
            else if (((U & NB[x]) >> p) & 1) kill |= BIT(p);
        }
        if (kill) { s->U = U & ~kill; continue; }
        {   /* R8, R9. Removing one vertex from x lowers q4bound(x) by at most 1, and I|U only shrinks */
            u128 x = I | U;
            int n = pc(x);
            if (s->qb - (s->qn - n) < N) {
                s->qb = q4bound(x); s->qn = n; s->qp = qbest_p;
                if (s->qb < N) FAIL(4);
            }
#ifndef NO_R9
            if (paritybound(x) < N) FAIL(8);
#endif
        }
        Cnt cu = count(U);                                           /* R4, R5 */
        u128 F0 = I & ~Am & ~ci.ge1;
        u128 F1 = I & ((~Am & ci.ge1 & ~ci.ge2) | (Am & ~ci.ge1));
        u128 P0 = ~cu.ge1, P1 = cu.ge1 & ~cu.ge2, P2 = cu.ge2 & ~cu.ge3;
        int lbB = 2 * pc(F0 & P0) + pc((F0 & P1) | (F1 & P0));
        int ua = pc(U & Am), room = Cmax - s->Xc;
        int lbA = 2 * cA - s->Xc - (ua < room ? ua : room);
        int lb = lbA + lbB;
        if (lb > 2 * K) FAIL(5);
#ifndef NO_R6
        {   /* R6: a new vertex u has final deficiency >= 2 - (possible F-degree of u) */
            Cnt cx = count(I | U);
            u128 pd0 = ~Am & ~cx.ge1, pd1 = (~Am & cx.ge1 & ~cx.ge2) | (Am & ~cx.ge1);
            u128 bad = 0;
            if (2 * K - lb < 2) bad |= U & pd0;
            if (2 * K - lb < 1) bad |= U & pd1;
            if (bad) { s->U = U & ~bad; continue; }
        }
#endif
#ifndef NO_R10
        if (2 * K - lb <= NDCAP && needbound(I, U, s->qp, 2 * K - lb) < N) FAIL(9);   /* R10 */
#endif
#ifndef NO_R5
        if (lb == 2 * K) {
            u128 force = U & nbrof((F0 & (P1 | P2)) | (F1 & P1));
            if (ua <= room) force |= U & Am;
            if (force) {
                while (force) {
                    int u = ctz(force); force &= force - 1;
                    if (!add(s, u)) FAIL(6);
                }
                continue;
            }
        }
#endif
#ifndef NO_R7
        int r = systems(s, ci, cu, sat);                             /* R7 */
        if (r == 0) return 0;
        if (r == 2) continue;
#endif
        return 1;
    }
}

static int dfs(St *s) {
    nodes++;
    if (nodelimit && nodes > nodelimit) { limit_hit = 1; return -1; }
    if (tlimit > 0 && (nodes & 1023) == 0 && now() - t0 > tlimit) { limit_hit = 1; return -1; }
    if (!propagate(s)) return 0;
    if (s->U == 0) {
        if (s->nI == N && s->ecur == E0 && s->Xc <= Cmax) { solB = s->I; return 1; }
        FAIL(7);
    }
    u128 I = s->I, U = s->U;
    Cnt ci = count(I), cu = count(U);
    u128 sat = I & ((Am & ci.ge1) | ci.ge2);
    u128 op = I & ~sat & cu.ge1;
    int u;
    if (op) {   /* an open end with fewest undecided neighbours */
        u128 c1 = op & ~cu.ge2, c2 = op & ~cu.ge3;
        int w = c1 ? ctz(c1) : c2 ? ctz(c2) : ctz(op);
        u128 cand = NB[w] & U;   /* prefer an A vertex (path can end there) */
        u = (cand & Am) ? ctz(cand & Am) : ctz(cand);
    } else if (U & Am) u = ctz(U & Am);
    else u = ctz(U);
    St c = *s;
    if (add(&c, u)) {
        int r = dfs(&c);
        if (r) return r;
    }
    c = *s; c.U &= ~BIT(u);
    return dfs(&c);
}

/* ---------- input ---------- */
static u128 parsehex(const char *h) {
    char a[17], b[17];
    memcpy(a, h, 16); a[16] = 0; memcpy(b, h + 16, 16); b[16] = 0;
    u64 Hh = strtoull(a, 0, 16), L = strtoull(b, 0, 16);
    return ((u128)Hh << 64) | L;
}

/* 1 if A induces a linear forest in Q7; sets Adeg, cA, eA */
static int setupA(void) {
    eA = 0;
    for (int v = 0; v < 128; v++) {
        Adeg[v] = ((Am >> v) & 1) ? pc(NB[v] & Am) : 0;
        if (Adeg[v] > 2) return 0;
        eA += Adeg[v];
    }
    eA /= 2;
    u128 left = Am; cA = 0;
    while (left) {
        u128 comp = BIT(ctz(left)), prev = 0;
        while (comp != prev) { prev = comp; comp |= nbrof(comp) & Am; }
        left &= ~comp; cA++;
    }
    return pc(Am) - eA == cA;
}

static void init_partners(St *s) {
    memset(s->part, 0, sizeof s->part);
    u128 left = Am;
    while (left) {
        u128 comp = BIT(ctz(left)), prev = 0;
        while (comp != prev) { prev = comp; comp |= nbrof(comp) & Am; }
        left &= ~comp;
        int e[2], n = 0;
        u128 c = comp;
        while (c) { int x = ctz(c); c &= c - 1; if (Adeg[x] <= 1 && n < 2) e[n++] = x; }
        if (n == 1) s->part[e[0]] = (unsigned char)e[0];
        else { s->part[e[0]] = (unsigned char)e[1]; s->part[e[1]] = (unsigned char)e[0]; }
    }
}

int main(int argc, char **argv) {
    const char *fn = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-n") && i + 1 < argc) nodelimit = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-t") && i + 1 < argc) tlimit = atof(argv[++i]);
        else if (!strcmp(argv[i], "-v")) verbose = 1;
        else fn = argv[i];
    }
    u64 m[6] = {0x5555555555555555ULL, 0x3333333333333333ULL, 0x0F0F0F0F0F0F0F0FULL,
                0x00FF00FF00FF00FFULL, 0x0000FFFF0000FFFFULL, 0x00000000FFFFFFFFULL};
    for (int k = 0; k < 6; k++) MK[k] = ((u128)m[k] << 64) | m[k];
    EVEN7 = 0;
    for (int v = 0; v < 128; v++) {
        NB[v] = 0;
        for (int k = 0; k < 7; k++) NB[v] |= BIT(v ^ (1 << k));
        if (!(__builtin_popcount(v) & 1)) EVEN7 |= BIT(v);
    }
    init_tables(); init_parts();
    for (int l = 0; l < 16; l++) { NB16[l] = 0; for (int b = 0; b < 4; b++) NB16[l] |= 1 << (l ^ (1 << b)); }
    ncache = calloc((size_t)1 << NCBITS, sizeof(NEnt));
    for (size_t i = 0; i < ((size_t)1 << NCBITS); i++) ncache[i].cap = 255;
    FILE *f = fn ? fopen(fn, "r") : stdin;
    if (!f) { perror(fn); return 1; }
    char line[512];
    int lineno = 0;
    while (fgets(line, sizeof line, f)) {
        char tok[8][80]; int nt = 0;
        for (char *p = strtok(line, " \t\r\n"); p && nt < 8; p = strtok(0, " \t\r\n")) { strncpy(tok[nt], p, 79); tok[nt][79] = 0; nt++; }
        if (nt == 0) continue;
        lineno++;
        t0 = now();
        int res;
        nodes = 0; limit_hit = 0;
        if (nt == 5) { Am = parsehex(tok[0]); Mm = parsehex(tok[1]); K = atoi(tok[2]); E0 = atoi(tok[3]); Cmax = atoi(tok[4]); }
        else if (nt == 4) { Am = parsehex(tok[0]); Mm = ~(u128)0; K = atoi(tok[1]); E0 = atoi(tok[2]); Cmax = atoi(tok[3]); }
        else { fprintf(stderr, "line %d: bad format\n", lineno); printf("ERROR 0\n"); continue; }
        if (strlen(tok[0]) != 32 || (nt == 5 && strlen(tok[1]) != 32)) { fprintf(stderr, "line %d: bad set\n", lineno); printf("ERROR 0\n"); continue; }
        int okA = setupA();
        N = E0 + K - pc(Am);
        if (!okA) { fprintf(stderr, "line %d: A is not an induced linear forest\n", lineno); res = 0; }
        else if (N < 0 || N > 128 || K < 0 || E0 < 0) res = 0;
        else {
            u128 Aint = 0; AEND = 0; AISO = 0;
            for (int v = 0; v < 128; v++) if ((Am >> v) & 1) {
                if (Adeg[v] == 2) Aint |= BIT(v); else AEND |= BIT(v);
                if (Adeg[v] == 0) AISO |= BIT(v);
            }
            /* R9: |B_even| - |B_odd| lies in [dlo, dhi] */
            int ae = pc(Am & EVEN7), ao = pc(Am & ~EVEN7);
            dlo = ae - ao - K; dhi = ae - ao + K;
            R = Mm & ~Aint;                                          /* R0 */
            St s; memset(&s, 0, sizeof s);
            s.U = R; s.ecur = eA; init_partners(&s);
            s.qb = -1000; s.qn = 0; /* forces the first evaluation */
            if (verbose) fprintf(stderr, "N %d root bounds %d %d |R| %d cA %d dlo %d dhi %d\n", N, q4bound(R), paritybound(R), pc(R), cA, dlo, dhi);
            res = dfs(&s);
        }
        double dt = now() - t0;
        if (res == 1) {
            printf("SAT");
            for (u128 b = solB; b; b &= b - 1) printf(" %d", ctz(b));
            printf(" %.6f\n", dt);
        } else if (res == 0) printf("UNSAT %.6f\n", dt);
        else printf("LIMIT %.6f\n", dt);
        if (verbose) {
            fprintf(stderr, "nodes %lld fails:", nodes);
            for (int i = 0; i < 10; i++) fprintf(stderr, " %lld", stat[i]);
            fprintf(stderr, "\n");
        }
        memset(stat, 0, sizeof stat);
        fflush(stdout);
    }
    return 0;
}
