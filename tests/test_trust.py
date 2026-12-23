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
L = lines(base, {'strain/biaxial/biaxial_summary.json': {}}); assert not has(L, 'bad', 'Biaxial') and not has(L, 'check', 'Biaxial'), L          # a run of the old probe method is not shown (judged runs: test_biaxial_api.py)

# S11 23 Dec: the comparison with the published values, the known limits, the worst line first
pull = lambda nu, **k: {'strain/wale/stretch_summary.json': dict(dict(rows=[row(eps_grip=0.0, converged=False), row(eps_grip=0.1), row(eps_grip=0.2, force_imbalance_N=-3.2), row(breaks=1)], yarn=dict(tenacity_cN_tex=13.0)), **k), 'strain/wale/report_summary.json': dict(singal_preconditioned=dict(nu=nu))}
G = dict(base, matrix=[[1, 1], [2, 2]]); L = lines(G, dict(F, **pull(0.412, settle=dict(converged=False, stalled=False))))          # garter, wale: 0.177 measured (Singal et al. 2024, Supp. Table 12), band 0.15
assert has(L, 'bad', "0.412; measured on another cotton fabric with a yarn 6.7 times as heavy 0.177 (Singal et al. 2024): does not agree (limit 0.15)") and has(L, 'check', 'not settled in the clamps') and has(L, 'check', 'known to +-1.6 N') and not has(L, 'check', 'steps stopped') and not has(L, 'ok', 'Published'), L
assert has(L, 'check', '13.0 cN/tex') and has(L, 'check', 'failed the strength test') and has(L, 'check', 'one run of a small piece (144 stitches)') and [a for a, _ in L] == sorted((a for a, _ in L), key=('bad', 'check', 'ok').index), L
L = lines(dict(G, matrix=[[1, 1], [1, 1]], ne=10.0), dict(F, **pull(0.395))); assert has(L, 'check', 'a yarn 6.7 times as heavy 0.412') and has(L, 'check', 'agrees within 0.15, but by chance') and not has(L, 'ok', 'agrees'), L          # jersey wale: REPORT_NOTES 23 Dec 07:15
L = lines(G, dict(F, **pull(0.3))); assert has(L, 'ok', 'agrees within 0.15') and has(L, 'ok', 'both clamps pulled equally. The force'), L
with tempfile.TemporaryDirectory() as t:          # area and score are read from the generated table of the report
    M.FINAL_MD = Path(t) / 'R.md'; M.FINAL_MD.write_text('| Pattern | Run | Converged | A/L\u00b2 over jersey | Singal et al., cotton |\n| --- | --- | --- | --- | --- |\n| garter | `t-g-1-m5` | yes | 0.80 | 0.55 |\n\nScore over the 8 cells that have a value: 4 inside the band; RMS difference 0.226; mean +0.1. One constant (0.333), scores 5 inside the band and an RMS difference of 0.136.\n', encoding='utf8')
    d = Path(t) / 't-g-1-m5'; [J(d / k, v) for k, v in F.items()]; L = M._trust(d, G)
assert has(L, 'bad', '0.80 of plain jersey; measured on cotton 0.55 (Singal et al. 2024): does not agree (limit 0.1)') and has(L, 'check', 'in 4 of 8 pulls') and has(L, 'check', 'would agree in 5.'), L
print('ALL OK')
