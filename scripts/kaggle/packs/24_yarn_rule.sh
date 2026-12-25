# K's yarn rule ON (stretched areas of the fabric give yarn, compressed areas collect it: shell_fold --gain, sign -1), at three strengths fixed beforehand; the present folds (gain 0) stay and are the comparison
# bash scripts/kaggle/packs/24_yarn_rule.sh plan|push p1|miura          rule: REPORT_NOTES 25 Dec 10:16. Everything else exactly as pack 19 (Pattern 1 with free ends, Miura-ori with flat course ends: the pieces that could be pulled)
set -e
M=${1:?plan or push}; R=webui/results; A=()
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"
case ${2:?p1 or miura} in p1) s=t-patternone-24-m5; X="";; miura) s=t-miura-20-bc-m5; X="--bar-ends course --bar-rows 2";; esac
for g in 1 3 6; do d=$R/$s-gain$g; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d; cp $R/$s/shell_settings.json $d/; A+=(--run $d shellfold "$F --gain $g --sign -1 $X"); done
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
