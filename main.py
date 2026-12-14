import sys
sys.setrecursionlimit(10000)

def max_clique(k, adj):
    # greedy seeds (degree order + rotations) for lower bound
    order = sorted(range(k), key=lambda v: -adj[v].bit_count())
    best = 0
    full = (1 << k) - 1
    for s in range(8 if k > 24 else 1):
        cand = full; size = 0
        seq = order[s:] + order[:s] if s else order
        for v in seq:
            if cand >> v & 1:
                size += 1; cand &= adj[v]
                if not cand: break
        if size > best: best = size
    def expand(p, depth):
        nonlocal best
        # greedy coloring of p (bitmask classes), ascending color
        ps = []; cs = []; remaining = p; col = 0
        while remaining:
            col += 1; cmask = 0; nxt = []
            for v in remaining:
                if not adj[v] & cmask:
                    cmask |= 1 << v; ps.append(v); cs.append(col)
                else:
                    nxt.append(v)
            remaining = nxt
        for i in range(len(ps) - 1, -1, -1):
            if depth + cs[i] <= best:
                return
            v = ps[i]; av = adj[v]
            new_p = [u for u in ps[:i] if av >> u & 1]
            if new_p:
                expand(new_p, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
    expand(order, 0)
    return best

def vc_bb(k, adj):
    # greedy upper bound
    a = (1 << k) - 1; ub = 0
    while True:
        bv = -1; bd = 0; m = a
        while m:
            b = m & -m; v = b.bit_length() - 1; m ^= b
            d = (adj[v] & a).bit_count()
            if d > bd: bd = d; bv = v
        if not bd: break
        ub += 1; a &= ~(1 << bv)
    best = [ub]
    def rec(alive, taken):
        # leaf / isolated reductions
        while True:
            progress = False; m = alive
            while m:
                b = m & -m; v = b.bit_length() - 1; m ^= b
                if not alive & b: continue
                nb = adj[v] & alive
                if not nb:
                    alive ^= b; progress = True
                elif not nb & (nb - 1):
                    taken += 1; alive &= ~nb
                    if alive & b: alive ^= b
                    progress = True
            if not progress: break
        if taken >= best[0]: return
        if not alive:
            best[0] = taken; return
        # maximal-matching lower bound + max-degree vertex in one scan
        used = 0; lb = 0; bv = -1; bd = -1; m = alive
        while m:
            b = m & -m; v = b.bit_length() - 1; m ^= b
            d = (adj[v] & alive).bit_count()
            if d > bd: bd = d; bv = v
            if not used & b:
                nb = adj[v] & alive & ~used
                if nb:
                    lb += 1; used |= b | (nb & -nb)
        if taken + lb >= best[0]: return
        rec(alive & ~(1 << bv), taken + 1)
        rec(alive & ~adj[bv] & ~(1 << bv), taken + bd)
    rec((1 << k) - 1, 0)
    return best[0]

def comp_mvc(k, adj, edges):
    if k <= 2:
        return 1 if edges else 0
    # sparse original -> direct VC branching; else complement MCQ
    if edges * 25 < k * (k - 1) * 3:  # density < 0.12
        return vc_bb(k, adj)
    full = (1 << k) - 1
    return k - max_clique(k, [full & ~adj[i] & ~(1 << i) for i in range(k)])

def solve_one(n, adj):
    alive = (1 << n) - 1; cover = 0
    while True:
        progress = False; m = alive
        while m:
            b = m & -m; v = b.bit_length() - 1; m ^= b
            if not alive & b: continue
            nb = adj[v] & alive
            if not nb:
                alive ^= b; progress = True
            elif not nb & (nb - 1):
                cover += 1; alive &= ~nb
                if alive & b: alive ^= b
                progress = True
        if not progress: break
    if not alive:
        return cover
    # fast path: single component = all alive, no remap if alive is contiguous low bits
    rest = alive
    while rest:
        comp = 0; stack = rest & -rest
        while stack:
            b = stack & -stack; stack ^= b
            if comp & b: continue
            comp |= b
            stack |= adj[b.bit_length() - 1] & rest & ~comp
        rest &= ~comp
        if comp == alive and alive == (1 << n) - 1:
            edges = sum(x.bit_count() for x in adj) // 2
            return cover + comp_mvc(n, adj, edges)
        verts = []; c = comp
        while c:
            b = c & -c; verts.append(b.bit_length() - 1); c ^= b
        k = len(verts)
        if k == 1: continue
        idx = {v: i for i, v in enumerate(verts)}
        cadj = [0] * k; edges = 0
        for i, v in enumerate(verts):
            nb = adj[v] & comp; mask = 0
            while nb:
                b = nb & -nb; mask |= 1 << idx[b.bit_length() - 1]; nb ^= b
            cadj[i] = mask; edges += mask.bit_count()
        cover += comp_mvc(k, cadj, edges // 2)
    return cover

def run(data):
    ints = list(map(int, data.split()))
    if not ints: return b''
    t = ints[0]; pos = 1; out = []
    for _ in range(t):
        if pos + 1 >= len(ints): break
        n = ints[pos]; m = ints[pos + 1]; pos += 2
        adj = [0] * n
        for _ in range(m):
            if pos + 1 >= len(ints): break
            u = ints[pos]; v = ints[pos + 1]; pos += 2
            if u != v and 0 <= u < n and 0 <= v < n:
                adj[u] |= 1 << v; adj[v] |= 1 << u
        out.append(str(solve_one(n, adj)))
    return ('\n'.join(out) + '\n').encode() if out else b''

def main():
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.buffer.write(run(data)); return
    # file mode fallback per brief (/input/<id>.in -> /output/<id>.out)
    try:
        import os
        names = sorted(os.listdir('/input'))
    except Exception:
        return
    import os
    os.makedirs('/output', exist_ok=True)
    for name in names:
        if name.endswith('.in'):
            with open('/input/' + name, 'rb') as f: d = f.read()
            with open('/output/' + name[:-3] + '.out', 'wb') as f: f.write(run(d))

if __name__ == '__main__':
    main()
