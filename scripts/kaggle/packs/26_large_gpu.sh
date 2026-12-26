# LARGE folding pieces: Pattern 1 36 x 40, Miura-ori 40 x 40, jersey 36 x 40. bash scripts/kaggle/packs/26_large_gpu.sh plan|push guide|cpu|final|pull [p1 miura jersey]          rule: REPORT_NOTES 25 Dec 10:38 and 10:46
# cpu = the whole fold on the CPU with the production solver, as insurance (rule 25 Dec, evening; folders ...-cpu)
# guide = the guided fold alone (FIRE), in one GPU session with two cards (the quota counts the session once): two pieces at a time, the third when a card is free, at most 11.5 h, ended after ONE round of the final relaxation (--outer 1), so that the checkpoint stands behind the last stage
# S15 26 Dec: the GPU guide was judged NOT usable, so pull reads the CPU folds (-cpu)
# final = goes on from there on the CPU (pn) to rest; pull = first part to 0.5, step 0.02 up to 0.1, then 0.05, jaws locked as the fabric lies, same steps for all; going on to higher strain: --resume with a higher --max-strain
set -e
M=${1:?plan or push}; W=${2:?guide, final or pull}; shift 2; R=webui/results; A=()
F="--ne 10.0 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"
P="--level-stages 0 --max-strain 0.5 --step 0.05 --start-step 0.02 --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 300 --align --no-turns --accept-failed-source"
for n in ${*:-p1 miura jersey}; do case $n in p1) s=t-patternone-36x40-m5; a=wale;; miura) s=t-miura-40-m5; a=course;; jersey) s=t-jerseycontrol-36x40-m5; a=wale;; jersey-course) s=t-jerseycontrol-36x40-m5; a=course;; esac          # jersey-course: for pull only (jersey at both sizes, K 25 Dec)
  case $W in guide) d=$R/$s;; cpu) d=$R/$s-cpu;; final) d=$R/$s-c;; pull) d=$R/pb-${s#t-}-$a-l0;; esac; [ -f $d/kaggle.json ] && ! grep -q '"state": "push failed"' $d/kaggle.json && { echo "already pushed: $d"; exit 1; }; mkdir -p $d
  case $W in
  guide|cpu) python - $d/shell_settings.json $n <<'PY'
import json, sys
s = json.load(open('webui/results/t-patternone-24-m5/shell_settings.json')); m = [''.join(map(str, r)) for r in s['matrix']]; z = '1'*10 + '2'*10; turn = lambda k: z[-k:] + z[:-k] if k else z
M = dict(p1=[r*2 for r in m[:12]]*3, jersey=['1'*40]*36, miura=[turn(k if k <= 10 else 20 - k)*2 for k in range(20)]*2)[sys.argv[2]]
s.update(matrix=[[int(c) for c in r] for r in M], tiles=1, source_note='S13 25 Dec: large piece, guide on the GPU; settings of t-patternone-24-m5'); json.dump(s, open(sys.argv[1], 'w'), indent=1)
PY
    if [ $W = cpu ]; then A+=(--run $d shellfold "$F --solver lbfgs --outer 6000"); else A+=(--run $d shellfold "$F --solver fire --outer 1"); fi;;
  final) for x in fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_stage_log.csv meta.json shell.npz shell_path.npz shell_settings.json; do cp $R/$s/$x $d/; done; cp -r $R/$s/shellrun $d/; python - $d <<'PY'
import json, sys, numpy as np
f = sys.argv[1] + '/fold_checkpoint.npz'
with np.load(f) as z: q = {k: z[k] for k in z.files}
assert int(q['stage_done']) > 0 and str(q['phase']) in ('done', 'final'), (q['phase'], q['stage_done'])
q['phase'] = np.array('final'); q['k'] = np.array(len(json.loads(str(q['elog'])))); q['continuation_note'] = np.array('S13 25 Dec: guide on the GPU (FIRE), goes on with pn on the CPU'); np.savez(f, **q)
g = sys.argv[1] + '/fold_source.json'; s = json.load(open(g)); s['args']['outer'] = 6000; json.dump(s, open(g, 'w'), indent=1)
PY
    A+=(--run $d fold "$F --solver lbfgs --outer 6000 --resume");;
  pull) for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$s-cpu/$x $d/; done; A+=(--run $d stretch "--direction $a $P");;
  esac; done
H=12; C=--cpu; [ $W = guide ] && { H=11.5; C=; }
if [ ${#A[@]} = 4 ]; then set -- python scripts/kaggle/yarn_kaggle.py push "${A[1]}" $C --hours $H --${A[2]} --job f "${A[3]}"; if [ $M = push ]; then "$@"; else echo "$@"; fi          # one piece alone: a pack needs two
else python scripts/kaggle/yarn_pack.py $M "${A[@]}" --hours $H; fi
