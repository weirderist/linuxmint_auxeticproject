# are the wale pulls settled at 100 rounds a step? garter, seed and rib wale again with 300 rounds (same start: --level-rounds 100), and the wale pull of surprise-3 from its flat-end fold: bash scripts/kaggle/packs/8_wale_convergence.sh plan|push
# rule, written before the runs: REPORT_NOTES 23 Dec 03:00
set -e
M=${1:?plan or push}; R=webui/results
W="--direction wale --step 0.02 --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --align --max-strain 40 --no-turns --tear-frac 0.5"
A=()
add() {  # source folder, pull folder, arguments
  mkdir -p $R/$2; [ -f $R/$2/kaggle.json ] && { echo "already pushed: $2"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $R/$2/; done
  A+=(--run $R/$2 stretch "$3"); }
add t-garter-12-bw-m4 pb-garter-12-wale-bw-m5-r300 "$W --rounds 300 --level-rounds 100 --accept-failed-source"
add t-seed-12-m5 pb-seed-12-wale-m5-r300 "$W --rounds 300 --level-rounds 100 --accept-failed-source"
add t-rib-12-m5 pb-rib-12-wale-m5-r300 "$W --rounds 300 --level-rounds 100 --accept-failed-source"
add t-surprise3-bw-m5 pb-surprise3-wale-bw-m5 "$W --rounds 100 --accept-failed-source"
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
