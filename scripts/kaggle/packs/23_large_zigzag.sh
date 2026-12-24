# Liu et al. 2010, C12-W12 at FULL panel size (12 courses x 12 wales; t-liu-24 has 6 x 6), one repeat = 24 x 24, free ends and flat course ends: bash scripts/kaggle/packs/23_large_zigzag.sh plan|push [more jobs for the same session: --run <folder> <lane> "<args>"]
# rule: REPORT_NOTES 24 Dec 21:35. Settings of t-liu-24-m4 (Ne 10, 22 / 16), arguments of pack 19
set -e
M=${1:?plan or push}; R=webui/results; A=()
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"
fold() { local d=$R/$1; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d; python - $d/shell_settings.json <<'PY'
import json, sys
s = json.load(open('webui/results/t-liu-24-m4/shell_settings.json')); b = lambda n: [(lambda r, k: r[k:] + r[:k])('1'*n + '2'*n, c if c <= n else 2*n - c) for c in range(2*n)]
assert b(6) == [''.join(map(str, r)) for r in s['matrix']]          # the same zigzag as the half-scale piece
s.update(matrix=[[int(c) for c in r] for r in b(12)], tiles=1, source_note='S13 24 Dec: Liu 2010 C12-W12 at full panel size; settings of t-liu-24-m4; REPORT_NOTES 24 Dec 21:35'); json.dump(s, open(sys.argv[1], 'w'), indent=1)
PY
A+=(--run $d shellfold "$F $2"); }
fold t-liufull-24-m5 ""; fold t-liufull-24-bc-m5 "--bar-ends course --bar-rows 2"
python scripts/kaggle/yarn_pack.py $M "${A[@]}" "${@:2}"
