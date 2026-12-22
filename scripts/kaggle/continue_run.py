"""continue_run.py - prepare a CONTINUATION folder of a capped / finished shellfold run (kaggle-runs skill, "Continue a capped run"), S6 2026-12-17.
Copies <src> to <dst> (never overwrites), sets fold_checkpoint.npz phase 'final' (a finished run says 'done') with a continuation_note, and raises
fold_source.json args.outer to <outer>. Then push with --fold, the SAME physics args and "--outer <outer> --resume" (a solver switch is allowed and logged).
    python scripts/kaggle/continue_run.py webui/results/<src> webui/results/<dst> <outer> "<note>" """
import json, os, shutil, sys, time
import numpy as np

src, dst, outer = sys.argv[1], sys.argv[2], int(sys.argv[3]); note = sys.argv[4] if len(sys.argv) > 4 else ''
if os.path.exists(dst): sys.exit('%s exists: never overwritten' % dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('kaggle.json', 'state.json', 'relaxed_*', 'fold_summary.json', 'fold_check.json', 'strain', 'deliverables'))          # kaggle.json = the source's kernel record; the push writes a new one. S10: the source's RESULTS stay behind, else a capped or crashed continuation is judged and pulled on them
ck = os.path.join(dst, 'fold_checkpoint.npz')
with np.load(ck) as z: d = {k: z[k] for k in z.files}
old = str(d['phase']); d['phase'] = np.array('final'); d['continuation_note'] = np.array('%s: from %s (phase %s, round %s), outer -> %d. %s' % (time.strftime('%Y-%m-%d %H:%M'), os.path.basename(os.path.normpath(src)), old, d.get('k'), outer, note))
np.savez(ck + '.tmp.npz', **d); os.replace(ck + '.tmp.npz', ck)
fs = os.path.join(dst, 'fold_source.json'); s = json.load(open(fs)); s['args']['outer'] = outer; s.setdefault('continuations', []).append(dict(src=src, outer=outer, note=note, t=time.strftime('%Y-%m-%dT%H:%M:%S')))
json.dump(s, open(fs, 'w'), indent=1)
print('%s ready: phase %s -> final, outer %d; push: yarn_kaggle.py push %s --cpu --fold --job f "<same args> --outer %d --resume"' % (dst, old, outer, dst, outer))
