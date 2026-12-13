#!/usr/bin/env python3
"""colab_job.py - run a yarn job (stretch_test / shell_fold / relax_job) on a free Google Colab GPU through a Google Drive folder (2026-12-13, K: the
Kaggle GPU quota is spent until 12-19; K set up Google Drive for desktop with the synced folder G:\\My Drive\\colab_jobs).

    python colab_job.py prepare <result folder> NAME --job "arguments" [--stretch | --fold] [--note TEXT] [--root DIR]
    python colab_job.py status  NAME [--root DIR]
    python colab_job.py fetch   NAME --to <new result folder> [--root DIR]

prepare writes <root>/NAME/: code.tar (the whole scripts/ folder, as the Kaggle push), input.tar (the same input files as yarn_kaggle.push), job.json and
run.ipynb. K opens run.ipynb in Colab FROM THE LAPTOP BROWSER (drive.google.com -> colab_jobs -> NAME -> run.ipynb -> Open with Google Colaboratory; 2026-12-13: the phone app cancels the run when minimised), sets Runtime -> Change runtime type
-> T4 GPU and presses Run all. The notebook mounts Drive, runs the job with its output IN the Drive folder (NAME/work: every checkpoint is saved there
as the job goes, so a session cut off by Colab continues with --resume when Run all is pressed again), writes NAME/status.json every minute and
NAME/DONE.json at the end. status reads those files; fetch copies NAME/work into a new result folder (never overwrites).
Nothing secret is written: no .env, no Kaggle token. Default root: G:\\My Drive\\colab_jobs (env AUXETIC_COLAB_ROOT overrides)."""
import json, os, shutil, sys, tarfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kaggle'))
import yarn_kaggle as yk          # INPUT_FILES, _tar, fold_inputs, SCRIPTS: the same packing as a Kaggle push
ROOT = os.environ.get('AUXETIC_COLAB_ROOT', r'G:\My Drive\colab_jobs')

RUNNER = r'''
import json, os, subprocess, sys, tarfile, time, threading, shutil
JOB = '/content/drive/MyDrive/colab_jobs/__NAME__'
spec = json.load(open(os.path.join(JOB, 'job.json'))); W = os.path.join(JOB, 'work'); CODE = '/content/code'
def stat(**kv):
    d = dict(job=spec['name'], t=time.strftime('%Y-%m-%dT%H:%M:%S'), **kv); tmp = os.path.join(JOB, 'status.json.tmp')
    json.dump(d, open(tmp, 'w'), indent=1); os.replace(tmp, os.path.join(JOB, 'status.json'))
import jax
dev = [str(d) for d in jax.devices()]; gpu = any('cuda' in d.lower() or 'gpu' in d.lower() for d in dev)
print('jax', jax.__version__, dev)
if spec.get('needs_gpu') and not gpu:
    stat(state='no GPU', devices=dev)
    raise SystemExit('NO GPU: Runtime -> Change runtime type -> T4 GPU -> Save, then Run all again')
shutil.rmtree(CODE, ignore_errors=True)
with tarfile.open(os.path.join(JOB, 'code.tar')) as tf: tf.extractall(CODE)
resume = os.path.isdir(W) and os.path.exists(os.path.join(W, 'stretch_state.pkl' if spec['script'] == 'stretch' else 'fold_checkpoint.npz'))          # a stretch input always carries the fold's fold_checkpoint.npz: only stretch_state.pkl means a stretch was cut off
if not os.path.isdir(W):
    os.makedirs(W)
    with tarfile.open(os.path.join(JOB, 'input.tar')) as tf: tf.extractall(W)
args = list(spec['args']) + (['--resume'] if resume and spec['script'] == 'stretch' and '--resume' not in spec['args'] else [])
y = os.path.join(CODE, 'scripts')
if spec['script'] == 'stretch': cmd = [sys.executable, '-u', os.path.join(y, 'yarn_model', 'stretch_test.py'), '--src', W, '--out', W] + args
elif spec['script'] == 'fold': cmd = [sys.executable, '-u', os.path.join(y, 'shell_derived_target', 'shell_fold.py'), '--run', os.path.join(W, 'shellrun'), '--out', W] + args
else: cmd = [sys.executable, '-u', os.path.join(y, 'yarn_model', 'relax_job.py'), '--folder', W] + args
log = open(os.path.join(W, 'relax.log'), 'a'); log.write('%s COLAB %s resume=%s devices=%s\n$ %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), spec['name'], resume, dev, ' '.join(cmd))); log.flush()
t0 = time.time(); p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
last = ['']
def beat():
    while p.poll() is None:
        stat(state='running', since_s=round(time.time() - t0), resume=resume, last_line=last[0][-300:], devices=dev); time.sleep(60)
threading.Thread(target=beat, daemon=True).start()
for line in p.stdout:
    log.write(line); log.flush(); last[0] = line.rstrip()
    if line.startswith(('grip', 'clamp flat', 'step 0', 'stage', 'first break', 'STOPPED', 'Traceback')): print(line.rstrip(), flush=True)
rc = p.wait(); log.close()
stat(state='done' if rc == 0 else 'failed', rc=rc, seconds=round(time.time() - t0), last_line=last[0][-300:], devices=dev)
json.dump(dict(rc=rc, seconds=round(time.time() - t0), finished=time.strftime('%Y-%m-%dT%H:%M:%S')), open(os.path.join(JOB, 'DONE.json'), 'w'))
print('FINISHED rc', rc, '- the PC picks the results up from Drive')
'''

