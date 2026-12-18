"""yarn_defaults.yarn_tenacity twist flag (ghost 2026-12-18): the DEFAULT Ne 10 yarn (TPI 10.1 = 3.2 x sqrt(10) = 10.119 rounded, alpha_e 3.194)
must not be reported as EXTRAPOLATED; twists really outside Assefa & Govindan 2024's measured 3.2-4.4 still are; the values are unchanged
(the flag tolerance does not move the curve). Run: python tests/test_twist_flag.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'yarn_model'))
import yarn_defaults as YD

ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print('%s %s %s' % ('PASS' if cond else 'FAIL', name, info))

for tpi in (None, 10.1, 10.12):
    t, note = YD.yarn_tenacity(10.0, tpi)
    check('default Ne 10 twist (TPI %s) not flagged' % tpi, 'EXTRAPOLATED' not in note, note[-90:])
for tpi in (6.0, 15.0):
    t, note = YD.yarn_tenacity(10.0, tpi)
    check('TPI %s (alpha_e %.2f) flagged' % (tpi, tpi/10**0.5), 'EXTRAPOLATED' in note)
t0, _ = YD.yarn_tenacity(10.0, None); t1, _ = YD.yarn_tenacity(10.0, 10.1)
check('values unchanged: 13.5 at the default, continuous just below 3.2', abs(t0 - 13.5) < 1e-12 and abs(t1 - 13.5*YD.twist_factor(10.1/10**0.5)[0]) < 1e-12 and 13.4 < t1 < 13.5, (t0, t1))
print('ALL OK' if ok else 'FAILURES')
