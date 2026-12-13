/* Brute force for small masks: tries every B subset of M with |B| = E0+K-|A|.
   Usage: brute FILE (lines hexA hexM K E0 Cmax). Prints SAT or UNSAT per line. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int A[128], M[128];

static void decode(const char *s, int *set) {
    for (int v = 0; v < 128; v++) set[v] = 0;
    for (int i = 0; i < 32; i++) {
        char c = s[i];
        int d = c <= '9' ? c - '0' : (c | 32) - 'a' + 10;
        int base = (i < 16 ? 64 : 0) + 4 * (15 - (i % 16));
        for (int b = 0; b < 4; b++) if (d >> b & 1) set[base + b] = 1;
    }
}

/* 1 if F = A + (B shifted) satisfies conditions 1-4 */
static int good(const int *inB, int K, int E0, int Cmax) {
    int inF[256], nv = 0, e2 = 0, cross = 0;
    for (int v = 0; v < 128; v++) { inF[v] = A[v]; inF[v + 128] = inB[v]; if (A[v] && inB[v]) cross++; }
    if (cross > Cmax) return 0;
    for (int v = 0; v < 256; v++) if (inF[v]) {
        nv++; int d = 0;
        for (int k = 0; k < 8; k++) d += inF[v ^ (1 << k)];
        if (d > 2) return 0;
        e2 += d;
    }
    int seen[256] = {0}, q[256], c = 0;
    for (int v = 0; v < 256; v++) if (inF[v] && !seen[v]) {
        c++; int h = 0, t = 0; q[t++] = v; seen[v] = 1;
        while (h < t) { int x = q[h++]; for (int k = 0; k < 8; k++) { int y = x ^ (1 << k); if (inF[y] && !seen[y]) { seen[y] = 1; q[t++] = y; } } }
    }
    return e2 / 2 == nv - c && c == K && e2 / 2 == E0;
}

int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r");
    char a[64], m[64];
    int K, E0, Cmax;
    while (fscanf(f, "%63s %63s %d %d %d", a, m, &K, &E0, &Cmax) == 5) {
        decode(a, A); decode(m, M);
        int na = 0, mv[128], nm = 0;
        for (int v = 0; v < 128; v++) { na += A[v]; if (M[v]) mv[nm++] = v; }
        int N = E0 + K - na, found = 0;
        if (N >= 0 && N <= nm) {
            /* all N-subsets of the nm mask vertices, as index combinations */
            int idx[128];
            for (int i = 0; i < N; i++) idx[i] = i;
            for (;;) {
                int inB[128] = {0};
                for (int i = 0; i < N; i++) inB[mv[idx[i]]] = 1;
                if (good(inB, K, E0, Cmax)) { found = 1; break; }
                int i = N - 1;
                while (i >= 0 && idx[i] == nm - N + i) i--;
                if (i < 0) break;
                idx[i]++;
                for (int j = i + 1; j < N; j++) idx[j] = idx[j - 1] + 1;
            }
        }
        printf("%s\n", found ? "SAT" : "UNSAT");
    }
    return 0;
}
