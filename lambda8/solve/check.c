/* Checker for SAT answers.
   Usage: check INSTANCES OUTPUTS
   Line i of OUTPUTS answers line i of INSTANCES. For every "SAT b1 b2 ... time" line it rebuilds
   F = A u {b+128 : b in B} in Q8 and checks conditions 1-4 of SPEC.md, plus B subset of M,
   using plain arrays only. Prints one line per instance (OK / FAIL reason / SKIP for non-SAT)
   and a summary. Exit status 1 if any SAT line fails. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int hexdigit(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* set[v] = 1 for v in the 128-vertex set encoded by 32 hex digits (H = first 16, L = last 16) */
static int decode(const char *s, int *set) {
    if (strlen(s) != 32) return 0;
    for (int v = 0; v < 128; v++) set[v] = 0;
    for (int i = 0; i < 32; i++) {
        int d = hexdigit(s[i]);
        if (d < 0) return 0;
        /* digit i covers bits 4*(15-i%16) .. +3 of H (i < 16) or L (i >= 16) */
        int base = (i < 16 ? 64 : 0) + 4 * (15 - (i % 16));
        for (int b = 0; b < 4; b++) if (d >> b & 1) set[base + b] = 1;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: check INSTANCES OUTPUTS\n"); return 2; }
    FILE *fi = fopen(argv[1], "r"), *fo = fopen(argv[2], "r");
    if (!fi || !fo) { perror("open"); return 2; }
    char li[1024], lo[4096];
    int lineno = 0, nsat = 0, nok = 0, nfail = 0, nother = 0;
    while (fgets(li, sizeof li, fi)) {
        lineno++;
        if (!fgets(lo, sizeof lo, fo)) { printf("%d FAIL missing output line\n", lineno); nfail++; continue; }
        char *tok[8]; int nt = 0;
        for (char *p = strtok(li, " \t\r\n"); p && nt < 8; p = strtok(0, " \t\r\n")) tok[nt++] = p;
        int A[128], M[128], K, E0, Cmax;
        if (nt == 5) { decode(tok[0], A); decode(tok[1], M); K = atoi(tok[2]); E0 = atoi(tok[3]); Cmax = atoi(tok[4]); }
        else if (nt == 4) { decode(tok[0], A); for (int v = 0; v < 128; v++) M[v] = 1; K = atoi(tok[1]); E0 = atoi(tok[2]); Cmax = atoi(tok[3]); }
        else { printf("%d FAIL bad instance line\n", lineno); nfail++; continue; }

        char *ot[300]; int no = 0;
        for (char *p = strtok(lo, " \t\r\n"); p && no < 300; p = strtok(0, " \t\r\n")) ot[no++] = p;
        if (no == 0 || strcmp(ot[0], "SAT") != 0) { printf("%d SKIP %s\n", lineno, no ? ot[0] : "(empty)"); nother++; continue; }
        nsat++;
        /* the last token is the time; the ones between are the elements of B */
        int inF[256], B[128], bad = 0;
        char why[200] = "";
        for (int v = 0; v < 256; v++) inF[v] = 0;
        for (int v = 0; v < 128; v++) { B[v] = 0; inF[v] = A[v]; }
        for (int i = 1; i < no - 1; i++) {
            char *end; long b = strtol(ot[i], &end, 10);
            if (*end || b < 0 || b > 127) { bad = 1; snprintf(why, sizeof why, "bad element %s", ot[i]); break; }
            if (B[b]) { bad = 1; snprintf(why, sizeof why, "repeated element %ld", b); break; }
            if (!M[b]) { bad = 1; snprintf(why, sizeof why, "element %ld not in M", b); break; }
            B[b] = 1; inF[b + 128] = 1;
        }
        if (!bad) {
            /* degrees and edges in Q8[F] */
            int nv = 0, edges2 = 0, cross = 0;
            for (int v = 0; v < 256; v++) if (inF[v]) {
                nv++;
                int d = 0;
                for (int k = 0; k < 8; k++) if (inF[v ^ (1 << k)]) d++;
                if (d > 2) { bad = 1; snprintf(why, sizeof why, "vertex %d has degree %d", v, d); break; }
                edges2 += d;
            }
            for (int a = 0; a < 128; a++) if (A[a] && B[a]) cross++;
            if (!bad) {
                int edges = edges2 / 2;
                /* components by breadth-first search */
                int seen[256], queue[256], comps = 0;
                for (int v = 0; v < 256; v++) seen[v] = 0;
                for (int v = 0; v < 256; v++) if (inF[v] && !seen[v]) {
                    comps++;
                    int qh = 0, qt = 0; queue[qt++] = v; seen[v] = 1;
                    while (qh < qt) {
                        int x = queue[qh++];
                        for (int k = 0; k < 8; k++) { int y = x ^ (1 << k); if (inF[y] && !seen[y]) { seen[y] = 1; queue[qt++] = y; } }
                    }
                }
                if (edges != nv - comps) { bad = 1; snprintf(why, sizeof why, "cycle: %d edges, %d vertices, %d components", edges, nv, comps); }
                else if (comps != K) { bad = 1; snprintf(why, sizeof why, "components %d != K %d", comps, K); }
                else if (edges != E0) { bad = 1; snprintf(why, sizeof why, "edges %d != E0 %d", edges, E0); }
                else if (cross > Cmax) { bad = 1; snprintf(why, sizeof why, "cross edges %d > Cmax %d", cross, Cmax); }
            }
        }
        if (bad) { printf("%d FAIL %s\n", lineno, why); nfail++; }
        else { printf("%d OK\n", lineno); nok++; }
    }
    printf("summary: %d lines, %d SAT answers, %d OK, %d FAIL, %d not SAT\n", lineno, nsat, nok, nfail, nother);
    return nfail ? 1 : 0;
}
