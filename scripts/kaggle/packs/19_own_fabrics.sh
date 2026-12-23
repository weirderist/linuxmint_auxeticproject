# the two auxetic fabrics that were really knitted for this project (Batch A: Pattern 1 and the Miura-ori), as cut pieces on the normal route, with a jersey control of the same size: folds
# bash scripts/kaggle/packs/19_own_fabrics.sh plan|push     rule, charts and prediction: REPORT_NOTES 24 Dec 03:45. Yarn and density = the page's defaults (Ne 10, 22 / 16): the density of the samples is not recorded
# flat ends (--bar-ends) because the clamps of the measurement hold the ends flat; the third job is Pattern 1 with free ends (the natural shape)
set -e
M=${1:?plan or push}; R=webui/results; A=()
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"          # as packs 4 and 14
fold() { local d=$R/$1; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d; python - $d/shell_settings.json "$2" <<'PY'
import json, sys
a, b = '1'*10 + '2'*10, '2'*8 + '1'*10 + '2'*2; z = '1'*10 + '2'*10; turn = lambda s, k: s[-k:] + s[:-k] if k else s
M = dict(pattern1=([a]*6 + [b]*6)*2, miura=[turn(z, k if k <= 10 else 20 - k) for k in range(20)], jersey=['1'*20]*24)[sys.argv[2]]
s = json.load(open('webui/results/t-liu-24-m4/shell_settings.json')); s.update(matrix=[[int(c) for c in r] for r in M], tiles=1, source_note='S12 24 Dec: settings of t-liu-24-m4; own fabric as knitted (Batch A) or its jersey control; REPORT_NOTES 24 Dec 03:45')
json.dump(s, open(sys.argv[1], 'w'), indent=1)
PY
A+=(--run $d shellfold "$F $3"); }
fold t-patternone-24-bw-m5 pattern1 "--bar-ends wale --bar-rows 2"; fold t-jerseycontrol-24-bw-m5 jersey "--bar-ends wale --bar-rows 2"
fold t-patternone-24-m5 pattern1 ""; fold t-miura-20-bc-m5 miura "--bar-ends course --bar-rows 2"
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
