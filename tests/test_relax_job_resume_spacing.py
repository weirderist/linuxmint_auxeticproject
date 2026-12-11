"""relax_job --resume keeps the run's loop-spacing tolerance (2026-12-10: the default went 0.10 -> 0; review item 3). relax_job.resume_spacing_tol on
small fake checkpoints, no solver. Run: python tests/test_relax_job_resume_spacing.py"""
import contextlib, io, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import relax_job as rj

def call(f, given, cur):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out): return rj.resume_spacing_tol(f, given, cur), out.getvalue()
    except SystemExit as e: return 'exit: %s' % e, out.getvalue()

with tempfile.TemporaryDirectory() as d:
    new = os.path.join(d, 'new.npz'); np.savez(new, k=3, spacing_tol=0.1)
    old = os.path.join(d, 'old.npz'); np.savez(old, k=3)
    r, txt = call(new, False, 0.0); assert r == 0.1 and 'taken from the run' in txt, (r, txt)          # omitted: the run's value
    r, _ = call(new, True, 0.1); assert r == 0.1, r                                                    # same value given: fine
    r, _ = call(new, True, 0.0); assert str(r).startswith('exit') and '0.1' in r, r                   # different value given: refused
    r, txt = call(old, False, 0.0); assert r == 0.10 and 'before 2026-12-10' in txt, (r, txt)          # legacy checkpoint, nothing given: the old default
    r, _ = call(old, True, 0.0); assert r == 0.0, r                                                    # legacy + explicit (repeated original command): trusted
    nz = os.path.join(d, 'zero.npz'); np.savez(nz, k=3, spacing_tol=0.0); r, _ = call(nz, False, 0.0); assert r == 0.0, r          # new run, wall off: unchanged
    r, _ = call(os.path.join(d, 'missing.npz'), False, 0.0); assert r == 0.0, r                        # unreadable: unchanged
    # bending scale (2026-12-10: default 0.11 -> 0.06): same rule; a checkpoint without the key only warns
    def callb(f, given, cur):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out): return rj.resume_bend_scale(f, given, cur), out.getvalue()
        except SystemExit as e: return 'exit: %s' % e, out.getvalue()
    nb = os.path.join(d, 'nb.npz'); np.savez(nb, k=3, bend_scale=0.11)
    r, txt = callb(nb, False, 0.06); assert r == 0.11 and 'taken from the run' in txt, (r, txt)
    r, _ = callb(nb, True, 0.06); assert str(r).startswith('exit'), r
    r, txt = callb(old, False, 0.06); assert r == 0.06 and 'WARNING' in txt, (r, txt)
    r, txt = callb(old, True, 0.11); assert r == 0.11 and 'WARNING' not in txt, (r, txt)
    # friction frame (2026-12-10 09:00): never switched mid-run
    def callf(f, given, cur):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out): return rj.resume_friction_frame(f, given, cur), out.getvalue()
        except SystemExit as e: return 'exit: %s' % e, out.getvalue()
    r, txt = callf(old, False, True); assert r is False and 'GLOBAL' in txt, (r, txt)          # legacy checkpoint: global anchors kept
    r, _ = callf(old, True, True); assert str(r).startswith('exit'), r                         # legacy + explicit --friction-frame: refused
    nf = os.path.join(d, 'nf.npz'); np.savez(nf, k=3, fric_frame=1); r, _ = callf(nf, False, True); assert r is True, r
    r, _ = callf(nf, False, False); assert r is True, r                                        # new checkpoint, option omitted with another default: the run's value
    # yarn modulus (2026-12-11: standard E 500 -> 1122.5 MPa, same EI): stored since then; an omitted --E takes the run's value, another explicit value refuses
    def calle(f, given, cur):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out): return rj.resume_E(f, given, cur), out.getvalue()
        except SystemExit as e: return 'exit: %s' % e, out.getvalue()
    ne_ = os.path.join(d, 'ne.npz'); np.savez(ne_, k=3, E=500.0)
    r, txt = calle(ne_, False, 1122.48); assert r == 500.0 and 'taken from the run' in txt, (r, txt)
    r, _ = calle(ne_, True, 1122.48); assert str(r).startswith('exit'), r
    r, _ = calle(ne_, True, 500.0); assert r == 500.0, r
    r, _ = calle(old, False, 1122.48); assert r == 1122.48, r          # no key: --E is required, the given value is used
print('ALL OK')
