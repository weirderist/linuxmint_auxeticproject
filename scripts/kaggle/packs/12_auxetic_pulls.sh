# the auxetic patterns pulled to the first yarn break (24 x 24, closed edges): Anas in the paper's orientation along the courses (= Fig. 14 of the paper), Anas transposed both ways, Liu along the wales
# bash scripts/kaggle/packs/12_auxetic_pulls.sh plan|push     rule, written before the runs: REPORT_NOTES 23 Dec 07:41. A pull cut off by the 12 h limit is continued (--resume). Liu along the courses and Anas original along the wales need flat ends first (inner gaps 0.22 and 0.85 mm)
set -e
M=${1:?plan or push}; R=webui/results
C="--direction course --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --accept-failed-source"
W="${C/--direction course/--direction wale} --step 0.02 --tear-frac 0.5"
A=()
add() { mkdir -p $R/$2; [ -f $R/$2/kaggle.json ] && { echo "already pushed: $2"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $R/$2/; done
  A+=(--run $R/$2 stretch "$3"); }
add t-anas-24-o-m4 pb-anas-24-o-course-m4 "$C"
add t-anas-24-w-m4 pb-anas-24-w-wale-m4 "$W"
add t-anas-24-w-m4 pb-anas-24-w-course-m4 "$C"
add t-liu-24-m4 pb-liu-24-wale-m4 "$W"
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
