"""64-Maze Blitz: fastest Python solver.

Reads the batch of mazes from the single file in /input and writes one
answer per maze (fewest 4-directional steps from S to E, or -1) to the
matching file in /output.  If /input is absent or empty (the listing's
free-sample check), it falls back to stdin/stdout.

Algorithm
---------
Each maze is first searched with a bidirectional breadth-first search
whose frontier and visited sets are Python big integers used as bitsets:
one bit per cell, stride C+1 so the newline of each input row becomes a
padding wall bit.  Expanding a whole BFS layer is then a handful of
big-int shifts/ORs/ANDs executed in C, which is very fast when the
frontier is wide (open grids, rooms, caves, random walls) and also
detects a walled-in pocket quickly, because the trapped side's frontier
empties after a few layers.  The first contact between the two searches
gives the exact distance la+lb: a contact cell cannot have been reached
by the other side earlier than its current layer, or that side would
already have claimed (and reported) the expanding side's frontier cell.

Bitset layers cost the same however narrow the frontier is, so after 12
rounds a maze whose frontiers are still tiny while many open cells
remain (serpentine/spiral corridors, perfect mazes) is restarted with a
flat-array cell BFS, which is cheaper per step there: a unidirectional
search with a single-cell corridor walk when both frontiers are tiny,
otherwise a bidirectional search expanding the smaller frontier.
"""

import os
import sys

# '#' (35) and '\n' (10) -> '0', everything else -> '1': translating a
# maze segment (rows including their newlines) yields its open-cell
# bitstring directly, newline padding included.
_BIT = bytes(48 if i in (35, 10) else 49 for i in range(256))

# Cell encoding for the bidirectional flat-array search:
# '.' -> 0 (open), 'S' -> 1, 'E' -> 2, '#' -> 3 (wall).
_CELL = bytearray(range(256))
_CELL[46] = 0
_CELL[83] = 1
_CELL[69] = 2
_CELL[35] = 3
_CELL = bytes(_CELL)


def _cell_uni(R, C, seg):
    """Unidirectional BFS on a flat padded bytearray.

    Visited cells are overwritten with '#' so one comparison per
    neighbour suffices.  A frontier of a single cell (a corridor) is
    walked in place without allocating a new frontier list per step.
    """
    W = C + 1
    g = bytearray(b"#" * W)
    g += seg.replace(b"\n", b"#")
    g += b"#" * W
    s = g.find(83)
    e = g.find(69)
    g[s] = 35
    frontier = [s]
    d = 0
    while frontier:
        if len(frontier) == 1:
            p = frontier[0]
            while True:
                d += 1
                a = b = c = -1
                x = p - 1
                if g[x] != 35:
                    if x == e:
                        return d
                    g[x] = 35
                    a = x
                x = p + 1
                if g[x] != 35:
                    if x == e:
                        return d
                    g[x] = 35
                    if a < 0:
                        a = x
                    else:
                        b = x
                x = p - W
                if g[x] != 35:
                    if x == e:
                        return d
                    g[x] = 35
                    if a < 0:
                        a = x
                    elif b < 0:
                        b = x
                    else:
                        c = x
                x = p + W
                if g[x] != 35:
                    if x == e:
                        return d
                    g[x] = 35
                    if a < 0:
                        a = x
                    elif b < 0:
                        b = x
                    elif c < 0:
                        c = x
                    else:
                        frontier = [a, b, c, x]
                        break
                if a < 0:
                    return -1
                if b < 0:
                    p = a
                    continue
                frontier = [a, b] if c < 0 else [a, b, c]
                break
            continue
        d += 1
        nxt = []
        ap = nxt.append
        for p in frontier:
            x = p - 1
            if g[x] != 35:
                if x == e:
                    return d
                g[x] = 35
                ap(x)
            x = p + 1
            if g[x] != 35:
                if x == e:
                    return d
                g[x] = 35
                ap(x)
            x = p - W
            if g[x] != 35:
                if x == e:
                    return d
                g[x] = 35
                ap(x)
            x = p + W
            if g[x] != 35:
                if x == e:
                    return d
                g[x] = 35
                ap(x)
        frontier = nxt
    return -1


