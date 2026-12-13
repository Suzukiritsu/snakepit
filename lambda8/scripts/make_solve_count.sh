#!/bin/bash
# Build solve_count from ../fab/solve.c: the R7 stamp becomes 64-bit and the number of R7 calls is printed to
# stderr at exit ("r7calls N"). Everything else, stdout included, is unchanged.
#   make_solve_count.sh [SRC] [OUT]
set -e -o pipefail
SRC=${1:-../fab/solve.c}; OUT=${2:-solve_count}
L=$(grep -n '^    return 0;$' "$SRC" | tail -1 | cut -d: -f1)
sed -e 's/^static int stampv, stamp\[256\], cidx\[256\];$/static long long stampv, stamp[256]; static int cidx[256];/' \
    -e "${L}s/^    return 0;\$/    fprintf(stderr, \"r7calls %lld\\\\n\", stampv); return 0;/" "$SRC" > "$OUT.c"
[ "$(diff "$SRC" "$OUT.c" | grep -c '^>')" = 2 ] || { echo "patch did not apply" >&2; exit 1; }
${CC:-cc} -O2 -o "$OUT" "$OUT.c"
