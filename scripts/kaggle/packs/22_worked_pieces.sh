# THE LAST PHYSICS RUN: the eight standard cells once more, treated as in a laboratory (stretched ACROSS the later pull to 0.3, let go, relaxed, then tested) with friction 0.36 and the law that holds (ipc). It adds a column to the main table; no default changes
# bash scripts/kaggle/packs/22_worked_pieces.sh plan|push work (6 short pulls, 1 h) | release (6 relaxations, 1 h; after the fetch of work) | test1, test2 (8 pulls to the first break, 5 h; after the fetch of release)     rule: REPORT_NOTES 24 Dec 08:43
# release: the side turns are left out, as in the pulls before and after it (cut sides); t-worked-* (first try, 24 Dec 09:53) is VOID, its start had torn side turns: the folders are t-worked2-*
# jersey along the courses and garter along the wales cannot be worked (ends held flat by bars): they show the effect of the friction law alone. The stretch 0.3 is UNSOURCED (Singal, SI p. 17: "briefly stretched in their transverse direction") and is not varied
# test1 = the cells that were at rest on 24 Dec 18:50, with the two relaxations that had reached 2000 rounds first (go on to 6000, new folders t-worked2-*-c); test2 = the pulls of those two. Rule REPORT_NOTES S13 24 Dec 18:50
set -e
M=${1:?plan or push}; S=${SRC:-webui/results}; R=${RES:-webui/results}; PY=${PY:-python}; YP=${YP:-scripts/kaggle/yarn_pack.py}; A=()
P="--solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --align --no-turns --accept-failed-source --friction-law ipc --mu 0.36 --stop-at-break"
F="--ne 10.0 --outer 2000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges cutsides --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --friction-law ipc --mu 0.36 --resume"
new() { [ -f $1/kaggle.json ] && { echo "already pushed: $1"; exit 1; }; mkdir -p $1; }
take() { for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $1/$x $2/; done; }
dir() { [ $1 = course ] && echo "--direction course --rounds ${2:-100}" || echo "--direction wale --step 0.02 --tear-frac 0.5 --rounds ${2:-300} --level-rounds 100"; }
# name | fold it starts from | worked along | tested along
LATE="seed-wale jersey-wale"          # not at rest after 2000 rounds
if [ $2 = test1 ]; then for n in $LATE; do d=$R/t-worked2-$n-c; if [ ! -e $d ]; then mkdir $d; for x in $R/t-worked2-$n/*; do case $x in *kaggle.json|*state.json|*relax.log) ;; *) cp -r $x $d/;; esac; done; $PY - $d <<'PY'
import json, sys, numpy as np
d = sys.argv[1]; f = d + '/fold_checkpoint.npz'
with np.load(f) as z: q = {k: z[k] for k in z.files}
assert str(q['phase']) == 'done' and int(q['k']) == 2000, (q['phase'], q['k'])
q['phase'] = np.array('final'); q['continuation_note'] = np.array('S13 24 Dec: stopped at the cap of 2000 rounds, goes on to 6000, nothing else changed'); np.savez(f, **q)
g = d + '/fold_source.json'; s = json.load(open(g)); s['args']['outer'] = 6000; s.setdefault('continuations', []).append(dict(src=d[:-2], outer=6000, note='round cap')); json.dump(s, open(g, 'w'), indent=1)
PY
  fi; new $d; A+=(--run $d fold "${F/--outer 2000/--outer 6000}"); done; fi
CELLS="seed-wale:t-seed-12-m5:course:wale seed-course:t-seed-12-m5:wale:course rib-wale:t-rib-12-m5:course:wale rib-course:t-rib-12-m5:wale:course jersey-wale:t-jersey-12-bc-m5:course:wale garter-course:t-garter-12-bw-m4:wale:course"
for c in $CELLS; do IFS=: read n f w t <<< "$c"
  case ${2:?work, release, test1 or test2} in
  work) d=$R/x-work-$n; new $d; take $S/$f $d; A+=(--run $d stretch "$(dir $w 100) $P --max-strain 0.3");;
  release) d=$R/t-worked2-$n; [ -e $d ] || $PY scripts/tools/release_start.py $S/$f $R/x-work-$n $d 2000; new $d; A+=(--run $d fold "$F");;
  test1|test2) f=$R/t-worked2-$n; case " $LATE " in *" $n "*) [ $2 = test1 ] && continue; f=$f-c;; *) [ $2 = test2 ] && continue;; esac; d=$R/pb-worked-$n; new $d; take $f $d; A+=(--run $d stretch "$(dir $t) $P --max-strain 40");;
  esac; done
[ $2 = test1 ] && for c in jersey-course:t-jersey-12-bc-m5:course garter-wale:t-garter-12-bw-m4:wale; do IFS=: read n f t <<< "$c"; d=$R/pb-ipc36-$n; new $d; take $S/$f $d; A+=(--run $d stretch "$(dir $t) $P --max-strain 40"); done
$PY $YP $M "${A[@]}"
