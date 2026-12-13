import os

# Translate tables for the bit-parallel phase: '1' marks an open cell in
# OPEN_TAB and a wall-or-visited cell in MARK_TAB.
OPEN_TAB = bytes(49 if i != 35 else 48 for i in range(256))
MARK_TAB = bytes(49 if i == 35 else 48 for i in range(256))


def solve_maze(rows, R, C):
    """Shortest S->E distance in one maze, or -1.

    Layer-by-layer BFS over the grid flattened with a wall border (so the
    four neighbours of a cell are p-1, p+1, p-W, p+W with no bounds
    checks). Visited cells are overwritten with '#' in a bytearray copy.
    When a frontier grows wide, the search switches to bit-parallel BFS:
    the whole grid becomes one big int and a layer expands with four
    shifts, which beats per-cell work on open maps; narrow-corridor
    mazes (serpentines, perfect mazes) never trigger the switch.
    """
    W = C + 2
    grid = b"#" * W + b"".join(b"#" + r + b"#" for r in rows) + b"#" * W
    s = grid.find(b"S")
    e = grid.find(b"E")
    g = bytearray(grid)
    g[s] = 35
    frontier = [s]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for p in frontier:
            q = p - 1
            if g[q] != 35:
                if q == e:
                    return dist
                g[q] = 35
                append(q)
            q = p + 1
            if g[q] != 35:
                if q == e:
                    return dist
                g[q] = 35
                append(q)
            q = p - W
            if g[q] != 35:
                if q == e:
                    return dist
                g[q] = 35
                append(q)
            q = p + W
            if g[q] != 35:
                if q == e:
                    return dist
                g[q] = 35
                append(q)
        frontier = nxt
        if len(frontier) > 64:
            open_mask = int(grid.translate(OPEN_TAB)[::-1], 2)
            visited = int(bytes(g).translate(MARK_TAB)[::-1], 2) & open_mask
            fbits = 0
            for p in frontier:
                fbits |= 1 << p
            ebit = 1 << e
            while fbits:
                dist += 1
                fbits = (
                    (fbits << 1) | (fbits >> 1) | (fbits << W) | (fbits >> W)
                ) & open_mask & ~visited
                if fbits & ebit:
                    return dist
                visited |= fbits
            return -1
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        tokens = fh.read().split()
    it = iter(tokens)
    t = int(next(it))
    out = []
    for _ in range(t):
        R = int(next(it))
        C = int(next(it))
        rows = [next(it) for _ in range(R)]
        out.append(str(solve_maze(rows, R, C)))
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(out_dir + "/" + out_name, "w") as fh:
        fh.write("\n".join(out) + "\n")


main()
