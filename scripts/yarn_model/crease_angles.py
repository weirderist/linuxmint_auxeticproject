#!/usr/bin/env python3
"""Crease opening in a stretch test (2026-12-12, REPORT_NOTES 6.12: do the folds open, and which ones?). A plane is fitted to the points of each stitch cell
(material grid: wale pitch W along x, course pitch C along y, from material_coords.csv); the dihedral angle between neighbouring cells (angle between their
normals) is compared at step 0 and at a later grip, for creases ACROSS the pull (neighbours along it) and ALONG the pull (neighbours across it), separately
at knit / purl boundaries (where the stitch matrix changes) and inside same-type regions. Measured, nothing fitted.
Usage: python crease_angles.py <stretch folder> <source fold folder with meta.json> <grip, e.g. 1.600>"""
import json, os, sys
import numpy as np

def cell_normals(P, Pb, W, C, shape, ok, min_pts=8):
    """(courses, wales, 3) unit normals (z >= 0) of the points of each stitch cell; NaN where a cell has fewer than min_pts points."""
    nc, nw = shape; iw = np.floor(Pb[:, 0]/W).astype(int); ic = np.floor((Pb[:, 1] + 0.5*C)/C).astype(int); N = np.full((nc, nw, 3), np.nan)
    for c in range(nc):
        for w in range(nw):
            k = ok & (ic == c) & (iw == w)
            if k.sum() < min_pts: continue
            n = np.linalg.svd(P[k] - P[k].mean(0), full_matrices=False)[2][-1]; N[c, w] = n if n[2] >= 0 else -n
    return N

def dihedral(N, M, axis):
    """Angles (deg) between neighbouring cells along 'x' (wale neighbours) or 'y' (course neighbours), and whether the pair is a knit / purl boundary."""
    a, b = (N[:, :-1], N[:, 1:]) if axis == 'x' else (N[:-1], N[1:])
    return np.degrees(np.arccos(np.clip((a*b).sum(-1), -1, 1))), ((M[:, :-1] != M[:, 1:]) if axis == 'x' else (M[:-1] != M[1:]))

def crease_table(f, src, grip):
    m = json.load(open(os.path.join(src, 'meta.json'))); W, C = m['W'], m['C']
    M = np.tile(np.array(m['matrix']), (m.get('tiles', 1), m.get('tiles', 1)))[:m.get('courses', 10**9), :m.get('stitches_per_course', 10**9)]          # the built piece is the matrix tiled (2026-12-13 fix: tiled builds were read as one repeat)
    Pb = np.loadtxt(os.path.join(f, 'material_coords.csv'), delimiter=',', skiprows=1)[:, 1:4]; ok = np.isfinite(Pb).all(1)
    rd = lambda g: np.loadtxt(os.path.join(f, 'axis_grip%s.csv' % g), delimiter=',', skiprows=1)[:, 1:4]
    N0, N1 = (cell_normals(rd(g), Pb, W, C, M.shape, ok) for g in ('0.000', grip))
    pull = 'x' if json.load(open(os.path.join(f, 'stretch_summary.json')))['axis'] == 0 else 'y'; out = []
    for axis in ('x', 'y'):
        (d0, t), (d1, _) = dihedral(N0, M, axis), dihedral(N1, M, axis); v = np.isfinite(d0) & np.isfinite(d1)
        for name, s in (('knit/purl boundary', t & v), ('same stitch type', ~t & v)):
            if s.any(): out.append(dict(creases='across the pull' if axis == pull else 'along the pull', where=name, n=int(s.sum()), start=float(d0[s].mean()), end=float(d1[s].mean())))
    return out

if __name__ == '__main__':
    for r in crease_table(*sys.argv[1:4]):
        print('creases %-16s %-19s n %4d: mean dihedral %5.1f -> %5.1f deg (%+5.1f)' % (r['creases'], r['where'], r['n'], r['start'], r['end'], r['end'] - r['start']))
