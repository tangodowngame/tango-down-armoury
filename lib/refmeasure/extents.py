import numpy as np


def bounds(mask):
    cols = np.flatnonzero(mask.any(axis=0))
    rows = np.flatnonzero(mask.any(axis=1))
    if not len(cols):
        return None
    return {"first_col": int(cols[0]), "last_col": int(cols[-1]),
            "top_row": int(rows[0]), "bottom_row": int(rows[-1])}


def runs(line):
    d = np.diff(np.concatenate(([0], line.astype(np.int8), [0])))
    starts = np.flatnonzero(d == 1)
    ends = np.flatnonzero(d == -1) - 1
    return [[int(s), int(e)] for s, e in zip(starts, ends)]


def stations(lo, hi, step):
    step = max(1, int(step))
    return range(-(-lo // step) * step, hi + 1, step)


def columns(mask, step, b=None):
    b = b or bounds(mask)
    if b is None:
        return []
    out = []
    for c in stations(b["first_col"], b["last_col"], step):
        r = runs(mask[:, c])
        out.append({"col": c, "top": r[0][0] if r else None,
                    "bottom": r[-1][1] if r else None, "runs": r})
    return out


def rows(mask, step, b=None):
    b = b or bounds(mask)
    if b is None:
        return []
    out = []
    for r in stations(b["top_row"], b["bottom_row"], step):
        idx = np.flatnonzero(mask[r])
        out.append({"row": r, "left": int(idx[0]) if len(idx) else None,
                    "right": int(idx[-1]) if len(idx) else None})
    return out


def row_edges(mask):
    return [r for r in rows(mask, 1) if r["left"] is not None]


def profile(mask, step):
    b = bounds(mask)
    return {"pixels": int(mask.sum()), "bounds": b,
            "columns": columns(mask, step, b), "rows": rows(mask, step, b)}


def column(report, col):
    for c in report["columns"]:
        if c["col"] == col:
            return c
    return None


def row(entries, r):
    for e in entries:
        if e["row"] == r:
            return e
    return None
