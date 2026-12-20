"""two_phase.tare (ghost G 20 Dec): the flat clipped biaxial start is pre-stressed (step-0 clip force != 0), so the logged work starts negative. tare() subtracts the
step-0 force as a zeroed dynamometer: W_t = W - F0 s (displacement drive, one traverse s) or W - F0x s_x - F0y s_y (per-axis side moves of the equal-tension
drive, S8 c26713e). Run from the repository root: python tests/test_two_phase_tare.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'tools'))
import two_phase as TP
bad = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: bad.append(name)
# displacement drive (no s_x / s_y columns): W_t = W - F0 s, force tared
R = [dict(step='relaxed', s_mm='0', work_J='0', force_N=''), dict(step='0', s_mm='0', work_J='0', force_N='-1.0', breaks='0'),
     dict(step='1', s_mm='0.2', work_J='-0.0001', force_N='0.5', breaks='0'), dict(step='2', s_mm='0.4', work_J='0.0002', force_N='2.0', breaks='0')]
T, _, F0 = TP.tare(R)
check('displacement: F0 = step-0 force', F0 == -1.0)
check('displacement: W_t = W - F0 s', abs(float(T[2]['work_J']) - (-0.0001 + 1.0*0.2/1000)) < 1e-15 and abs(float(T[3]['work_J']) - (0.0002 + 0.4/1000)) < 1e-15)
check('displacement: force tared', abs(T[3]['force_N'] - 3.0) < 1e-12)
# equal-tension drive: per-axis moves, per-axis step-0 forces
R2 = [dict(step='0', s_mm='0', s_x_mm='0', s_y_mm='0', work_J='0', force_N='-1.0', force_left_N='-0.4', force_right_N='-0.4', force_bottom_N='-0.1', force_top_N='-0.1', breaks='0'),
      dict(step='1', s_mm='0.2', s_x_mm='0.2', s_y_mm='0.05', work_J='0.0', force_N='0.0', force_left_N='0', force_right_N='0', force_bottom_N='0', force_top_N='0', breaks='0')]
T2, js, _ = TP.tare(R2, dict(first_break=dict(s_mm=0.2, work_J=0.0, force_N=0.0)))
check('equal tension: W_t = W - F0x s_x - F0y s_y', abs(float(T2[1]['work_J']) - (0.8*0.2 + 0.2*0.05)/1000) < 1e-15)
check('no pre-stress (F0 = 0): rows unchanged', TP.tare([dict(step='0', force_N='0', work_J='0', s_mm='0')])[2] == 0.0)
print('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad)); sys.exit(1 if bad else 0)
