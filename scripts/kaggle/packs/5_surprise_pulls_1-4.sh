# pulls of the surprise folds 1-4, two sessions: bash scripts/kaggle/packs/5_surprise_pulls_1-4.sh plan|push course|wale
# surprise-3 along the wales: its jaws would overlap (inner gap -1.75 mm before levelling; garter was refused at -0.34), so it gets the page's flat-end fold first; its wale pull follows from that fold
set -e
M=${1:?plan or push}; D=${2:?course or wale}
if [ "$D" = course ]; then python scripts/kaggle/packs/pulls_of_folds.py $M course t-surprise1-m5 t-surprise2-m5 t-surprise3-m5 t-surprise4-m5; exit; fi
W="--direction wale --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --step 0.02 --tear-frac 0.5 --accept-failed-source"
python scripts/kaggle/yarn_pack.py $M --run webui/results/pb-surprise1-wale-m5 stretch "$W" --run webui/results/pb-surprise2-wale-m5 stretch "$W" --run webui/results/pb-surprise4-wale-m5 stretch "$W" \
  --run webui/results/t-surprise3-bw-m5 shellfold "--ne 27 --tpi 16.6 --ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn --bar-ends wale --bar-rows 2"
