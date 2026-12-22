"""webui _trust (S10b 22 Dec): the lines on how far a result can be trusted, on synthetic folders. Run: python tests/test_trust.py"""
import json, os, sys, tempfile
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / 'webui'); sys.path.insert(0, '.')
import main as M
J = lambda p, o: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(o)))
def lines(meta, files=None):
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        for k, v in (files or {}).items(): J(d / k, v)
        return M._trust(d, meta)
has = lambda L, lv, s: any(a == lv and s in b for a, b in L)
base = dict(matrix=[[1, 2]], ne=10.0, cpi=22.0, wpi=16.0, courses=12, stitches_per_course=12, min_axis_distance_over_2R=0.95, structure=dict(core_over_R=0.683))
L = lines(base); assert has(L, 'ok', 'within 10 %') and has(L, 'ok', 'Published') and not any(a == 'bad' for a, _ in L), L
L = lines(dict(base, min_axis_distance_over_2R=0.4, cpi=40.0, wpi=30.0, matrix=[[1, 2, 2], [1, 1, 2]], courses=24, stitches_per_course=24)); assert has(L, 'bad', 'Too dense') and has(L, 'check', 'Untested') and has(L, 'check', 'not validated') and has(L, 'check', '576 stitches:'), L
row = lambda **k: dict(dict(breaks=0, converged=True, stalled=False, balanced=True), **k)
F = {'relaxed_axis.csv': 1, 'fold_summary.json': dict(state='settled', unravel=dict(strict=dict(mean=0.1)))}
L = lines(base, dict(F, **{'strain/wale/stretch_summary.json': dict(rows=[row(), row(), row(breaks=1)], first_break=dict(gauge_frac=[0.5]))})); assert has(L, 'ok', 'came to rest') and has(L, 'ok', 'Wale pull: every step') and not has(L, 'check', 'clamp'), L
L = lines(base, dict(F, **{'strain/course/stretch_summary.json': dict(rows=[row(), row(converged=False), row(balanced=False), row(breaks=2)], first_break=dict(gauge_frac=[0.99, 0.5])), 'strain/course/report_summary.json': dict(looped_share=dict(last_before_break=0.4)), 'strain/wale/stretch_summary.json': dict(refused='jaws overlap')}))
assert has(L, 'check', '1 of 3 steps stopped') and has(L, 'check', 'unequally in 1 of 3') and has(L, 'bad', 'only 40 %') and has(L, 'check', 'beside a clamp') and has(L, 'bad', 'not possible'), L
assert has(L, 'check', 'may be too high') and has(L, 'check', 'not a clean fabric strength'), L          # an unsettled pull overstates the force (REPORT_NOTES 23 Dec 02:53): no 'at least this strong'
L = lines(base, dict(F, **{'strain/wale/stretch_summary.json': dict(rows=[row(), row(), row(breaks=1)], first_break=dict(gauge_frac=[0.99]))})); assert has(L, 'check', 'at least this strong') and not has(L, 'check', 'too high'), L
L = lines(base, {'relaxed_axis.csv': 1, 'fold_summary.json': dict(state='failed', unravel=dict(strict=dict(mean=3.0)))}); assert has(L, 'bad', 'before the fabric came to rest') and has(L, 'bad', 'unravelled'), L
assert lines({}) and M._trust(Path('nowhere'), dict(matrix=5, structure=None))          # never raises
L = lines(base, {'strain/biaxial/biaxial_summary.json': {}}); assert has(L, 'bad', 'do not use its Poisson'), L          # probe check failed, REPORT_NOTES 23 Dec 03:53
print('ALL OK')
