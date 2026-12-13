# Enumeration problem

## Cube and snakepits

- $Q_7$ has vertices $0,\dots,127$. Two vertices are adjacent when their binary expansions differ in exactly one bit.
- A **snakepit** is a set $S$ of vertices whose induced subgraph is a linear forest: every vertex of $S$ has at most two neighbours in $S$, and there is no cycle.
- $v(S)=|S|$ is the number of vertices, and $k(S)$ is the number of connected components, an isolated vertex counting as one.
- The automorphism group $\operatorname{Aut}(Q_7)$ has $2^7\cdot7!=645{,}120$ elements. Each is a permutation of the 7 bit positions followed by XOR with a fixed 7-bit vector.

The same definitions hold in $Q_6$ (vertices $0..63$; $2^6\cdot6!=46{,}080$ automorphisms).

## Encoding

- A subset of $\{0,\dots,127\}$ is written as 32 hexadecimal digits. The first 16 digits are a 64-bit number $H$ and the last 16 digits a number $L$. Vertex $i<64$ is in the set when bit $i$ of $L$ is 1; vertex $i\geq64$ is in it when bit $i-64$ of $H$ is 1.
- A subset of $\{0,\dots,63\}$ is written as 16 hexadecimal digits: vertex $i$ is in the set when bit $i$ of the number is 1.

## Canonical form

The canonical form of a set is the image under all automorphisms whose encoding, read as a 128-bit number $H\cdot2^{64}+L$ (for $Q_6$: the 64-bit number), is smallest. Two sets are equivalent exactly when their canonical forms are equal.

## Tasks

1. **canon.** Read lines `hex ...` and write `canonhex v k` for each. It must work for $Q_7$ (32 digits) and $Q_6$ (16 digits).
2. **enum6 VMIN KMAX.** Output the canonical forms of all $\operatorname{Aut}(Q_6)$-classes of snakepits $S$ in $Q_6$ with $v(S)\geq$ VMIN and $k(S)\leq$ KMAX, together with the number of classes per $(v,k)$.
3. **enum7 VMIN KMIN KMAX.** The same in $Q_7$: all $\operatorname{Aut}(Q_7)$-classes of snakepits $A$ with $v(A)\geq$ VMIN and KMIN $\leq k(A)\leq$ KMAX, with the number of classes per $(v,k)$.

## Scale

- enum7 54 4 11 has on the order of $10^8$ classes. It will run on a cluster, split into independent pieces whose union is the whole answer; the program must be able to do such a split.
- Locally it will be compared on smaller targets, for example enum7 57 4 11 and enum7 56 4 11, and enum6 27 14.
