#!/usr/bin/env python3
"""N-Queens Blitz: exact count avoiding forbidden squares.

Bit-parallel backtracking over integer bitmasks (columns and both
diagonals), one row at a time, with a per-row forbidden mask.

Determinism: the answer is a single integer count; the search uses
only integer bit operations, extracts bits lowest-first, and iterates
rows/columns in fixed order. No sets, dicts, randomness or floats are
involved, and the input glob is sorted, so two runs under any
PYTHONHASHSEED produce byte-identical output.

Symmetry (exact, not approximate):
  Left-right mirror symmetry is used only when it is a bijection on
  the counted placements:
    * no forbidden squares at all, or
    * the forbidden set is itself mirror-symmetric, i.e. for every
      row the mirrored forbidden mask equals the original mask.
  Then placements whose first-row queen sits in column c and in
  column n-1-c are in mirror bijection, so the left half of the first
  row is counted and doubled, and (for odd n) the middle column is
  counted once. If the forbidden set is not mirror-symmetric, the
  plain full search is used -- symmetry is never assumed.
  Mirror-image placements still count separately: doubling counts
  both members of each mirror pair.
"""
import sys, os, glob


def _read_input():
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            return f.read(), None
    ins = sorted(glob.glob('/input/*.in'))
    if len(ins) == 1:
        path = ins[0]
        with open(path, 'r') as f:
            data = f.read()
        stem = os.path.splitext(os.path.basename(path))[0]
        return data, '/output/' + stem + '.out'
    return sys.stdin.read(), None


def _emit(text, out_path):
    if out_path is not None:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


def _mirror_mask(mask, n):
    """Bit-reverse the low n bits of mask."""
    out = 0
    for i in range(n):
        if mask & (1 << i):
            out |= 1 << (n - 1 - i)
    return out


def count_queens(n, forbidden):
    """forbidden: list of per-row bitmasks (bit c set = (row, c) banned)."""
    if n == 0:
        return 1
    full = (1 << n) - 1
    last = n - 1

    def rec(row, cols, d1, d2):
        # d1/d2 are the diagonal attack masks for this row.
        if row == last:
            # One row left: every available square completes a placement.
            return (full & ~(cols | d1 | d2 | forbidden[row])).bit_count()
        total = 0
        avail = full & ~(cols | d1 | d2 | forbidden[row])
        while avail:
            lsb = avail & -avail
            avail ^= lsb
            total += rec(row + 1, cols | lsb,
                         ((d1 | lsb) << 1) & full, (d2 | lsb) >> 1)
        return total

    symmetric = True
    for r in range(n):
        if _mirror_mask(forbidden[r], n) != forbidden[r]:
            symmetric = False
            break

    if not symmetric:
        return rec(0, 0, 0, 0)

    # First-row symmetry halving (valid by the mirror bijection above).
    total = 0
    half = n // 2
    forb0 = forbidden[0]
    for c in range(half):
        lsb = 1 << c
        if forb0 & lsb:
            continue
        total += 2 * rec(1, lsb, (lsb << 1) & full, lsb >> 1) if n > 1 else 2
    if n % 2 == 1:
        lsb = 1 << half
        if not (forb0 & lsb):
            total += rec(1, lsb, (lsb << 1) & full, lsb >> 1) if n > 1 else 1
    return total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ''
    n = nums[0]
    k = nums[1] if len(nums) > 1 else 0
    forbidden = [0] * n
    p = 2
    for _ in range(k):
        if p + 1 >= len(nums):
            break
        r = nums[p]
        c = nums[p + 1]
        p += 2
        if 0 <= r < n and 0 <= c < n:
            forbidden[r] |= (1 << c)
    return str(count_queens(n, forbidden)) + '\n'


def main():
    data, out_path = _read_input()
    _emit(solve(data), out_path)


if __name__ == '__main__':
    main()
