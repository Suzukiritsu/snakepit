/*
 * labcount.c -- count labelled snakepits (induced linear forests) of Q_n by (v, k).
 * Shares no code with gen.c.  Built twice: n <= 6 with 64-bit masks (labcount) and
 * n <= 7 with 128-bit masks (-DWIDE, labcount7).
 *
 *   labcount N VMIN KMIN KMAX [-p I -q M] [-o]
 *   -o also prints every counted set as hex (2^N/4 digits).
 *
 * Depth-first search over the vertices in increasing order.  A vertex is "possible"
 * if it is undecided, not in S, has at most two neighbours in S and none of them has
 * degree 2; this property can only be lost as S grows, so impossible undecided vertices
 * are excluded at once and the search branches only on the lowest possible vertex.
 * When nothing is possible the current S is counted.  Cycles: union-find with rollback.
 * Pruning (k): when KMAX < 128, 2k = sum over S of (2 - deg) at the end, and the degree of
 * a vertex can still grow only by its possible neighbours; the branch is cut when this
 * lower bound on 2k exceeds 2 KMAX.
 * Pruning (KMIN): adding a vertex raises k by at most one, so k can end at most at
 * (v - e) + (bound below - v).
 * Pruning (v): |S| can grow at most to sum over aligned Q4 blocks of the largest linear
 * forest of Q4 inside (S or possible) in that block (table by exhaustion); the branch
 * is cut when this is below VMIN.
 * -r L (rooted count, L = 2, 3 or 4, needs VMIN > (L-1) KMAX and n >= L-1): every counted
 *   set has a component with at least L vertices.  Let E(S) be the ordered L-tuples formed
 *   by the first L vertices of such a component read from one of its two ends;
 *   |E(S)| = R(S) = 2 * (number of components with >= L vertices).  The ordered induced
 *   paths on L vertices are exactly (x0, x0^e_a, x0^e_a^e_b, x0^e_a^e_b^e_c) with a, b, c
 *   distinct (c = a would close a 4-cycle), 2^n n (n-1) (n-2) of them for L = 4 (fewer
 *   factors for smaller L), and Aut(Q_n) maps t0 = (0, 1, 3, 7) (its first L entries) to
 *   each of them.  Hence
 *       #sets = (number of ordered L-paths) * sum over sets S with t0 in E(S) of 1/R(S),
 *   and only those S are searched: the vertices of t0 are put in S and the neighbours that
 *   would change the path from 0 are excluded.
 * -p I -q M: nodes at branching depth 12 are numbered in search order; piece I keeps
 * those with number % M == I (the nodes counted before that depth go to piece 0).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#ifdef WIDE
typedef unsigned __int128 u64;
#define NMAX 7
static inline int ctzm(u64 x) { uint64_t lo = (uint64_t)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((uint64_t)(x >> 64)); }
static inline int popm(u64 x) { return __builtin_popcountll((uint64_t)x) + __builtin_popcountll((uint64_t)(x >> 64)); }
#else
typedef uint64_t u64;
#define NMAX 6
static inline int ctzm(u64 x) { return __builtin_ctzll(x); }
static inline int popm(u64 x) { return __builtin_popcountll(x); }
#endif

static int n, N, vmin, kmin, kmax;
static u64 ALL, LO[NMAX];
static int par[128], sz[128], ustack[128], usp;
static long long cnt[129][129];
static int rooted = 0;
static long long cntR[129][41][82];
static int T[65536];
static int bdim, bsize, nblocks;
static long long piece = 0, npieces = 1, cutno = 0;
static int printsets = 0;
static void printhex(u64 S) {
    int nd = N / 4;
    char buf[40];
    for (int i = 0; i < nd; i++) buf[i] = "0123456789abcdef"[(int)((S >> (4 * (nd - 1 - i))) & 15)];
    buf[nd] = 0;
    printf("set %s\n", buf);
}
#define CUTDEPTH 12

static inline u64 fl(u64 S, int d) { int sh = 1 << d; return ((S & LO[d]) << sh) | ((S >> sh) & LO[d]); }
static int find(int x) { while (par[x] != x) x = par[x]; return x; }

static int is_lf_small(int b, int U) {
    int P = 1 << b, p[16];
    for (int x = 0; x < P; x++) p[x] = x;
    for (int x = 0; x < P; x++) {
        if (!((U >> x) & 1)) continue;
        int d = 0;
        for (int i = 0; i < b; i++) if ((U >> (x ^ (1 << i))) & 1) d++;
        if (d > 2) return 0;
    }
    for (int x = 0; x < P; x++) {
        if (!((U >> x) & 1)) continue;
        for (int i = 0; i < b; i++) {
            int y = x ^ (1 << i);
            if (y < x || !((U >> y) & 1)) continue;
            int a = x, c = y;
            while (p[a] != a) a = p[a];
            while (p[c] != c) c = p[c];
            if (a == c) return 0;
            p[a] = c;
        }
    }
    return 1;
}

static void dfs(u64 S, u64 und, int v, int e, int depth) {
    if (depth == CUTDEPTH && npieces > 1) {
        long long c = cutno++;
        if (c % npieces != piece) return;
    }
    /* neighbour counts of every vertex (bit-sliced) */
    u64 c1 = 0, c2 = 0, c3 = 0;
    for (int d = 0; d < n; d++) { u64 nb = fl(S, d); c3 |= c2 & nb; c2 |= c1 & nb; c1 |= nb; }
    u64 sat = S & c2;                       /* degree-2 vertices of S */
    u64 adjsat = 0;
    for (int d = 0; d < n; d++) adjsat |= fl(sat, d);
    u64 poss = und & ~S & ~c3 & ~adjsat;
    if (kmax < 128) {
        /* 2k = sum over S of (2 - deg) at the end; a vertex's degree can grow only by
           neighbours that are still possible */
        u64 p1 = 0, p2 = 0;
        for (int d = 0; d < n; d++) { u64 nb = fl(poss, d); p2 |= p1 & nb; p1 |= nb; }
        u64 g1 = c1 | p1, g2 = c2 | p2 | (c1 & p1);
        int lb = 2 * v - popm(S & g1) - popm(S & g2);
        if (lb > 2 * kmax) return;
    }
    if (!poss) {
        if (npieces > 1 && depth < CUTDEPTH && piece != 0) return;
        int k = v - e;
        if (v >= vmin && k >= kmin && k <= kmax) {
            cnt[v][k]++;
            if (printsets) printhex(S);
            if (rooted) {
                int R = 0;
                for (int y = 0; y < N; y++) if (((S >> y) & 1) && par[y] == y && sz[y] >= rooted) R += 2;
                cntR[v][k][R]++;
            }
        }
        return;
    }
    if (vmin > 0) {
        u64 av = S | poss;
        int ub = 0;
        for (int b = 0; b < nblocks; b++) ub += T[(int)((av >> (b * bsize)) & (u64)((1u << bsize) - 1))];
        if (ub < vmin) return;
        /* adding a vertex raises the number of components by at most one */
        if ((v - e) + (ub - v) < kmin) return;
    }
    int x = ctzm(poss);
    u64 xb = (u64)1 << x;
    u64 und2 = und & ~((xb << 1) - 1);       /* positions > x stay undecided */
    /* include x */
    {
        int nb[8], c = 0, ok = 1;
        for (int i = 0; i < n; i++) { int y = x ^ (1 << i); if ((S >> y) & 1) nb[c++] = y; }
        if (c > 2) ok = 0;
        int save = usp;
        for (int t = 0; t < c && ok; t++) {
            if ((sat >> nb[t]) & 1) { ok = 0; break; }
            int a = find(x), b = find(nb[t]);
            if (a == b) { ok = 0; break; }
            if (sz[a] > sz[b]) { int tt = a; a = b; b = tt; }
            par[a] = b; sz[b] += sz[a]; ustack[usp++] = a;
        }
        if (ok) dfs(S | xb, und2, v + 1, e + c, depth + 1);
        while (usp > save) { int a = ustack[--usp]; int b = par[a]; sz[b] -= sz[a]; par[a] = a; }
    }
    /* exclude x */
    dfs(S, und2, v, e, depth + 1);
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: labcount N VMIN KMIN KMAX [-p I -q M]\n"); return 1; }
    n = atoi(argv[1]); vmin = atoi(argv[2]); kmin = atoi(argv[3]); kmax = atoi(argv[4]);
    for (int i = 5; i < argc; i++) {
        if (!strcmp(argv[i], "-p") && i + 1 < argc) piece = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-q") && i + 1 < argc) npieces = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-o")) printsets = 1;
        else if (!strcmp(argv[i], "-r") && i + 1 < argc) rooted = atoi(argv[++i]);
    }
    if (n < 1 || n > NMAX) { fprintf(stderr, "n must be 1..%d\n", NMAX); return 1; }
    N = 1 << n;
    ALL = 0;
    for (int x = 0; x < N; x++) ALL |= (u64)1 << x;
    for (int d = 0; d < n; d++) { LO[d] = 0; for (int x = 0; x < N; x++) if (!((x >> d) & 1)) LO[d] |= (u64)1 << x; }
    bdim = n < 4 ? n : 4; bsize = 1 << bdim; nblocks = N / bsize;
    int P = bsize, NS = 1 << P;
    for (int U = 0; U < NS; U++) T[U] = is_lf_small(bdim, U) ? __builtin_popcount((unsigned)U) : 0;
    for (int U = 0; U < NS; U++) {            /* T[U] = max over subsets W of U */
        int best = T[U];
        for (int W = U; W; W = (W - 1) & U) if (T[W] > best) best = T[W];
        T[U] = best;
    }
    for (int x = 0; x < N; x++) { par[x] = x; sz[x] = 1; }
    clock_t t0 = clock();
    if (!rooted) dfs(0, ALL, 0, 0, 0);
    else {
        int L = rooted;
        if (L < 2 || L > 4 || n < L - 1 || vmin <= (L - 1) * kmax || kmax > 40) {
            fprintf(stderr, "-r L needs 2 <= L <= 4, n >= L-1, VMIN > (L-1) KMAX, KMAX <= 40\n"); return 1;
        }
        /* path 0 - 1 - 3 - 7 cut to L vertices: 0 has degree 1, inner vertices degree 2 */
        const int t0[4] = {0, 1, 3, 7};
        u64 S0 = 0, X0 = 0;
        for (int j = 0; j < L; j++) S0 |= (u64)1 << t0[j];
        for (int j = 0; j < L - 1; j++) {
            /* t0[j] keeps exactly its path neighbours t0[j-1] and t0[j+1] */
            for (int i = 0; i < n; i++) {
                int y = t0[j] ^ (1 << i);
                if ((j > 0 && y == t0[j - 1]) || y == t0[j + 1]) continue;
                X0 |= (u64)1 << y;
            }
        }
        for (int j = 0; j + 1 < L; j++) par[t0[j]] = t0[j + 1];
        sz[t0[L - 1]] = L;
        dfs(S0, ALL & ~S0 & ~X0, L, L - 1, 0);
    }
    double sec = (double)(clock() - t0) / CLOCKS_PER_SEC;
    long long tot = 0;
    for (int v = 0; v <= 128; v++)
        for (int k = 0; k <= 128; k++)
            if (cnt[v][k]) {
                if (!rooted) { printf("v %d k %d labelled %lld\n", v, k, cnt[v][k]); tot += cnt[v][k]; continue; }
                /* labelled = Tn * sum_R cntR / R, exactly */
                unsigned __int128 D = 1, num = 0;
                for (int R = 1; R < 82; R++) if (cntR[v][k][R]) { unsigned __int128 g = D, h = (unsigned __int128)R; while (h) { unsigned __int128 t = g % h; g = h; h = t; } D = D / g * R; }
                for (int R = 1; R < 82; R++) if (cntR[v][k][R]) num += (unsigned __int128)cntR[v][k][R] * (D / R);
                unsigned __int128 Tn = (unsigned __int128)N * n;
                if (rooted >= 3) Tn *= (unsigned)(n - 1);
                if (rooted >= 4) Tn *= (unsigned)(n - 2);
                unsigned __int128 tot128 = Tn * num;
                for (int R = 1; R < 82; R++) if (cntR[v][k][R]) printf("raw v %d k %d R %d sets %lld tuples %llu\n", v, k, R, cntR[v][k][R], (unsigned long long)Tn);
                if (tot128 % D) { printf("v %d k %d partial (combine the raw lines)\n", v, k); continue; }
                long long lab = (long long)(tot128 / D);
                printf("v %d k %d labelled %lld\n", v, k, lab); tot += lab;
            }
    printf("# total %lld, %.2f s cpu, piece %lld of %lld\n", tot, sec, piece, npieces);
    return 0;
}
