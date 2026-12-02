import os, json, http.client, random
from urllib.parse import urlparse

# ---- board: 32 dark squares, index 0..31, rank-major a1 c1 e1 g1 b2 ...
RC = [(s // 4, 2 * (s % 4) + (s // 4) % 2) for s in range(32)]
# NB[s] = 4 diagonals (adj, land), order (+1,-1),(+1,+1),(-1,-1),(-1,+1)
NB = []
for s in range(32):
    r, c = RC[s]
    ds = []
    for dr, dc in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
        r2, c2 = r + dr, c + dc
        r3, c3 = r + 2 * dr, c + 2 * dc
        if 0 <= r2 < 8 and 0 <= c2 < 8:
            land = r3 * 4 + c3 // 2 if 0 <= r3 < 8 and 0 <= c3 < 8 else None
            ds.append((r2 * 4 + c2 // 2, land))
        else:
            ds.append(None)
    NB.append(ds)

# piece values per square: man 100 + advancement/back-rank/centre, king K
ADV = [0, 3, 7, 13, 21, 31, 44, 60]
KING = 250
VAL = [[0] * 32 for _ in range(5)]
for s in range(32):
    r, c = RC[s]
    cen = 4 if 2 <= c <= 5 and 2 <= r <= 5 else 0
    back = 6 if r == 0 else 0
    VAL[1 + 2][s] = 100 + ADV[r] + cen + back
    VAL[-1 + 2][s] = -(100 + ADV[7 - r] + cen + (6 if r == 7 else 0))
    VAL[2 + 2][s] = KING + (3 if 2 <= c <= 5 and 2 <= r <= 5 else 0)
    VAL[-2 + 2][s] = -(KING + (3 if 2 <= c <= 5 and 2 <= r <= 5 else 0))

# zobrist
_rng = random.Random(20261201)
ZB = [[_rng.getrandbits(64) for _ in range(32)] for _ in range(5)]
ZBside = _rng.getrandbits(64)

N = 0          # nodes searched this move
DEP = 0        # last fully completed depth
BUD = 12000    # fixed node budget per move
TT = {}

class Abort(Exception):
    pass

def caps_from(b, s, p, side, path, taken, out):
    for dl in NB[s]:
        if dl is None:
            continue
        a, l = dl
        if l is not None and b[a] * side < 0 and b[l] == 0:
            q = b[a]
            b[a] = 0; b[s] = 0; b[l] = p
            crown = abs(p) == 1 and ((side > 0 and RC[l][0] == 7) or (side < 0 and RC[l][0] == 0))
            if crown:
                out.append((path + (l,), taken + (a,)))
            else:
                n0 = len(out)
                caps_from(b, l, p, side, path + (l,), taken + (a,), out)
                if len(out) == n0:
                    out.append((path + (l,), taken + (a,)))
            b[l] = 0; b[s] = p; b[a] = q

def captures(b, side):
    out = []
    for s in range(32):
        p = b[s]
        if p * side > 0:
            caps_from(b, s, p, side, (s,), (), out)
    return out

def gen(b, side):
    cp = captures(b, side)
    if cp:
        return cp
    out = []
    for s in range(32):
        p = b[s]
        if p * side > 0:
            ds = NB[s] if abs(p) == 2 else (NB[s][:2] if side > 0 else NB[s][2:])
            for dl in ds:
                if dl is None:
                    continue
                a, l = dl
                if b[a] == 0:
                    out.append(((s, a), ()))
    return out

def do(b, m, side):
    path, taken = m
    s, e = path[0], path[-1]
    p = b[s]
    b[s] = 0
    cap = []
    for a in taken:
        cap.append(b[a]); b[a] = 0
    crown = abs(p) == 1 and ((side > 0 and RC[e][0] == 7) or (side < 0 and RC[e][0] == 0))
    b[e] = p * 2 if crown else p
    return (p, cap, crown)

def undo(b, m, side, st):
    path, taken = m
    s, e = path[0], path[-1]
    p, cap, crown = st
    b[e] = 0
    for a, v in zip(taken, cap):
        b[a] = v
    b[s] = p

def ev(b):
    s = 0
    for i, p in enumerate(b):
        if p:
            s += VAL[p + 2][i]
    return s

def order(ms, b, side, ttmove):
    def key(m):
        path, taken = m
        v = 0
        if taken:
            v += 1000 + sum(100 if abs(b[a]) == 1 else 250 for a in taken)
        e = path[-1]
        if abs(b[path[0]]) == 1 and ((side > 0 and RC[e][0] == 7) or (side < 0 and RC[e][0] == 0)):
            v += 500
        if ttmove is not None and m == ttmove:
            v += 10000
        return -v
    return sorted(ms, key=key)

def has_move(b, side):
    for s in range(32):
        p = b[s]
        if p * side > 0:
            ds = NB[s] if abs(p) == 2 else (NB[s][:2] if side > 0 else NB[s][2:])
            for dl in ds:
                if dl is not None and b[dl[0]] == 0:
                    return True
    return False

def qs(b, side, al, be, ply):
    global N
    N += 1
    if N > BUD:
        raise Abort
    cp = captures(b, side)
    if not cp:
        # no capture to make: quiet leaf; stand pat (or lost if no move)
        if not has_move(b, side):
            return -100000 + ply
        return side * ev(b)
    for m in order(cp, b, side, None):
        st = do(b, m, side)
        v = -qs(b, -side, -be, -al, ply + 1)
        undo(b, m, side, st)
        if v > al:
            al = v
            if al >= be:
                break
    return al

def ab(b, side, d, al, be, ply):
    global N
    N += 1
    if N > BUD:
        raise Abort
    key = (tuple(b), side)
    ent = TT.get(key)
    ttmove = ent[3] if ent else None
    if ent and ent[0] >= d:
        v, fl = ent[1], ent[2]
        if fl == 0:
            return v
        if fl == 1 and v >= be:
            return v
        if fl == 2 and v <= al:
            return v
    ms = gen(b, side)
    if not ms:
        return -100000 + ply
    if d <= 0:
        return qs(b, side, al, be, ply)
    ms = order(ms, b, side, ttmove)
    best = -1000000
    bestm = ms[0]
    a0 = al
    for m in ms:
        st = do(b, m, side)
        v = -ab(b, -side, d - 1, -be, -al, ply + 1)
        undo(b, m, side, st)
        if v > best:
            best = v; bestm = m
        if best > al:
            al = best
        if al >= be:
            break
    fl = 1 if al >= be else (0 if best > a0 else 2)
    TT[key] = (d, best, fl, bestm)
    return best

def bestmove(b, side):
    global N, DEP
    ms = gen(b, side)
    if len(ms) == 1:
        return ms[0]
    best = ms[0]
    N = 0
    for d in range(1, 13):
        try:
            scored = []
            al = -1000000
            for m in order(ms, b, side, None):
                st = do(b, m, side)
                v = -ab(b, -side, d - 1, -1000000, -al, 1)
                undo(b, m, side, st)
                scored.append((v, m))
                if v > al:
                    al = v
            scored.sort(key=lambda t: -t[0])
            best = scored[0][1]
            ms = [m for _, m in scored]
            DEP = d
        except Abort:
            break
    return best

# ---- driver ----
def sqname(s):
    r, c = RC[s]
    return chr(97 + c) + str(r + 1)

def parse(pos):
    mp = {'.': 0, 'b': 1, 'B': 2, 'w': -1, 'W': -2}
    return [mp[ch] for ch in pos[:32]]

def post(c, p, o):
    c.request('POST', p, json.dumps(o), {'Content-Type': 'application/json'})
    r = c.getresponse()
    d = r.read()
    return json.loads(d)

def main():
    u = urlparse(os.environ['MAKEFUN_ENV_URL'])
    c = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=9)
    while True:
        g = post(c, '/game', {})
        if g.get('status') == 'done':
            break
        while g.get('status') == 'your_move':
            pos = g['position']
            side = 1 if pos.split()[1] == 'b' else -1
            b = parse(pos)
            m = bestmove(b, side)
            ms = ''.join(sqname(s) for s in m[0])
            legal = g.get('legal_moves') or []
            if legal and ms not in legal:
                ms = legal[0]
            try:
                g = post(c, '/move', {'game': g['game'], 'move': ms})
            except Exception:
                g = post(c, '/game', {})

if __name__ == '__main__':
    main()
