#!/usr/bin/env python3
"""test_yarn_defaults.py - the standard yarn settings are ONE set (2026-11-28, K: "ensure consistency"): relax_job.py command-line defaults, the shell-fold path (shell_target.py,
shell_fold.py) and the Simulate page (webui/main.py CONFIG) all equal scripts/yarn_model/yarn_defaults.py STANDARD; no absolute contact stiffness is left in the fold path; the strain
report is right. No solver run. From the repository root: python tests/test_yarn_defaults.py"""
import argparse, os, re, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'scripts', 'yarn_model'), os.path.join(ROOT, 'scripts', 'shell_derived_target'), os.path.join(ROOT, 'webui')]
os.environ['AUX_AUTORESUME'] = '0'
import numpy as np
import yarn_defaults as YD
bad = []
def check(name, ok, info=''):
    print('%s  %s %s' % ('PASS' if ok else 'FAIL', name, info)); ok or bad.append(name)
S = YD.STANDARD

# relax_job: parse its own command line with only the required arguments and compare the defaults
import relax_job as rj
cap = {}
real_parse = argparse.ArgumentParser.parse_args
def grab(self, args=None, namespace=None):
    ns = real_parse(self, ['--folder', 'X', '--E', '500', '--mu', '0.49', '--k-contact', '1'], namespace); cap['g'] = ns; raise SystemExit(0)
argparse.ArgumentParser.parse_args = grab
try: rj.main()
except SystemExit: pass
argparse.ArgumentParser.parse_args = real_parse
g = cap['g']
check('relax_job defaults = STANDARD (perturb, outer, maxiter, ref-scale, stall rule on)', (g.perturb, g.outer, g.maxiter, g.ref_scale, g.stall_tol, g.stall_rounds, g.stall_move) ==
      (S['perturb'], S['outer'], S['maxiter'], S['ref_scale'], S['stall_tol'], S['stall_rounds'], S['stall_move']), str(vars(g))[:200])

import shell_fold as sfo, shell_target as sta, main
check('shell_fold defaults = STANDARD, contact as kc_ratio (no absolute k_contact)', sfo.RELAX_DEFAULTS == dict(E=S['E'], mu=S['mu'], kc_ratio=S['kc_ratio'], perturb=S['perturb'], curl=S['curl'], tension=S['tension_cN'],
      outer=S['outer'], maxiter=S['maxiter'], stall_tol=S['stall_tol']) and 'k_contact' not in sfo.RELAX_DEFAULTS)
src_fold = open(sfo.__file__, encoding='utf8').read(); src_tgt = open(sta.__file__, encoding='utf8').read()
check('shell_fold computes the contact from the build (YD.k_contact) and pre-clears the flat build (task 52 option b)', 'g.k_contact = YD.k_contact(' in src_fold and 'pre-clear (flat, contact only)' in src_fold and "A('--ref-scale', type=float, default=YD.STANDARD['ref_scale'])" in src_fold)
d = dict(zip(sta.DEFAULTS[0::2], sta.DEFAULTS[1::2]))
check('shell_target passes the STANDARD settings to relax_job and no absolute --k-contact in its defaults', '--k-contact' not in d and float(d['--ref-scale']) == S['ref_scale'] and float(d['--perturb']) == S['perturb'] and float(d['--curl']) == S['curl'] and int(d['--outer']) == S['outer'] and "'--k-contact', repr(kc)" in src_tgt)
C = main.CONFIG
check('Simulate page CONFIG = STANDARD', (C['yarn_E_MPa'], C['kc_ratio'], C['perturb'], C['outer'], C['maxiter'], C['stall_tol'], C['tension_cN']) == (S['E'], S['kc_ratio'], S['perturb'], S['outer'], S['maxiter'], S['stall_tol'], S['tension_cN']))
check('ref_scale is the sourced yarn set (between straight and fully set) and the Simulate form sets production 0 (S6: straight rest yarn)', 0.3 <= S['ref_scale'] <= 0.5 and C['ref_scale'] == S['ref_scale'] and "$('#fRef').value = 0;" in open(os.path.join(ROOT, 'webui', 'index.html'), encoding='utf8').read(), S['ref_scale'])
B = main.SimBody()
check('Simulate API defaults (fields omitted in a POST) = STANDARD: E, bending, friction, tension, yarn set', (B.E, B.bend_scale, B.mu, B.tension_cN, B.ref_scale) == (S['E'], S['bend_scale'], S['mu'], S['tension_cN'], 0.0))  # ref_scale 0 = production (S6)
check('no absolute contact constant of 40 is left in the fold path', not re.search(r"k_contact\s*=\s*40|'--k-contact',\s*'40'", src_fold + src_tgt))

