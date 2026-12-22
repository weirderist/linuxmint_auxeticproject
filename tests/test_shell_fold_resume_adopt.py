"""shell_fold --resume takes the settings it was not given from the run (caveat 22, 2026-12-10): before, every option left at its default had to be
repeated with the run's old value or the resume refused. Now an option NOT written on the command line takes the run's value (printed); an option
written with a DIFFERENT value still refuses. No solver run: main() stops later for want of a checkpoint. Run: python tests/test_shell_fold_resume_adopt.py"""
import contextlib, io, json, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts')); import scriptdirs
import numpy as np
import shell_fold as sf

def run(base, extra):
    out = io.StringIO(); code = None; sv = sys.argv
    sys.argv = ['shell_fold.py', '--run', os.path.join(base, 'run'), '--out', os.path.join(base, 'out'), '--resume', '--ignore-busy', '--linear-path'] + extra
    try:
        with contextlib.redirect_stdout(out): sf.main()
    except SystemExit as e: code = e.code
    except Exception as e: code = 'exception: %r' % (e,)
    finally: sys.argv = sv
    return out.getvalue(), str(code)

with tempfile.TemporaryDirectory() as base:
    r = os.path.join(base, 'run'); o = os.path.join(base, 'out'); os.makedirs(r); os.makedirs(o)
    json.dump(dict(sub=2), open(os.path.join(r, 'settings.json'), 'w')); json.dump({}, open(os.path.join(r, 'metrics.json'), 'w'))
    np.savez(os.path.join(r, 'shell.npz'), X=np.zeros((2, 2, 3)))
    g0 = sf.parse(['--run', r, '--out', o]); old = {k: v for k, v in vars(g0).items() if k != 'aggregate'}
    old.update(ref_scale=0.4, bend_scale=0.11, outer=150, ref_inplane=0.95, capstan_slip=False, corotate=True, contact_law='neckar')
    json.dump(dict(source_run=r, settings={}, args=old), open(os.path.join(o, 'fold_source.json'), 'w'))

    txt, code = run(base, [])
    assert 'settings taken from the run' in txt and 'ref_inplane=0.95' in txt and 'outer=150' in txt, txt
    assert 'other settings than the run' not in code, code
    print('omitted options adopted:', [l for l in txt.splitlines() if 'taken from the run' in l][0][:160], '| later stop:', code[:80])

    txt, code = run(base, ['--outer', '150', '--ref-inplane', '0.95'])          # given with the SAME values: fine
    assert 'other settings than the run' not in code, code

    txt, code = run(base, ['--outer', '40'])          # given with a DIFFERENT value: refused
    assert 'other settings than the run' in code and 'outer' in code, code
    print('explicit different value refused:', code)

    txt, code = run(base, ['--no-corotate'])          # a BooleanOptionalAction given explicitly
    assert 'other settings than the run' in code and 'corotate' in code, code
    # friction (S10): a run made with another mu than today's default keeps its own; an explicit --mu switches it on purpose and says so (REPORT_NOTES: --resume --mu 0)
    old_mu = dict(old, mu=0.2); json.dump(dict(source_run=r, settings={}, args=old_mu), open(os.path.join(o, 'fold_source.json'), 'w'))
    assert g0.mu != 0.2          # today's default differs, else the next line tests nothing
    txt, code = run(base, []); assert 'mu=0.2' in txt and 'FRICTION SWITCHED' not in txt and 'other settings than the run' not in code, (txt, code)
    txt, code = run(base, ['--mu', '0']); assert 'FRICTION SWITCHED by --mu: 0.2 -> 0.0' in txt and 'other settings than the run' not in code, (txt, code)
    txt, code = run(base, ['--mu', '0.2']); assert 'FRICTION SWITCHED' not in txt and 'other settings than the run' not in code, (txt, code)
    print('friction: omitted --mu kept from the run; explicit --mu switched and logged')
    # the rules file (review 2026-12-10): adopted when it still exists, else a clear refusal
    rp = os.path.join(base, 'rules_model.json'); json.dump({}, open(rp, 'w'))
    old2 = dict(old, rules=rp, rules_weight=0.3); json.dump(dict(source_run=r, settings={}, args=old2), open(os.path.join(o, 'fold_source.json'), 'w'))
    txt, code = run(base, [])
    assert 'rules=' in txt and 'rules_weight=0.3' in txt and 'other settings than the run' not in code, (txt, code)
    old2['rules'] = os.path.join(base, 'gone.json'); json.dump(dict(source_run=r, settings={}, args=old2), open(os.path.join(o, 'fold_source.json'), 'w'))
    txt, code = run(base, [])
    assert 'not found here' in code, code
    print('rules: adopted when present, refused when missing')
    # friction frame: a run from before 2026-12-10 09:00 (no key) keeps global anchors; an explicit --friction-frame refuses
    old3 = {k: v for k, v in old.items() if k != 'friction_frame'}; json.dump(dict(source_run=r, settings={}, args=old3), open(os.path.join(o, 'fold_source.json'), 'w'))
    txt, code = run(base, []); assert 'friction_frame=False' in txt and 'other settings than the run' not in code, (txt, code)
    txt, code = run(base, ['--friction-frame']); assert 'other settings than the run' in code and 'friction_frame' in code, code
    print('friction frame: legacy run keeps global anchors; explicit switch refused')
print('ALL OK')
