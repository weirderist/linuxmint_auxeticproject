# pulls of the surprise folds 5-8 and the flat-end folds after refusals (S11 23 Dec): bash scripts/kaggle/packs/7_surprise_pulls_5-8.sh plan|push a|b
# a = the five direct pulls that may be refused for overlapping jaws (a refusal ends in minutes), flat-end folds of surprise-1 and -4 (their wale pulls were refused), then the course pulls of 6 and 7
# b (after packs/6) = surprise-5 course from its flat-end fold (its jaws overlap by 1.62 mm: certain refusal) and flat-end folds of 5, 7, 8 for the wale pulls, then the pulls 6 wale and 8 course from their flat-end folds (inner gaps 0.91 and 1.04 mm before levelling; all used only after a refusal)
set -e
M=${1:?plan or push}; S=${2:?a or b}; R=webui/results
C="--direction course --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --accept-failed-source"
W="${C/course/wale} --step 0.02 --tear-frac 0.5"
F="--ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn --bar-rows 2 --bar-ends wale"
A=()
new() { mkdir -p $R/$1; [ -f $R/$1/kaggle.json ] && { echo "already pushed: $1"; exit 1; } || true; }
add() {  # fold, pull folder, arguments
  new $2; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $R/$2/; done
  A+=(--run $R/$2 stretch "$3"); }
flat() { new t-surprise$1-bw-m5; cp $R/t-surprise$1-m5/shell_settings.json $R/t-surprise$1-bw-m5/; A+=(--run $R/t-surprise$1-bw-m5 shellfold "--ne $2 --tpi $3 $F"); }  # number, count, twist
if [ "$S" = a ]; then add t-surprise8-m5 pb-surprise8-course-m5 "$C"; for i in 5 6 7 8; do add t-surprise$i-m5 pb-surprise$i-wale-m5 "$W"; done
  flat 1 23 15.3; flat 4 15 15.1; for i in 6 7; do add t-surprise$i-m5 pb-surprise$i-course-m5 "$C"; done
else add t-surprise5-bc-m5 pb-surprise5-course-bc-m5 "$C"; flat 5 26 17.3; flat 7 11 11.9; flat 8 24 16.2
  add t-surprise6-bw-m5 pb-surprise6-wale-bw-m5 "$W"; add t-surprise8-bc-m5 pb-surprise8-course-bc-m5 "$C"; fi
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
