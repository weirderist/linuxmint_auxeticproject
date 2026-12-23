# surprise test, repeats after a refusal: wale pulls of fabrics 1 and 4 from their flat-end folds, flat-end fold of fabric 3 for its course pull: bash scripts/kaggle/packs/13_surprise_repeats.sh plan|push
# rules: REPORT_NOTES 22 Dec 16:35 and 17:55 (the page's own settings; a refused pull is folded again with flat ends)
set -e
M=${1:?plan or push}; R=webui/results
W="--direction wale --step 0.02 --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --tear-frac 0.5 --accept-failed-source"
F="--ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn --bar-rows 2"
A=()
for n in 1 4; do d=$R/pb-surprise$n-wale-bw-m5; mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/t-surprise$n-bw-m5/$x $d/; done
  A+=(--run $d stretch "$W"); done
mkdir -p $R/t-surprise3-bc-m5; cp $R/t-surprise3-m5/shell_settings.json $R/t-surprise3-bc-m5/
A+=(--run $R/t-surprise3-bc-m5 shellfold "--ne 27 --tpi 16.6 $F --bar-ends course")
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
