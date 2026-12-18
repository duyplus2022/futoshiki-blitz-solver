import os
import sys
from collections import deque

sys.setrecursionlimit(10000)

_cache = {}


def tables(n):
    t = _cache.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(ps)
        units = []
        for r in range(n):
            units.append([r * n + c for c in range(n)])
        for c in range(n):
            units.append([r * n + c for r in range(n)])
        full = (1 << n) - 1
        gt = [0] * (n + 2)
        lt = [0] * (n + 2)
        for v in range(1, n + 1):
            gt[v] = full & (~((1 << v) - 1))
            lt[v] = (1 << (v - 1)) - 1
        t = (peers, units, full, gt, lt)
        _cache[n] = t
    return t


def propagate(dom, n, peers, units, gt, lt, lowers, uppers, queue):
    inq = bytearray(n * n)
    q = deque()
    for x in queue:
        if not inq[x]:
            inq[x] = 1
            q.append(x)
    while True:
        while q:
            x = q.popleft()
            inq[x] = 0
            mx = dom[x]
            if mx == 0:
                return False
            if mx & (mx - 1) == 0:
                for p in peers[x]:
                    mp = dom[p]
                    if mp & mx:
                        mp &= ~mx
                        if mp == 0:
                            return False
                        dom[p] = mp
                        if not inq[p]:
                            inq[p] = 1
                            q.append(p)
            lo_x = (mx & -mx).bit_length()
            hi_x = mx.bit_length()
            gmask = gt[lo_x]
            for y in uppers[x]:
                my = dom[y]
                ny = my & gmask
                if ny != my:
                    if ny == 0:
                        return False
                    dom[y] = ny
                    if not inq[y]:
                        inq[y] = 1
                        q.append(y)
            lmask = lt[hi_x]
            for z in lowers[x]:
                mz = dom[z]
                nz = mz & lmask
                if nz != mz:
                    if nz == 0:
                        return False
                    dom[z] = nz
                    if not inq[z]:
                        inq[z] = 1
                        q.append(z)
        changed = unit_scan(dom, n, units, q, inq)
        if changed < 0:
            return False
        if changed == 0:
            return True


def unit_scan(dom, n, units, q, inq):
    changed = 0
    for unit in units:
        seen_pairs = {}
        for x in unit:
            mx = dom[x]
            if mx.bit_count() == 2:
                if mx in seen_pairs:
                    other = seen_pairs[mx]
                    for y in unit:
                        if y != x and y != other:
                            my = dom[y]
                            ny = my & ~mx
                            if ny != my:
                                if ny == 0:
                                    return -1
                                dom[y] = ny
                                changed = 1
                                if not inq[y]:
                                    inq[y] = 1
                                    q.append(y)
                else:
                    seen_pairs[mx] = x
        for v in range(1, n + 1):
            bit = 1 << (v - 1)
            cnt = 0
            last = -1
            for x in unit:
                if dom[x] & bit:
                    cnt += 1
                    last = x
                    if cnt > 1:
                        break
            if cnt == 0:
                return -1
            if cnt == 1 and dom[last] != bit:
                dom[last] = bit
                changed = 1
                if not inq[last]:
                    inq[last] = 1
                    q.append(last)
    return changed


def search(dom, n, peers, units, gt, lt, lowers, uppers):
    best = -1
    best_pc = 99
    best_deg = -1
    for i, m in enumerate(dom):
        pc = m.bit_count()
        if 1 < pc < best_pc:
            deg = 0
            for p in peers[i]:
                if dom[p] & (dom[p] - 1):
                    deg += 1
            deg += len(lowers[i]) + len(uppers[i])
            if pc < best_pc or deg > best_deg:
                best_pc = pc
                best_deg = deg
                best = i
    if best < 0:
        return dom
    m = dom[best]
    while m:
        bit = m & -m
        m &= m - 1
        nd = dom[:]
        nd[best] = bit
        if propagate(nd, n, peers, units, gt, lt, lowers, uppers, [best]):
            got = search(nd, n, peers, units, gt, lt, lowers, uppers)
            if got is not None:
                return got
    return None


def solve_one(n, givens, pairs):
    peers, units, full, gt, lt = tables(n)
    lowers = [[] for _ in range(n * n)]
    uppers = [[] for _ in range(n * n)]
    for a, b in pairs:
        uppers[a].append(b)
        lowers[b].append(a)
    lo = [1] * (n * n)
    hi = [n] * (n * n)
    indeg = [len(lowers[i]) for i in range(n * n)]
    order = []
    stack = [i for i in range(n * n) if indeg[i] == 0]
    while stack:
        x = stack.pop()
        order.append(x)
        for y in uppers[x]:
            if lo[y] < lo[x] + 1:
                lo[y] = lo[x] + 1
            indeg[y] -= 1
            if indeg[y] == 0:
                stack.append(y)
    for x in reversed(order):
        for z in lowers[x]:
            if hi[z] > hi[x] - 1:
                hi[z] = hi[x] - 1
    dom = [0] * (n * n)
    for i in range(n * n):
        m = full & gt[lo[i] - 1] if lo[i] > 1 else full
        if hi[i] < n:
            m &= lt[hi[i] + 1]
        g = givens[i]
        if g:
            m &= 1 << (g - 1)
        dom[i] = m
    if not propagate(dom, n, peers, units, gt, lt, lowers, uppers, range(n * n)):
        return None
    return search(dom, n, peers, units, gt, lt, lowers, uppers)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    it = iter(map(int, data.split()))
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        givens = [next(it) for _ in range(n * n)]
        pairs = []
        for _ in range(k):
            r1 = next(it)
            c1 = next(it)
            r2 = next(it)
            c2 = next(it)
            pairs.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, pairs)
        if dom is None:
            dom = [1 << ((r + c) % n) for r in range(n) for c in range(n)]
        for r in range(n):
            row = []
            for c in range(n):
                row.append(str(dom[r * n + c].bit_length()))
            out.append(" ".join(row))
    stem = name[:-3]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
