/*
 * canontest.c -- brute-force reference for the canonical form (shares no code with gen.c).
 *
 *   canontest all4                 every subset of Q4: "hex bfcanon orbitid"
 *   canontest file N < hexes       "hex bfcanon |Aut(S)|" for each given set (brute force)
 *   canontest rand N COUNT SEED    random sets of Q_N (and random snakepits):
 *                                  "hexS hex(g S) bfcanon(S) hexT T_in_orbit_of_S"
 *
 * bfcanon(S) = min over all 2^N * N! automorphisms g of the number sum_{x in gS} 2^x,
 * each g applied element by element.  orbitid: union-find over all subsets of Q4
 * under all 384 automorphisms.  T is either g'(S) for a random g' or a random set
 * of the same size; T_in_orbit_of_S is decided by trying every automorphism.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef unsigned __int128 u128;
static const u128 ONE = 1;

static int n, N, naut;
static uint8_t *perm;   /* naut x N table of images */

static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static void build_auts(void) {
    int p[8];
    for (int i = 0; i < n; i++) p[i] = i;
    int fact = 1; for (int i = 2; i <= n; i++) fact *= i;
    naut = fact * N;
    perm = malloc((size_t)naut * (size_t)N);
    int a = 0;
    for (int f = 0; f < fact; f++) {
        for (int c = 0; c < N; c++) {
            for (int x = 0; x < N; x++) {
                int y = 0;
                for (int i = 0; i < n; i++) if ((x >> i) & 1) y |= 1 << p[i];
                perm[(size_t)a * N + x] = (uint8_t)(y ^ c);
            }
            a++;
        }
        /* next permutation (lexicographic) */
        int i = n - 2;
        while (i >= 0 && p[i] > p[i + 1]) i--;
        if (i < 0) break;
        int j = n - 1;
        while (p[j] < p[i]) j--;
        int t = p[i]; p[i] = p[j]; p[j] = t;
        for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = p[l]; p[l] = p[r]; p[r] = t; }
    }
    if (a != naut) { fprintf(stderr, "aut count\n"); exit(1); }
}

static u128 image(int a, u128 S) {
    u128 R = 0;
    const uint8_t *pm = perm + (size_t)a * N;
    for (int x = 0; x < N; x++) if ((S >> x) & 1) R |= ONE << pm[x];
    return R;
}

static u128 bfcanon(u128 S) {
    u128 best = 0; int have = 0;
    int el[128], ne = 0;
    for (int x = 0; x < N; x++) if ((S >> x) & 1) el[ne++] = x;
    for (int a = 0; a < naut; a++) {
        const uint8_t *pm = perm + (size_t)a * N;
        u128 R = 0;
        for (int t = 0; t < ne; t++) R |= ONE << pm[el[t]];
        if (!have || R < best) { best = R; have = 1; }
    }
    return best;
}

static void hex(u128 S, char *buf) {
    int nd = N / 4;
    for (int i = 0; i < nd; i++) buf[i] = "0123456789abcdef"[(int)((S >> (4 * (nd - 1 - i))) & 15)];
    buf[nd] = 0;
}

static int ufp[65536];
static int uf(int x) { while (ufp[x] != x) x = ufp[x] = ufp[ufp[x]]; return x; }

/* random snakepit: greedy random insertion keeping an induced linear forest */
static u128 rand_snakepit(void) {
    u128 S = 0;
    int deg[128] = {0}, comp[128];
    for (int x = 0; x < N; x++) comp[x] = x;
    int tries = (int)(rnd() % (unsigned)(4 * N)) + 1;
    for (int t = 0; t < tries; t++) {
        int x = (int)(rnd() % (unsigned)N);
        if ((S >> x) & 1) continue;
        int nb[8], c = 0;
        for (int i = 0; i < n; i++) { int y = x ^ (1 << i); if ((S >> y) & 1) nb[c++] = y; }
        if (c > 2) continue;
        int ok = 1;
        for (int i = 0; i < c; i++) if (deg[nb[i]] >= 2) ok = 0;
        if (c == 2 && comp[nb[0]] == comp[nb[1]]) ok = 0;
        if (!ok) continue;
        S |= ONE << x; deg[x] = c;
        for (int i = 0; i < c; i++) deg[nb[i]]++;
        /* relabel components */
        int newc = x;
        for (int i = 0; i < c; i++) { int old = comp[nb[i]]; for (int y = 0; y < N; y++) if (comp[y] == old) comp[y] = newc; }
        comp[x] = newc;
    }
    return S;
}

