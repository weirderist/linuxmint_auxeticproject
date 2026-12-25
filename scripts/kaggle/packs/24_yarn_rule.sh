# K's yarn rule ON (stretched areas of the fabric give yarn, compressed areas collect it: shell_fold --gain, sign -1), at three strengths fixed beforehand; the present folds (gain 0) stay and are the comparison
# bash scripts/kaggle/packs/24_yarn_rule.sh plan|push p1|miura [pull]          pull = the pulls of the three folds with the very arguments of the pull at gain 0 (read from its kaggle.json); with miura the long jersey control goes on in the fourth core (pack 19 long)          rule: REPORT_NOTES 25 Dec 10:16. Everything else exactly as pack 19 (Pattern 1 with free ends, Miura-ori with flat course ends: the pieces that could be pulled)
set -e
M=${1:?plan or push}; R=webui/results; A=()
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"
case ${2:?p1 or miura} in p1) s=t-patternone-24-m5; X=""; p=pb-patternone-24-wale-l0;; miura) s=t-miura-20-bc-m5; X="--bar-ends course --bar-rows 2"; p=pb-miura-20-course-bc-m5;; esac
if [ "$3" = pull ]; then P=$(python -c "import json; print(' '.join(json.load(open('$R/$p/kaggle.json'))['jobs'][0]['args']))")
  for g in 1 3 6; do d=$R/$p-gain$g; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d
    for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$s-gain$g/$x $d/; done; A+=(--run $d stretch "$P"); done
  if [ $2 = miura ]; then j=$R/t-jerseycontrollong-48-m5; d=$j-c; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; [ -e $d ] || { mkdir $d; for x in $j/*; do case $x in *kaggle.json|*state.json) ;; *) cp -r $x $d/;; esac; done; }; A+=(--run $d fold "$F --gain 0 --resume"); fi
else
for g in 1 3 6; do d=$R/$s-gain$g; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d; cp $R/$s/shell_settings.json $d/; A+=(--run $d shellfold "$F --gain $g --sign -1 $X"); done; fi
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