def notebook(name, spec):
    md = ('# Auxetic yarn job: %s\n%s\n\n**To run:** Runtime -> Change runtime type -> **T4 GPU** -> Save, then **Run all**. Allow Google Drive access when asked.\n'
          'Keep the tab open. If Colab cuts the session, open this notebook again and press Run all: the job continues from its last saved step.' % (name, spec.get('note', '')))
    cells = [dict(cell_type='markdown', metadata={}, source=md.splitlines(True)),
             dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=["from google.colab import drive\n", "drive.mount('/content/drive')\n"]),
             dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=RUNNER.replace('__NAME__', name).lstrip('\n').splitlines(True))]
    return dict(cells=cells, metadata=dict(accelerator='GPU', colab=dict(provenance=[], gpuType='T4'), kernelspec=dict(name='python3', display_name='Python 3'), language_info=dict(name='python')), nbformat=4, nbformat_minor=0)

def prepare(folder, name, args, script, root=ROOT, note=''):
    folder = os.path.abspath(folder); jd = os.path.join(root, name)
    if os.path.exists(jd): raise SystemExit('%s exists: choose a new job name (jobs are never overwritten)' % jd)
    os.makedirs(jd)
    skip = lambda ti: None if ('__pycache__' in ti.name or ti.name.endswith('.pyc') or '/legacy' in ti.name or 'scripts/run_knit' in ti.name) else ti          # run_knit: 59 MB of git-ignored build output, no code reads it
    with tarfile.open(os.path.join(jd, 'code.tar'), 'w') as tf: tf.add(yk.SCRIPTS, arcname='scripts', filter=skip)
    items = [(f, os.path.join(folder, f)) for f in yk.INPUT_FILES if os.path.isfile(os.path.join(folder, f))]
    if script == 'stretch' and os.path.isfile(os.path.join(folder, 'stretch_state.pkl')):          # a resume carries the earlier steps' files (as yarn_kaggle.push)
        items += [(f, os.path.join(folder, f)) for f in sorted(os.listdir(folder)) if (f.startswith('axis_grip') and f.endswith('.csv')) or f in ('stretch_curve.csv', 'stretch_summary.json', 'material_coords.csv')]
    if script == 'fold': items += yk.fold_inputs(folder)
    yk._tar(os.path.join(jd, 'input.tar'), items)
    spec = dict(name=name, script=script, args=args, src=folder, needs_gpu='fire' in args, note=note, created=time.strftime('%Y-%m-%dT%H:%M:%S'))
    json.dump(spec, open(os.path.join(jd, 'job.json'), 'w'), indent=1)
    json.dump(notebook(name, spec), open(os.path.join(jd, 'run.ipynb'), 'w'), indent=1)
    return jd

def status(name, root=ROOT):
    jd = os.path.join(root, name); out = {}
    for f in ('status.json', 'DONE.json'):
        p = os.path.join(jd, f)
        if os.path.exists(p): out[f] = json.load(open(p))
    return out or dict(state='not started (no status.json yet)')

def fetch(name, to, root=ROOT):
    src = os.path.join(root, name, 'work')
    if not os.path.isdir(src): raise SystemExit('%s: no work folder yet' % src)
    if os.path.exists(to): raise SystemExit('%s exists: never overwritten' % to)
    shutil.copytree(src, to); json.dump(dict(colab_job=name, fetched=time.strftime('%Y-%m-%dT%H:%M:%S'), status=status(name, root)), open(os.path.join(to, 'colab.json'), 'w'), indent=1)
    return to

def main():
    a = sys.argv[1:]; root = a[a.index('--root') + 1] if '--root' in a else ROOT
    if len(a) >= 3 and a[0] == 'prepare':
        script = 'stretch' if '--stretch' in a else 'fold' if '--fold' in a else 'relax'
        print(prepare(a[1], a[2], a[a.index('--job') + 1].split(), script, root, a[a.index('--note') + 1] if '--note' in a else ''))
    elif len(a) >= 2 and a[0] == 'status': print(json.dumps(status(a[1], root), indent=1))
    elif len(a) >= 2 and a[0] == 'fetch': print(fetch(a[1], a[a.index('--to') + 1], root))
    else: sys.exit(__doc__)

if __name__ == '__main__': main()
