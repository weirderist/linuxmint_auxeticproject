"""The unseen test inputs of the page (S10b 22 Dec, K: "npr and folds very good for any settings"): 8 random fabrics as a judge could type them, drawn once with a fixed seed.
    python scripts/tools/surprise_inputs.py            -> data/surprise_inputs.json (refuses to overwrite: the draw is made BEFORE any run and never repeated)
Pattern: random knit / purl repeat, 2 to 6 rows x 2 to 6 columns, not all one stitch; repeats left to the page (tiles 0 = automatic, at least 12 x 12). Yarn: Ne 6 to 30, twist multiplier 3.2 to 4.0. Density: wale spacing
7.5 to 11 and course spacing 5.5 to 8.5 free yarn radii, the span in which the loop builder places the yarns outside their stiff core (scripts/cell_cache); CPI / WPI rounded to whole numbers."""
import json, math, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'yarn_model'))
import yarn_defaults as YD

def draw(seed=20261224, n=8):
    g = np.random.default_rng(seed); out = []
    while len(out) < n:
        r, c = (int(v) for v in g.integers(2, 7, 2)); M = g.integers(1, 3, (r, c)); ne = int(g.integers(6, 31)); tm = round(float(g.uniform(3.2, 4.0)), 1); w, k = g.uniform(7.5, 11), g.uniform(5.5, 8.5)
        if len(np.unique(M)) < 2: continue
        tpi = round(tm*math.sqrt(ne), 1); R = YD.neckar_radius(ne, tpi); R = float(R[0] if isinstance(R, tuple) else R)
        out.append(dict(name='surprise-%d' % (len(out) + 1), matrix=M.tolist(), tiles=0, ne=ne, tpi=tpi, cpi=round(25.4/(k*R)), wpi=round(25.4/(w*R))))
    return out

if __name__ == '__main__':
    p = os.path.join(ROOT, 'data', 'surprise_inputs.json')
    if os.path.exists(p): sys.exit('already drawn: %s' % p)
    D = draw(); assert D == draw() and all(1 in np.unique(d['matrix']) and 2 in np.unique(d['matrix']) for d in D)
    json.dump(D, open(p, 'w'), indent=1)
    for d in D: print(d['name'], 'Ne', d['ne'], 'TPI', d['tpi'], 'CPI', d['cpi'], 'WPI', d['wpi'], 'tiles', d['tiles'], '/'.join(''.join(map(str, r)) for r in d['matrix']))