# contact rule and strain report
R = 0.1309347931912187
check('k_contact = 30 EA/R = 6170 N/mm for Ne 12 (E 500 MPa)', abs(YD.k_contact(500.0, R) - 30 * 500 * np.pi * R) < 1e-9 and abs(YD.k_contact(500.0, R) - 6170) < 5, '%.1f' % YD.k_contact(500.0, R))
y = types.SimpleNamespace(X=np.array([[0, 0, 0], [1.01, 0, 0], [2.0, 0, 0]], float), l0=np.array([1.0, 1.0]))
m, hi, lo = YD.max_strain([y])
check('max_strain: +1 % stretch and -1 % compression found, largest |strain| 1 %', abs(hi - 0.01) < 1e-12 and abs(lo + 0.01) < 1e-12 and abs(m - 0.01) < 1e-12, (m, hi, lo))
r = YD.strain_report([y], 10.0, 26.9)
check('strain_report: expected = T/EA (10 cN, 26.9 N: 0.37 %), ratio max/expected, flagged when above', abs(r['expected'] - 0.1/26.9) < 1e-12 and abs(r['ratio'] - 0.01*26.9/0.1) < 1e-9 and not r['ok'] and not r['tension_assumed'], r)
r0 = YD.strain_report([y], 0.0, 26.9); r2 = YD.strain_report([y], 100.0, 5.0)
check('strain_report: tension 0 uses the STANDARD tension and says so; a run below its expected strain is ok', r0['tension_assumed'] and r0['expected'] == r['expected'] and r2['ok'], (r0, r2))
src_rj = open(rj.__file__, encoding='utf8').read()
# 2026-12-11 (K: the fold and the stretch test use the same stiffness, 1122 MPa): E from the measured breaking load, count-independent, EI unchanged
Fb10 = YD.YARN_TENACITY*YD.tex_of(10)/100; A10 = np.pi*YD.peirce_radius(10)**2
check('standard E = 1762.0 MPa (S6 18 Dec: IS 13683 13.5 cN/tex), the same for every count; the linear yarn breaks at its load (Ne 10: 7.97 N at 7 %)', abs(S['E'] - 1762.03) < 0.01 and abs(YD.axial_modulus(ne=12) - S['E']) < 1e-9 and abs(S['E']*A10*YD.BREAK_STRAIN - Fb10) < 1e-9 and abs(Fb10 - 7.972) < 0.01, (S['E'], Fb10))
check('tenacity by count = IS 13683 Table 1 carded bands (Ne 10 13.5, 16 14.0, 20 14.5, 29 15.0, 39 15.5, 54 16.5, 55 17.0); EXTRAPOLATED outside Ne 5-140', [YD.yarn_tenacity(n)[0] for n in (10, 16, 20, 29, 39, 54, 55)] == [13.5, 14.0, 14.5, 15.0, 15.5, 16.5, 17.0] and YD.yarn_tenacity(10)[0] == YD.YARN_TENACITY and 'EXTRAPOLATED' in YD.yarn_tenacity(0.1)[1] and 'EXTRAPOLATED' in YD.yarn_tenacity(300)[1] and 'EXTRAPOLATED' not in YD.yarn_tenacity(140)[1], [YD.yarn_tenacity(n) for n in (0.1, 300)])
check('tenacity by twist (Assefa 2024 Table 1, 1 at TM 3.2): Ne 10 TM 4.0 x 1.283, meta TPI 10.12 = 13.5, falls below 3.2 and past 4.0, EXTRAPOLATED outside 3.2-4.4', abs(YD.yarn_tenacity(10, 4.0*10**0.5)[0] - 13.5*1.95/1.52) < 1e-9 and abs(YD.yarn_tenacity(10, 10.12)[0] - 13.5) < 0.01 and YD.twist_factor(2.5)[0] < 1 and YD.twist_factor(4.4)[0] < YD.twist_factor(4.0)[0] and 'EXTRAPOLATED' in YD.twist_factor(5)[1] and 'EXTRAPOLATED' not in YD.twist_factor(3.6)[1], [YD.twist_factor(t)[0] for t in (2.5, 4.0, 4.4)])
check('bending stiffness EI unchanged: E x bend share = 500 x 0.06', abs(S['E']*S['bend_scale'] - 30.0) < 1e-9, S['bend_scale'])
check('stretch test and fold use the same E (stretch_test --E default = STANDARD E)', "default=YD.STANDARD['E']" in open(os.path.join(ROOT, 'scripts', 'yarn_model', 'stretch_test.py'), encoding='utf8').read())
check('relax_job reports the largest strain every round and at the end, with the flag', 'max_strain=YD.max_strain(sim.yarns)[0]' in src_rj and "d['summary']['yarn_strain'] = strain" in src_rj and 'YD.strain_report(' in src_rj)
# S9 21 Dec (K): breaking strain by count and twist
b16 = YD.break_strain(590.5/16.0, 3.6*(590.5/16.0)**0.5); b10 = YD.break_strain(10.0)
check('break_strain: Assefa point at 16 tex / alpha_e 3.6 = 4.56 %, Ne 10 default 5.42 %, Ne 16 / Ne 10 at TM 4.4 = 5.99 / 6.25 (Nagarajan slope)', abs(b16[0] - 0.0456) < 1e-4 and abs(b10[0] - 0.0542) < 1e-4 and abs(YD.break_strain(16.0, 4.4*4)[0]/YD.break_strain(10.0, 4.4*10**0.5)[0] - 5.99/6.25) < 1e-9)
check('break_strain flags extrapolation and clamps', 'EXTRAPOLATED' in YD.break_strain(1.1)[1] and 'EXTRAPOLATED' not in b10[1] and 0.02 <= YD.break_strain(500.0, 100.0)[0] <= 0.10)
print('\n' + ('ALL OK' if not bad else 'FAILURES: ' + ', '.join(bad))); sys.exit(1 if bad else 0)
