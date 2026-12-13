"""colab_job.py (2026-12-13, Colab lane through Google Drive): prepare writes code.tar / input.tar / job.json / run.ipynb into a job folder; the notebook's
runner cell (run here on the CPU with the Drive path replaced by a temporary folder) runs a tiny stretch test with its output in NAME/work, writes
status.json and DONE.json, and resumes with --resume when run again after a checkpoint; fetch copies work/ to a new folder and never overwrites.
Run: python tests/test_colab_job.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts', 'colab'))
import colab_job as cj
R = 0.13; n = 41; y = np.linspace(0, 10.0, n)
with tempfile.TemporaryDirectory() as d:
    src = os.path.join(d, 'fold'); os.makedirs(src); root = os.path.join(d, 'drive'); os.makedirs(root)
    A = np.vstack([np.c_[np.full(n, c), np.c_[np.full(n, x0), y, np.zeros(n)]] for c, x0 in enumerate((0.0, 1.0))])
    for f in ('relaxed_axis.csv', 'fab_axis.csv'): np.savetxt(os.path.join(src, f), A, delimiter=',', header='course,x,y,z', comments='')
    np.savetxt(os.path.join(src, 'relaxed_l0.csv'), np.vstack([np.c_[np.full(n - 1, c), np.arange(n - 1), np.full(n - 1, y[1])] for c in range(2)]), delimiter=',', header='course,seg,l0', comments='')
    json.dump(dict(R=R, W=1.0, C=1.0, structure=dict(W=1.0, C=1.0)), open(os.path.join(src, 'meta.json'), 'w'))
    args = '--contact-outer off --settle 2 --settle-tries 1 --rounds 2 --step 0.01 --max-strain 0.02 --no-corotate'
    np.savez(os.path.join(src, 'fold_checkpoint.npz'), x=np.zeros(1))          # every stretch input carries its fold's checkpoint: that alone is no resume
    jd = cj.prepare(src, 'toy', args.split(), 'stretch', root, 'test job')
    assert sorted(os.listdir(jd)) == ['code.tar', 'input.tar', 'job.json', 'run.ipynb'], os.listdir(jd)
    nb = json.load(open(os.path.join(jd, 'run.ipynb'))); code = ''.join(nb['cells'][2]['source'])
    assert "drive.mount('/content/drive')" in ''.join(nb['cells'][1]['source']) and "/content/drive/MyDrive/colab_jobs/toy" in code and nb['metadata']['accelerator'] == 'GPU'
    try: cj.prepare(src, 'toy', [], 'stretch', root); raise AssertionError('overwrote a job')
    except SystemExit: pass
    run = code.replace('/content/drive/MyDrive/colab_jobs/toy', jd.replace('\\', '/')).replace("CODE = '/content/code'", "CODE = %r" % os.path.join(d, 'code').replace('\\', '/'))
    r = subprocess.run([sys.executable, '-c', run], capture_output=True, text=True, timeout=900); assert r.returncode == 0, r.stdout[-800:] + r.stderr[-1500:]
    st = cj.status('toy', root); assert st['DONE.json']['rc'] == 0 and st['status.json']['state'] == 'done', st
    assert os.path.exists(os.path.join(jd, 'work', 'stretch_curve.csv')) and 'resume=False' in open(os.path.join(jd, 'work', 'relax.log')).read()
    os.remove(os.path.join(jd, 'DONE.json'))          # a second Run all after a cut-off session: resumes from the checkpoint in work/
    r = subprocess.run([sys.executable, '-c', run], capture_output=True, text=True, timeout=900); assert r.returncode == 0, r.stdout[-800:] + r.stderr[-1500:]
    assert 'resume=True' in open(os.path.join(jd, 'work', 'relax.log')).read()
    to = os.path.join(d, 'res'); cj.fetch('toy', to, root); assert os.path.exists(os.path.join(to, 'stretch_curve.csv')) and json.load(open(os.path.join(to, 'colab.json')))['colab_job'] == 'toy'
    try: cj.fetch('toy', to, root); raise AssertionError('fetch overwrote')
    except SystemExit: pass
print('ALL OK')
