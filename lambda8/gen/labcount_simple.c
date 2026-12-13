/*
 * labcount_simple.c -- count labelled snakepits (induced linear forests) of Q_n by (v, k).
 * Written separately from gen.c and shares no code with it.
 *
 *   labcount_simple N VMIN KMIN KMAX [-p I -q M]
 *
 * Plain depth-first search over the vertices 0..2^N-1 in increasing order
 * (include / exclude), degree check and a union-find with rollback for cycles.
 * Pruning: |S| + (bound on what can still be added) >= VMIN, the bound being, for
 * every aligned Q_b block (b = min(N,4)), the largest linear forest of Q_b inside
 * the block's decided-in plus still-possible vertices (table by exhaustion).
 * -p I -q M: the search tree is cut at depth D = min(2^N, 20); the nodes at that
 * depth are numbered in search order and piece I takes those with number % M == I.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

typedef unsigned __int128 u128;

static int n, N, vmin, kmin, kmax;
static int deg[128], inS[128];
static int par[128], sz[128];
static int ustack[256], usp;
static long long cnt[129][129];
static int bdim, bsize, nblocks;
static int T[65536];
static int sat_nb[128];     /* number of neighbours of x that have degree 2 */
static long long piece = 0, npieces = 1, cutno = 0;
static int cutdepth;

static int find(int x) { while (par[x] != x) x = par[x]; return x; }

static int lf_small(int b, int U) {
    /* is U (subset of Q_b) an induced linear forest?  direct check */
    int P = 1 << b, p[16], e = 0, v = 0;
    for (int x = 0; x < P; x++) p[x] = x;
    for (int x = 0; x < P; x++) {
        if (!((U >> x) & 1)) continue;
        v++;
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
            p[a] = c; e++;
        }
    }
    (void)e; (void)v;
    return 1;
}

static void build_table(void) {
    int P = 1 << bdim, NS = 1 << P;
    for (int U = 0; U < NS; U++) {
        if (!lf_small(bdim, U)) { T[U] = -1; continue; }
        T[U] = __builtin_popcount((unsigned)U);
    }
    /* T[U] = max over subsets */
    for (int U = 0; U < NS; U++) {
        int best = T[U] < 0 ? 0 : T[U];
        for (int W = U; W; W = (W - 1) & U) if (T[W] > best) best = T[W];
        T[U] = best;
    }
}

static int possible(int x) {
    /* can undecided x still be added? (not adjacent to a degree-2 vertex) */
    return sat_nb[x] == 0;
}

static int bound(int pos, int v) {
    /* upper bound on the final |S| */
    int ub = 0;
    for (int b = 0; b < nblocks; b++) {
        int U = 0;
        for (int t = 0; t < bsize; t++) {
            int x = b * bsize + t;
            if (x < pos) { if (inS[x]) U |= 1 << t; }
            else if (possible(x)) U |= 1 << t;
        }
        ub += T[U];
    }
    (void)v;
    return ub;
}

static void dfs(int pos, int v, int e) {
    if (pos == cutdepth && npieces > 1) {
        long long c = cutno++;
        if (c % npieces != piece) return;
    }
    if (pos == N) {
        int k = v - e;
        if (v >= vmin && k >= kmin && k <= kmax) cnt[v][k]++;
        return;
    }
    if (vmin > 0 && bound(pos, v) < vmin) return;
    int x = pos;
    /* include */
    if (possible(x)) {
        int nb[8], c = 0, ok = 1;
        for (int i = 0; i < n; i++) {
            int y = x ^ (1 << i);
            if (y < x && inS[y]) nb[c++] = y;
        }
        if (c > 2) ok = 0;
        for (int t = 0; t < c && ok; t++) if (deg[nb[t]] >= 2) ok = 0;
        if (ok) {
            int save = usp;
            for (int t = 0; t < c && ok; t++) {
                int a = find(x), b = find(nb[t]);
                if (a == b) { ok = 0; break; }
                if (sz[a] > sz[b]) { int tt = a; a = b; b = tt; }
                par[a] = b; sz[b] += sz[a]; ustack[usp++] = a;
            }
            if (ok) {
                inS[x] = 1; deg[x] = c;
                for (int t = 0; t < c; t++) deg[nb[t]]++;
                /* saturation bookkeeping */
                int sat[3], ns = 0;
                if (deg[x] == 2) sat[ns++] = x;
                for (int t = 0; t < c; t++) if (deg[nb[t]] == 2) sat[ns++] = nb[t];
                for (int s = 0; s < ns; s++)
                    for (int i = 0; i < n; i++) sat_nb[sat[s] ^ (1 << i)]++;
                dfs(pos + 1, v + 1, e + c);
                for (int s = 0; s < ns; s++)
                    for (int i = 0; i < n; i++) sat_nb[sat[s] ^ (1 << i)]--;
                for (int t = 0; t < c; t++) deg[nb[t]]--;
                deg[x] = 0; inS[x] = 0;
            }
            while (usp > save) { int a = ustack[--usp]; int b = par[a]; sz[b] -= sz[a]; par[a] = a; }
        }
    }
    /* exclude */
    dfs(pos + 1, v, e);
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: labcount_simple N VMIN KMIN KMAX [-p I -q M]\n"); return 1; }
    n = atoi(argv[1]); vmin = atoi(argv[2]); kmin = atoi(argv[3]); kmax = atoi(argv[4]);
    for (int i = 5; i < argc; i++) {
        if (!strcmp(argv[i], "-p") && i + 1 < argc) piece = atoll(argv[++i]);
        else if (!strcmp(argv[i], "-q") && i + 1 < argc) npieces = atoll(argv[++i]);
    }
    N = 1 << n;
    cutdepth = N < 20 ? N : 20;
    bdim = n < 4 ? n : 4; bsize = 1 << bdim; nblocks = N / bsize;
    build_table();
    for (int x = 0; x < N; x++) { par[x] = x; sz[x] = 1; }
    clock_t t0 = clock();
    dfs(0, 0, 0);
    double sec = (double)(clock() - t0) / CLOCKS_PER_SEC;
    long long tot = 0;
    for (int v = 0; v <= 128; v++)
        for (int k = 0; k <= 128; k++)
            if (cnt[v][k]) { printf("v %d k %d labelled %lld\n", v, k, cnt[v][k]); tot += cnt[v][k]; }
    printf("# total %lld, %.2f s cpu, piece %lld of %lld\n", tot, sec, piece, npieces);
    return 0;
}
