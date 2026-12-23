# flat-end folds for the two auxetic pulls whose clamps would overlap (Liu along the courses = the published curve, Liu et al. 2010 Fig. 6; Anas original along the wales), and the two pulls of the random piece on the cores that would idle
# bash scripts/kaggle/packs/14_liu_anas_flat_random.sh plan|push
set -e
M=${1:?plan or push}; R=webui/results
F="--outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8 --bar-rows 2"
C="--direction course --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --accept-failed-source"
W="${C/--direction course/--direction wale} --step 0.02 --tear-frac 0.5"
for j in t-liu-24-m4:t-liu-24-bc-m4 t-anas-24-o-m4:t-anas-24-o-bw-m4; do d=$R/${j#*:}; mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; cp $R/${j%:*}/shell_settings.json $d/; done
for n in course wale; do d=$R/pb-random-12-$n-m4; mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/t-random-12-m4/$x $d/; done; done
python scripts/kaggle/yarn_pack.py $M --run $R/t-liu-24-bc-m4 shellfold "--ne 10.0 $F --bar-ends course" --run $R/t-anas-24-o-bw-m4 shellfold "--ne 36.91 --tpi 18 $F --bar-ends wale" --run $R/pb-random-12-course-m4 stretch "$C" --run $R/pb-random-12-wale-m4 stretch "$W"
