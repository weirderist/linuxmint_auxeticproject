# pulls of the surprise folds 5-8, two sessions, after packs/6 is judged (S11 23 Dec): bash scripts/kaggle/packs/7_surprise_pulls_5-8.sh plan|push a|b
# a = surprise-8 course and surprise-6 wale as they are (first: a refusal for overlapping jaws ends in minutes), surprise-7 both; then, queued, 8 course and 6 wale from their flat-end folds (used only if the direct pull was refused)
# b = surprise-5 course from its flat-end fold (its jaws overlap by 1.62 mm: certain refusal), surprise-5 wale, surprise-6 course, surprise-8 wale
set -e
M=${1:?plan or push}; S=${2:?a or b}; R=webui/results
C="--direction course --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --accept-failed-source"
W="${C/course/wale} --step 0.02 --tear-frac 0.5"
A=()
add() {  # fold, pull folder, arguments
  mkdir -p $R/$2; [ -f $R/$2/kaggle.json ] && { echo "already pushed: $2"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $R/$2/; done
  A+=(--run $R/$2 stretch "$3"); }
if [ "$S" = a ]; then add t-surprise8-m5 pb-surprise8-course-m5 "$C"; add t-surprise6-m5 pb-surprise6-wale-m5 "$W"; add t-surprise7-m5 pb-surprise7-course-m5 "$C"; add t-surprise7-m5 pb-surprise7-wale-m5 "$W"
  add t-surprise8-bc-m5 pb-surprise8-course-bc-m5 "$C"; add t-surprise6-bw-m5 pb-surprise6-wale-bw-m5 "$W"
else add t-surprise5-bc-m5 pb-surprise5-course-bc-m5 "$C"; add t-surprise5-m5 pb-surprise5-wale-m5 "$W"; add t-surprise6-m5 pb-surprise6-course-m5 "$C"; add t-surprise8-m5 pb-surprise8-wale-m5 "$W"; fi
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
