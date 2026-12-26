# ROLLER JAWS: the clamped rows slide freely across the pull, so that folded ends can open too. bash scripts/kaggle/packs/27_roller_jaws.sh plan|push small|p1|control          rule: REPORT_NOTES 26 Dec, S15
# small = mechanical check on two small real pieces, no ratio is read; p1 = the long Pattern 1 alone; control = its unpulled twin and the long jersey; cut off at 12 h: --resume in the same folder
set -e
M=${1:?plan or push}; W=${2:?small, p1 or control}; R=webui/results; A=()
P="--roller --level-stages 0 --direction wale --step 0.05 --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --align --no-turns --accept-failed-source"
pull() { local d=$R/$2; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $d/; done; A+=(--run $d stretch "$P $3"); }
FULL="--rounds 1200 --settle-tries 30 --max-strain 0.5"; H=12
case $W in
small) H=3; pull t-patternone-24-m5 pr-check-patternone-24 "--rounds 300 --max-strain 0.1"; pull t-jersey-12-m4 pr-check-jersey-12 "--rounds 300 --max-strain 0.3";;
p1) pull t-patternonelong-48-m5-c pr-patternonelong-48-wale "$FULL";;
control) pull t-patternonelong-48-m5-c pr-patternonelong-48-wale-twin "$FULL --no-pull"; pull t-jerseycontrollong-48-m5-c pr-jerseycontrollong-48-wale "$FULL";;
esac
if [ ${#A[@]} = 4 ]; then set -- python scripts/kaggle/yarn_kaggle.py push "${A[1]}" --cpu --hours $H --stretch --job s "${A[3]}"; if [ $M = push ]; then "$@"; else echo "$@"; fi
else python scripts/kaggle/yarn_pack.py $M "${A[@]}" --hours $H; fi
