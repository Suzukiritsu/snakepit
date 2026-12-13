# Completion problem

## Cubes and sets

- $Q_7$ has vertices $0,\dots,127$; two vertices are adjacent when their binary expansions differ in exactly one bit.
- $Q_8$ has vertices $0,\dots,255$ with the same rule. The vertices $0..127$ form one half, a copy of $Q_7$; the vertices $128..255$ form the other half. Vertex $b$ of the first half and vertex $b+128$ are adjacent: this is a *cross edge*.

## Encoding of a subset of $\{0,\dots,127\}$

A subset is written as 32 hexadecimal digits.
- The first 16 digits are a 64-bit number $H$ and the last 16 digits a 64-bit number $L$, each read as an ordinary hexadecimal number (`strtoull(s, 0, 16)`).
- Vertex $i<64$ belongs to the set when bit $i$ of $L$ is 1; vertex $i\geq64$ belongs to it when bit $i-64$ of $H$ is 1.

## Instance

An instance consists of:
- a set $A\subseteq\{0,\dots,127\}$;
- a set $M\subseteq\{0,\dots,127\}$ (if absent, $M$ is all 128 vertices);
- integers $K$, $E_0$ and $C_{\max}$.

## Question

Is there a set $B\subseteq M$ such that $F=A\cup\{b+128 : b\in B\}\subseteq Q_8$ satisfies all four conditions?
1. The subgraph of $Q_8$ induced by $F$ is a linear forest. Every vertex of $F$ has at most two neighbours in $F$, and this subgraph has no cycle. Induced means that every edge of $Q_8$ between two vertices of $F$ counts, including the cross edges.
2. It has exactly $K$ connected components. An isolated vertex counts as a component.
3. It has exactly $E_0$ edges.
4. The number of cross edges inside $F$, that is the number of $a\in A$ with $a\in B$, is at most $C_{\max}$.

Conditions 1–3 together say that $F$ is a linear forest with $K$ components and $|F|=E_0+K$; so $|B|=E_0+K-|A|$.

Every test input has $A$ inducing a linear forest in $Q_7$. A program should check this and report any input where it fails.

## Input files (`tests/`)

| File | Line format | What is known |
|---|---|---|
| `masked_sat.txt` | `hexA hexM K E0 Cmax` | 1,965 instances. Each was built from a known solution, so every one has an answer SAT. An UNSAT is a bug. |
| `controls.txt` | `hexA K E0 Cmax` | 5 instances, all SAT. |
| `bench_k2.txt` | `hexA K E0 Cmax` | 1,000 instances; answers not given. |
| `bench_k3.txt`, `bench_k4.txt`, `bench_k5.txt` | `hexA K E0 Cmax` | 200 instances each; answers not given. |

## Output

One line per instance, in input order:
- `SAT b1 b2 ...` (the elements of $B$, as numbers $0..127$), or
- `UNSAT`, or
- `LIMIT` (when a node or time limit set by an option is reached),

followed by the time in seconds.

A separate check mode rebuilds $F$ from $A$ and $B$ and verifies conditions 1–4 directly, without using the solver's own data structures.
