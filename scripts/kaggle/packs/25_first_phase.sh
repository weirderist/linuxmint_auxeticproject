# "every fabric widens first in at least one direction" (K's thesis): the pulls that are missing. First part of the pull only (to 0.5), from the relaxed, curled piece, jaws locked as the fabric lies, step 0.02, 300 rounds
# bash scripts/kaggle/packs/25_first_phase.sh plan|push small|large          criterion: REPORT_NOTES 25 Dec 10:18, list: 10:20. Judge: python scripts/tools/auxetic_phase.py --mean webui/results/ph-*
set -e
M=${1:?plan or push}; R=webui/results; A=()
P="--step 0.02 --max-strain 0.5 --level-stages 0 --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 300 --align --no-turns --accept-failed-source"
pull() { local d=$R/ph-$2-$3; grep -qs "\"state\": \"push failed\"" $d/kaggle.json || { [ ! -f $d/kaggle.json ] || { echo "already pushed: $d"; exit 1; }; }; mkdir -p $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $d/; done; A+=(--run $d stretch "--direction $3 ${P/--rounds 300/--rounds ${4:-300}}"); }
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"          # as pack 19
on() { local d=$R/$1-c; [ ! -f $d/kaggle.json ] || { echo "already pushed: $d"; exit 1; }; [ -e $d ] || { mkdir $d; for x in $R/$1/*; do case $x in *kaggle.json|*state.json) ;; *) cp -r $x $d/;; esac; done; }; A+=(--run $d fold "$F --resume"); }
case ${2:?small or large} in
small) for n in 1 4 5 6 7 8; do pull t-surprise$n-m5 surprise$n wale; done; pull t-random-12-m4 random wale
   pull t-garter-12-bw-m4 garter-flat wale 600          # garter overlaps along the wales as relaxed; its flat-end pull widened by 12 % with only 40 % of the steps settled
   pull t-garter-12-m5 garter course; pull t-random-12-m4 random course; for n in 1 3 4 6 7 8; do pull t-surprise$n-m5 surprise$n course; done;;
large) on t-patternonelong-48-m5; on t-miuralong-20-m5          # S13 25 Dec: a session has 4 cores, so the two long pieces that were cut off (pack 19 long, rule 24 Dec 23:55) go on beside the pulls
   pull t-patternonewide-24-m5-c patternonewide course; pull t-liufull-24-m5 liufull wale; pull t-miura-20-m5 miura wale;;
esac
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