def _cell_bi(R, C, seg):
    """Bidirectional BFS on a flat padded bytearray, smaller frontier
    first.  First contact gives the exact distance la+lb (see module
    docstring), so no per-cell distance array is needed."""
    W = C + 1
    g = bytearray((b"#" * W + seg.replace(b"\n", b"#") + b"#" * W).translate(_CELL))
    fa = [g.find(1)]
    fb = [g.find(2)]
    la = lb = 0
    while fa and fb:
        if len(fa) <= len(fb):
            la += 1
            nxt = []
            ap = nxt.append
            for p in fa:
                x = p - 1
                v = g[x]
                if not v:
                    g[x] = 1
                    ap(x)
                elif v == 2:
                    return la + lb
                x = p + 1
                v = g[x]
                if not v:
                    g[x] = 1
                    ap(x)
                elif v == 2:
                    return la + lb
                x = p - W
                v = g[x]
                if not v:
                    g[x] = 1
                    ap(x)
                elif v == 2:
                    return la + lb
                x = p + W
                v = g[x]
                if not v:
                    g[x] = 1
                    ap(x)
                elif v == 2:
                    return la + lb
            fa = nxt
        else:
            lb += 1
            nxt = []
            ap = nxt.append
            for p in fb:
                x = p - 1
                v = g[x]
                if not v:
                    g[x] = 2
                    ap(x)
                elif v == 1:
                    return la + lb
                x = p + 1
                v = g[x]
                if not v:
                    g[x] = 2
                    ap(x)
                elif v == 1:
                    return la + lb
                x = p - W
                v = g[x]
                if not v:
                    g[x] = 2
                    ap(x)
                elif v == 1:
                    return la + lb
                x = p + W
                v = g[x]
                if not v:
                    g[x] = 2
                    ap(x)
                elif v == 1:
                    return la + lb
            fb = nxt
    return -1


def solve(data):
    i = data.find(10)
    t = int(data[:i])
    i += 1
    out = []
    for _ in range(t):
        j = data.find(10, i)
        sp = data.find(32, i)
        R = int(data[i:sp])
        C = int(data[sp + 1:j])
        i = j + 1
        n = R * (C + 1)
        seg = data[i:i + n]
        i += n
        W = C + 1
        open_mask = int(seg.translate(_BIT)[::-1], 2)
        sb = 1 << seg.find(83)
        eb = 1 << seg.find(69)
        ua = open_mask ^ sb  # open cells not yet reached from S
        ub = open_mask ^ eb  # open cells not yet reached from E
        fa, fb = sb, eb
        la = lb = 0
        ans = None
        # Probe phase: 12 alternating bitset rounds.
        for _ in range(12):
            la += 1
            fa = ((fa << 1) | (fa >> 1) | (fa << W) | (fa >> W)) & ua
            if fa & ub != fa:
                ans = la + lb
                break
            ua ^= fa
            if not fa:
                ans = -1
                break
            lb += 1
            fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & ub
            if fb & ua != fb:
                ans = la + lb
                break
            ub ^= fb
            if not fb:
                ans = -1
                break
        if ans is None:
            pa = fa.bit_count()
            pb = fb.bit_count()
            rem = ua.bit_count()
            if rem >= 1200 and rem * 20 <= 13 * R * C and (
                (pa <= 2 and pb <= 2) or (rem >= 4000 and (pa == 1 or pb == 1))
            ):
                # Narrow-frontier maze with a long search ahead: the
                # flat-array cell BFS is cheaper per step than bitset
                # layers here.
                ans = _cell_uni(R, C, seg) if pa <= 2 and pb <= 2 else _cell_bi(R, C, seg)
            else:
                while True:
                    la += 1
                    fa = ((fa << 1) | (fa >> 1) | (fa << W) | (fa >> W)) & ua
                    if fa & ub != fa:
                        ans = la + lb
                        break
                    ua ^= fa
                    if not fa:
                        ans = -1
                        break
                    lb += 1
                    fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & ub
                    if fb & ua != fb:
                        ans = la + lb
                        break
                    ub ^= fb
                    if not fb:
                        ans = -1
                        break
        out.append(str(ans))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    name = names[0]
    with open("/input/" + name, "rb") as f:
        result = solve(f.read())
    out_path = "/output/" + name[:-3] + ".out"
    try:
        with open(out_path, "w") as f:
            f.write(result)
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as f:
            f.write(result)


if __name__ == "__main__":
    main()
