# S12 23 Dec 22:50, first free slot: a) pulls that are ready: Liu 24 x 24 along the courses from its flat-end fold (THE published auxetic curve, Liu et al. 2010 Fig. 6: -0.50 at 0.33), Anas original along the wales from its flat-end fold,
# Singal's garter 24 x 24 in both directions; b) his jersey and seed 24 x 24 relaxed on (cut off by the 12 h limit; --resume, same arguments), and the random piece folded again with flat wale ends (its clamps overlapped by 0.72 mm)
# bash scripts/kaggle/packs/17_liu_course_garter24.sh plan|push a|b     rules: REPORT_NOTES 23 Dec 07:41 (Liu, Anas) and 07:15 (Singal's fabric; his rib 24 x 24 is left out: it stopped on the solver tolerance, not at rest)
set -e
M=${1:?plan or push}; R=webui/results; A=()
new() { mkdir -p $1; [ -f $1/kaggle.json ] && { echo "already pushed: $1"; exit 1; }; return 0; }
pull() { local d=$R/$2; new $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $d/; done; A+=(--run $d stretch "$3"); }
on() { local d=$R/$1-c; new $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_stage_log.csv meta.json shell.npz shell_path.npz shell_settings.json state.json; do cp $R/$1/$x $d/; done; cp -r $R/$1/shellrun $d/; A+=(--run $d fold "$2"); }
case ${2:?a or b} in
a) L="--direction course --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --accept-failed-source"          # as pack 12
   S="--step 0.02 --solver pn --corot-blend 1e-9,1e-2 --bend-scale 0.002522 --contact-outer 1.0 --contact-law neckar --grip 3.0 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --max-force 23.226 --accept-failed-source"          # as pack 11, 24 stitches
   pull t-liu-24-bc-m4 pb-liu-24-course-bc-m4 "$L"; pull t-anas-24-o-bw-m4 pb-anas-24-o-wale-bw-m4 "${L/--direction course/--direction wale} --step 0.02 --tear-frac 0.5"
   pull t-garter-24-sf pb-garter-24-course-sf "--direction course $S"; pull t-garter-24-sf pb-garter-24-wale-sf "--direction wale $S";;
b) F="--ne 1.5 --bend-scale 0.002522 --contact-outer 1.0 --ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn"
   on t-jersey-24-sf "$F --length-ratio 0.8757 --resume"; on t-seed-24-sf "$F --length-ratio 0.9161 --resume"
   d=$R/t-random-12-bw-m4; new $d; cp $R/t-random-12-m4/shell_settings.json $d/
   A+=(--run $d shellfold "--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --bar-ends wale --bar-rows 2");;
esac
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
