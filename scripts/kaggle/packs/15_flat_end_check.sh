# a) last pulls of the surprise test (3 courses, 7 wales, from their flat-end folds) + two folds of b); b) FLAT-END CHECK: the same fabric with free and with flat ends: bash scripts/kaggle/packs/15_flat_end_check.sh plan|push a|b|c|d (c, d = the pulls of these folds)
# rule: REPORT_NOTES 23 Dec 16:01 (fixed before any of these folds). The eight final values are not replaced by it.
set -e
M=${1:?plan or push}; R=webui/results
P="--solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns"
F="--ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn --bar-rows 2"
A=()
new() { mkdir -p $1; [ -f $1/kaggle.json ] && { echo "already pushed: $1"; exit 1; }; return 0; }
pull() { local d=$R/$2; new $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $d/; done; A+=(--run $d stretch "$3"); }
flat() { local d=$R/$2; new $d; cp $R/$1/shell_settings.json $d/; A+=(--run $d shellfold "$4 $F --bar-ends $3"); }
case ${2:?a, b, c, d or e} in
a) pull t-surprise3-bc-m5 pb-surprise3-course-bc-m5 "--direction course $P --accept-failed-source"
   pull t-surprise7-bw-m5 pb-surprise7-wale-bw-m5 "--direction wale --step 0.02 --tear-frac 0.5 $P"
   flat t-surprise2-m5 t-surprise2-bw-m5 wale "--ne 15 --tpi 15.1"; flat t-seed-12-m5 t-seed-12-bw-m5 wale "--ne 10.0";;
b) flat t-jersey-12-m4 t-jersey-12-bw-m5 wale "--ne 10.0"; flat t-rib-12-m5 t-rib-12-bw-m5 wale "--ne 10.0"
   flat t-seed-12-m5 t-seed-12-bc-m5 course "--ne 10.0"; flat t-rib-12-m5 t-rib-12-bc-m5 course "--ne 10.0";;
c) W="--direction wale --step 0.02 --tear-frac 0.5 $P --accept-failed-source"; C="--direction course $P --accept-failed-source"
   pull t-jersey-12-bw-m5 pb-jersey-12-wale-bw-m5 "$W"; pull t-rib-12-bw-m5 pb-rib-12-wale-bw-m5 "$W"; pull t-rib-12-bc-m5 pb-rib-12-course-bc-m5 "$C"; pull t-seed-12-bc-m5 pb-seed-12-course-bc-m5 "$C";;
d) W="--direction wale --step 0.02 --tear-frac 0.5 $P --accept-failed-source"; pull t-surprise2-bw-m5 pb-surprise2-wale-bw-m5 "$W"; pull t-seed-12-bw-m5 pb-seed-12-wale-bw-m5 "$W"
   pull t-anas-24-w-m4 pb-anas-24-w-wale-m4-r300 "${W/--rounds 100/--rounds 300}";;          # S12: on an idle core, THE SIGN (REPORT_NOTES 23 Dec 20:36): 1 of 33 steps settled with 100 rounds
e) pull t-jersey-12-bw-m5 pb-jersey-12-wale-bw-m5-r300 "--direction wale --step 0.02 --tear-frac 0.5 ${P/--rounds 100/--rounds 300} --accept-failed-source";;          # T19, S13: rule REPORT_NOTES 24 Dec 18:03
esac
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
