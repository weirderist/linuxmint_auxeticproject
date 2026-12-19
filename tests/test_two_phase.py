#!/usr/bin/env python3
"""scripts/tools/two_phase.py (K's two-phase method, S8 19 Dec) on synthetic data: the unfolding segment carries the fold test's NPRs with work = jersey cost per mm^2
opened x the fabric's area gain; the after-unfolding segment is the jersey's from its unfold_end, work shifted to start where the fabric's unfolding ends.
Run from the repository root: python tests/test_two_phase.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tools'))
import two_phase as TP

fold = dict(surface=dict(nu_x=-0.8, nu_y=-1.25, nu_area=-0.9), area=dict(eps=0.5, folded_mm2=100.0))
jrows = [dict(step='relaxed', A='200'), dict(step='0', phase='unfolding', work_J='0', nu_x='', nu_y='', nu_area='', force_N='0'),
         dict(step='1', phase='unfolding', work_J='0.002', nu_x='-0.5', nu_y='-0.5', nu_area='-0.5', force_N='1'),
         dict(step='2', phase='after_unfolding', work_J='0.004', nu_x='0.3', nu_y='0.3', nu_area='0.2', force_N='10'),
         dict(step='3', phase='after_unfolding', work_J='0.050', nu_x='0.35', nu_y='0.35', nu_area='0.25', force_N='60')]
jsum = dict(unfold_end=dict(work_J=0.004, eps_A=0.1), first_break=dict(force_N=60.0, work_J=0.05))
rows, notes = TP.combine(fold, jrows, jsum, 100.0)
unit = 0.004/(0.1*200.0); Wu = unit*0.5*100.0          # 2e-4 J/mm^2 x 50 mm^2 = 0.01 J
assert abs(rows[1]['work_J'] - Wu) < 1e-12 and rows[0]['nu_y'] == -1.25 and rows[1]['phase'] == 'unfolding', rows[:2]
aft = [r for r in rows if r['phase'] == 'after_unfolding']
assert len(aft) == 2 and abs(aft[0]['work_J'] - Wu) < 1e-12 and abs(aft[1]['work_J'] - (Wu + 0.046)) < 1e-12 and aft[1]['force_N'] == 60.0, aft
assert abs(rows[1]['work_kgfm'] - Wu/9.80665) < 1e-15
assert TP.setting_key(dict(ne=10.0, cpi=22.0, wpi=16.0)) == 'ne10_tpi0_cpi22_wpi16'
print('PASS test_two_phase')
