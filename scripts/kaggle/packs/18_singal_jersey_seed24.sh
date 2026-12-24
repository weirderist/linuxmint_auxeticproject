# after 17 b: Singal's own jersey and seed 24 x 24 in both directions, from the folds that were relaxed on (t-*-24-sf-c); the jersey is also the control of THE SIGN (K 23 Dec 20:08). Push only when both folds are at rest
# (relax.log: no "solver passes 0 (" in the last rounds). bash scripts/kaggle/packs/18_singal_jersey_seed24.sh plan|push     rule: REPORT_NOTES 23 Dec 07:15; judge only after the zero of strain is fixed
# ON HOLD since 24 Dec 04:42: the contact of his yarn is set 1.05 to 1.5 times too stiff in these folds (REPORT_NOTES); fixed 24 Dec 05:54; fold again with pack 10 (sf2), then pull THOSE folds
set -e
M=${1:?plan or push}; R=webui/results; A=()
S="--step 0.02 --solver pn --corot-blend 1e-9,1e-2 --bend-scale 0.002522 --contact-outer 1.0 --contact-law neckar --grip 3.0 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --max-force 23.226 --accept-failed-source"          # as pack 11, 24 stitches
for p in jersey seed; do for D in course wale; do d=$R/pb-$p-24-$D-sf; mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/t-$p-24-sf-c/$x $d/; done
  A+=(--run $d stretch "--direction $D $S"); done; done
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
