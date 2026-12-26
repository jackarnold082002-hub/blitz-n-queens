#!/usr/bin/env python3
"""N-Queens Blitz: exact count avoiding forbidden squares.
Bitboard recursion with a per-row forbidden mask."""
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

def count_queens(n, forbidden):
    """forbidden: list of per-row bitmasks."""
    full = (1 << n) - 1
    count = 0
    # iterative stack: (row, cols, diag_down_left, diag_down_right)
    stack = [(0, 0, 0, 0)]
    while stack:
        row, cols, d1, d2 = stack.pop()
        if row == n:
            count += 1
            continue
        avail = full & ~(cols | d1 | d2 | forbidden[row])
        while avail:
            lsb = avail & -avail
            stack.append((row + 1, cols | lsb, (d1 | lsb) << 1 & full, (d2 | lsb) >> 1))
            avail ^= lsb
    return count

def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ''
    n = nums[0]
    k = nums[1] if len(nums) > 1 else 0
    forbidden = [0]*n
    p = 2
    for _ in range(k):
        r = nums[p]; c = nums[p+1]; p += 2
        if 0 <= r < n and 0 <= c < n:
            forbidden[r] |= (1 << c)
    return str(count_queens(n, forbidden)) + '\n'

def main():
    data, out_path = _read_input()
    _emit(solve(data), out_path)

if __name__ == '__main__':
    main()