int main(int argc, char **argv) {
    if (argc >= 2 && !strcmp(argv[1], "all4")) {
        n = 4; N = 16; build_auts();
        for (int s = 0; s < 65536; s++) ufp[s] = s;
        for (int s = 0; s < 65536; s++)
            for (int a = 0; a < naut; a++) {
                int t = (int)image(a, (u128)s);
                int r1 = uf(s), r2 = uf(t);
                if (r1 != r2) ufp[r1] = r2;
            }
        char b1[8], b2[8];
        for (int s = 0; s < 65536; s++) {
            hex((u128)s, b1); hex(bfcanon((u128)s), b2);
            printf("%s %s %d\n", b1, b2, uf(s));
        }
        return 0;
    }
    if (argc >= 5 && !strcmp(argv[1], "rand")) {
        n = atoi(argv[2]); N = 1 << n; int count = atoi(argv[3]); rs = (uint64_t)atoll(argv[4]) * 2654435761ULL + 12345;
        build_auts();
        char b1[40], b2[40], b3[40], b4[40];
        for (int c = 0; c < count; c++) {
            u128 S = 0;
            int kind = c % 3;
            if (kind == 2) S = rand_snakepit();
            else {
                int dens = (int)(rnd() % 100);
                for (int x = 0; x < N; x++) if ((int)(rnd() % 100) < dens) S |= ONE << x;
            }
            int a = (int)(rnd() % (unsigned)naut);
            u128 gS = image(a, S);
            u128 T;
            int intended = (int)(rnd() % 2);
            if (intended) T = image((int)(rnd() % (unsigned)naut), S);
            else {
                /* random set of the same size */
                int sz = 0; for (int x = 0; x < N; x++) if ((S >> x) & 1) sz++;
                T = 0; int have = 0;
                while (have < sz) { int x = (int)(rnd() % (unsigned)N); if (!((T >> x) & 1)) { T |= ONE << x; have++; } }
            }
            int inorb = 0;
            for (int b = 0; b < naut && !inorb; b++) if (image(b, S) == T) inorb = 1;
            hex(S, b1); hex(gS, b2); hex(bfcanon(S), b3); hex(T, b4);
            printf("%s %s %s %s %d\n", b1, b2, b3, b4, inorb);
        }
        return 0;
    }
    if (argc >= 3 && !strcmp(argv[1], "file")) {
        /* read hex sets of Q_N from stdin; print "hex bfcanon |Aut(S)|" (both by brute force) */
        n = atoi(argv[2]); N = 1 << n;
        build_auts();
        char line[256], b1[40], b2[40];
        while (fgets(line, sizeof line, stdin)) {
            u128 S = 0; int len = 0;
            while (line[len] && line[len] != ' ' && line[len] != '\n') {
                int c = line[len], h = (c >= 'a') ? c - 'a' + 10 : c - '0';
                S = (S << 4) | (u128)h; len++;
            }
            if (!len) continue;
            int el[128], ne = 0;
            for (int x = 0; x < N; x++) if ((S >> x) & 1) el[ne++] = x;
            u128 best = 0; int have = 0; long stab = 0;
            for (int a = 0; a < naut; a++) {
                const uint8_t *pm = perm + (size_t)a * N;
                u128 R = 0;
                for (int t = 0; t < ne; t++) R |= ONE << pm[el[t]];
                if (!have || R < best) { best = R; have = 1; }
                if (R == S) stab++;
            }
            hex(S, b1); hex(best, b2);
            printf("%s %s %ld\n", b1, b2, stab);
        }
        return 0;
    }
    fprintf(stderr, "usage\n");
    return 1;
}
