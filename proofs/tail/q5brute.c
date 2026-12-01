/* Exhaustive L(5,k): every snakepit of Q5 is S0 x {0} u S1 x {1} with S0, S1 snakepits of Q4
   (an induced subgraph of a linear forest is a linear forest). Enumerate all Q4 snakepits,
   then all ordered pairs, and check the combined set directly. */
#include <stdio.h>
#include <string.h>
typedef struct { int mask, low, e, c; signed char comp[16]; } SP;
static SP sp[20000]; static int nsp = 0;
static int find(int *p, int x) { while (p[x] != x) x = p[x] = p[p[x]]; return x; }
int main(void) {
  for (int m = 0; m < (1 << 16); m++) {
    int par[16], deg[16] = {0}, e = 0, bad = 0;
    for (int v = 0; v < 16; v++) par[v] = v;
    for (int v = 0; v < 16 && !bad; v++) if (m >> v & 1)
      for (int i = 0; i < 4; i++) { int w = v ^ (1 << i); if (m >> w & 1) { deg[v]++;
        if (v < w) { e++; int a = find(par, v), b = find(par, w); if (a == b) bad = 1; else par[a] = b; } } }
    for (int v = 0; v < 16; v++) if ((m >> v & 1) && deg[v] > 2) bad = 1;
    if (bad) continue;
    SP *s = &sp[nsp++]; s->mask = m; s->e = e; s->low = 0; s->c = 0; memset(s->comp, -1, 16);
    for (int v = 0; v < 16; v++) if (m >> v & 1) { if (deg[v] <= 1) s->low |= 1 << v; }
    int id[16]; for (int v = 0; v < 16; v++) id[v] = -1;
    for (int v = 0; v < 16; v++) if (m >> v & 1) { int r = find(par, v); if (id[r] < 0) id[r] = s->c++; s->comp[v] = id[r]; }
  }
  printf("Q4 snakepits: %d\n", nsp);
  int best[40]; for (int k = 0; k < 40; k++) best[k] = -1;
  int maxsize = 0; long long count = 0;
  for (int a = 0; a < nsp; a++) for (int b = 0; b < nsp; b++) {
    SP *x = &sp[a], *y = &sp[b];
    int I = x->mask & y->mask;
    if (I & ~(x->low & y->low)) continue;          /* a vertex would get degree 3 */
    int p[32]; for (int t = 0; t < x->c + y->c; t++) p[t] = t;
    int cyc = 0, ni = 0;
    for (int v = 0; v < 16 && !cyc; v++) if (I >> v & 1) {
      ni++; int r1 = find(p, x->comp[v]), r2 = find(p, x->c + y->comp[v]);
      if (r1 == r2) cyc = 1; else p[r1] = r2; }
    if (cyc) continue;
    count++;
    int k = x->c + y->c - ni, e = x->e + y->e + ni;
    int size = __builtin_popcount(x->mask) + __builtin_popcount(y->mask);
    if (size > maxsize) maxsize = size;
    if (e > best[k]) best[k] = e;
  }
  printf("Q5 snakepits: %lld, largest has %d vertices\n", count, maxsize);
  for (int k = 1; k <= 16; k++) printf("L(5,%d) = %d\n", k, best[k]);
  return 0;
}
