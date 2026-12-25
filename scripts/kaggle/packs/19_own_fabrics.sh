# the two auxetic fabrics that were really knitted for this project (Batch A: Pattern 1 and the Miura-ori), as cut pieces on the normal route, with a jersey control of the same size
# bash scripts/kaggle/packs/19_own_fabrics.sh plan|push folds|more|pulls [rounds]     rule, charts and predictions: REPORT_NOTES 24 Dec 03:45 and 03:50. Yarn and density = the page's defaults (Ne 10, 22 / 16): the density of the samples is not recorded
# folds (pushed 24 Dec 03:45): flat ends = second reading, Pattern 1 with free ends = main reading; more: control and Miura with free ends, Pattern 1 two repeats wide (24 x 40, may need a second session: --resume); pulls: Pattern 1 and controls ALONG THE WALES, Miura ALONG THE COURSES
set -e
M=${1:?plan or push}; R=webui/results; A=()
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"          # as packs 4 and 14
P="--solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds ${3:-100} --align --max-strain 40 --no-turns --accept-failed-source"          # as pack 12
new() { [ -f $1/kaggle.json ] && { echo "already pushed: $1"; exit 1; }; mkdir -p $1; }
fold() { local d=$R/$1; new $d; python - $d/shell_settings.json "$2" <<'PY'
import json, sys
a, b = '1'*10 + '2'*10, '2'*8 + '1'*10 + '2'*2; z = '1'*10 + '2'*10; turn = lambda s, k: s[-k:] + s[:-k] if k else s; p = ([a]*6 + [b]*6)*2
M = dict(pattern1=p, wide=[r*2 for r in p], miura=[turn(z, k if k <= 10 else 20 - k) for k in range(20)], jersey=['1'*20]*24, long=p*2, jerseylong=['1'*20]*48, miuralong=[turn(z, k if k <= 10 else 20 - k)*2 for k in range(20)])[sys.argv[2]]
s = json.load(open('webui/results/t-liu-24-m4/shell_settings.json')); s.update(matrix=[[int(c) for c in r] for r in M], tiles=1, source_note='S12 24 Dec: settings of t-liu-24-m4; own fabric as knitted (Batch A) or its jersey control; REPORT_NOTES 24 Dec 03:45')
json.dump(s, open(sys.argv[1], 'w'), indent=1)
PY
A+=(--run $d shellfold "$F $3"); }
pull() { local d=$R/$2; new $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$1/$x $d/; done; A+=(--run $d stretch "$3 $P"); }
W="--direction wale --step 0.02 --tear-frac 0.5"
case ${2:?folds, more or pulls} in
folds) fold t-patternone-24-bw-m5 pattern1 "--bar-ends wale --bar-rows 2"; fold t-jerseycontrol-24-bw-m5 jersey "--bar-ends wale --bar-rows 2"
   fold t-patternone-24-m5 pattern1 ""; fold t-miura-20-bc-m5 miura "--bar-ends course --bar-rows 2";;
more) fold t-patternonewide-24-m5 wide ""; fold t-jerseycontrol-24-m5 jersey ""; fold t-miura-20-m5 miura ""; pull t-random-12-bw-m4 pb-random-12-wale-bw-m4 "$W";;          # last job: idle core, the last empty uniaxial cell of the result table (refused from free ends, REPORT_NOTES 23 Dec 22:46)
control) pull t-jerseycontrol-24-m5 pb-jerseycontrol-24-wale-m5 "$W";;          # control of the main reading; pushed with pack 21 ends3 in one session: 19 plan control 300 prepares the folder, then 21 push ends3 --run <folder> stretch "<args printed by the plan>"
last) d=$R/t-patternonewide-24-m5-c; [ -e $d ] || { mkdir $d; for x in $R/t-patternonewide-24-m5/*; do case $x in *kaggle.json|*state.json) ;; *) cp -r $x $d/;; esac; done; }; new $d; A+=(--run $d fold "$F --resume")          # cut off by the 12 h limit: goes on from its checkpoint
   pull t-miura-20-m5 pb-miura-20-course-m5 "--direction course";;          # rule 24 Dec 03:50 point 5; push with 300 rounds
pulls)
   pull t-patternone-24-m5 pb-patternone-24-wale-m5 "$W"; pull t-patternone-24-bw-m5 pb-patternone-24-wale-bw-m5 "$W"; pull t-jerseycontrol-24-bw-m5 pb-jerseycontrol-24-wale-bw-m5 "$W"; pull t-miura-20-bc-m5 pb-miura-20-course-bc-m5 "--direction course";;
long) fold t-patternonelong-48-m5 long ""; fold t-jerseycontrollong-48-m5 jerseylong ""; fold t-miuralong-20-m5 miuralong "";;          # S13: twice as long ALONG THE PULL, so that cloth lies free between the jaws (rule REPORT_NOTES 24 Dec 23:55); cut off: --resume as "last"
longpull) L="--level-stages 0 --step 0.05"; pull t-patternonelong-48-m5-c pb-patternonelong-48-wale-l0 "--direction wale --tear-frac 0.5 $L"; pull t-miuralong-20-m5-c pb-miuralong-20-course-l0 "--direction course $L";;          # S13 25 Dec: the pulls of the long pieces (rule 24 Dec 23:55); push with 300; the jersey control follows when its fold is at rest
free) pull t-patternone-24-m5 pb-patternone-24-wale-l0 "$W --level-stages 0"; pull t-jerseycontrol-24-m5 pb-jerseycontrol-24-wale-l0 "$W --level-stages 0";;          # S13: main reading, free ends locked as they lie (rule REPORT_NOTES 24 Dec 21:30); push with 300
held) pull t-patternone-24-bw-m5 pb-patternone-24-wale-bw-l0 "$W --level-stages 0"; pull t-jerseycontrol-24-bw-m5 pb-jerseycontrol-24-wale-bw-l0 "$W --level-stages 0"          # S13: the levelling of the jaws let the flat ends fold up again; now locked as relaxed (rule REPORT_NOTES 24 Dec 21:20); push with 300
   pull t-jersey-12-bw-m5 pb-jersey-12-wale-bw-m5-r300 "$W";;          # T19 (rule 24 Dec 18:03)
esac
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
