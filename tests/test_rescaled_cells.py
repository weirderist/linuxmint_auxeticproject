"""build_knit.rescaled_cells (S10b 22 Dec): where the cell fit leaves a stitch and its knit / purl neighbour almost on one another, seven stored loop shapes stretched to the setting keep the
yarns outside their stiff core; a tested setting keeps its own fit. No fitting here (seconds). Run: python tests/test_rescaled_cells.py"""
import json, os, sys
import numpy as np
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(R_, 'scripts', 'yarn_model'))
import build_knit as b, yarn_defaults as YD
base = json.load(open(b.BASE_CELLS)); assert len(base) == 7 and all(set(x['cells']) == set('12345678') for x in base)
worst = []
for d in json.load(open(os.path.join(R_, 'data', 'surprise_inputs.json'))):          # the eight unseen fabrics
    M = [r*-(-12//len(r)) for r in d['matrix']]*-(-12//len(d['matrix'])); R, mu = YD.neckar_radius(d['ne'], d['tpi']); core = float(np.sqrt(mu/YD.MU_MAX))
    gap, src, cells = b.rescaled_cells(M, 25.4/d['wpi']/R, 25.4/d['cpi']/R, True); worst.append((d['name'], round(gap, 3), round(core, 3)))
    rows, _ = b.build_rows(M, cells, 25.4/d['wpi']/R, 25.4/d['cpi']/R, 1.0, swap_labels=True); assert len(rows) == len(M) and all(np.isfinite(r).all() for r in rows)
print(worst); assert [n for n, g, c in worst if g < c] == ['surprise-5'] and all(g > 0.7 for _, g, _ in worst), worst          # surprise-5 (W/R 7.6) is 2.6 % inside the core with every stored shape: the page calls it too dense
g, _, _ = b.rescaled_cells([[1, 2]*6, [2, 1]*6]*6, 4.0, 4.0, True); assert g < 0.683, g          # truly too dense: no stored shape can hide it, the page then says so
print('ALL OK')
