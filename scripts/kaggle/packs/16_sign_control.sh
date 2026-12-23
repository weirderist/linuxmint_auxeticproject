# SIGN CONTROL (K 23 Dec 20:08: jersey must read PPR, an auxetic fabric NPR): plain jersey 24 x 24 with the yarn and densities of Anas, folded exactly like t-anas-24-o-m4 (free ends; and flat course ends in case the clamps overlap);
# beside it Anas pulled on to the first yarn break (--resume) and Liu along the wales with 300 rounds a step (no step of the 100-round run settled)
# bash scripts/kaggle/packs/16_sign_control.sh plan|push     rule and expectation: REPORT_NOTES 23 Dec, "SIGN CONTROL"
set -e
M=${1:?plan or push}; R=webui/results
F="--ne 36.91 --tpi 18 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"
C="--direction course --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --accept-failed-source"
W="${C/--direction course/--direction wale} --step 0.02 --tear-frac 0.5"; W="${W/--rounds 100/--rounds 300}"
new() { mkdir -p $1; [ -f $1/kaggle.json ] && { echo "already pushed: $1"; exit 1; }; return 0; }
for d in t-jersey-24-anas-m4 t-jersey-24-anas-bc-m4; do new $R/$d; python -c "import json,sys; s=json.load(open('$R/t-anas-24-o-m4/shell_settings.json')); s.update(matrix=[[1]*12]*12, source_note='S12 23 Dec: SIGN CONTROL, settings of t-anas-24-o-m4 with the matrix all knit'); json.dump(s, open(sys.argv[1], 'w'), indent=1)" $R/$d/shell_settings.json; done
I="edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json"
new $R/pb-anas-24-o-course-m4-c; for x in $I stretch_state.pkl stretch_curve.csv stretch_summary.json material_coords.csv source_gate.json; do cp $R/pb-anas-24-o-course-m4/$x $R/pb-anas-24-o-course-m4-c/; done; cp $R/pb-anas-24-o-course-m4/axis_grip*.csv $R/pb-anas-24-o-course-m4-c/
new $R/pb-liu-24-wale-m4-r300; for x in $I; do cp $R/t-liu-24-m4/$x $R/pb-liu-24-wale-m4-r300/; done
python scripts/kaggle/yarn_pack.py $M --run $R/t-jersey-24-anas-m4 shellfold "$F" --run $R/t-jersey-24-anas-bc-m4 shellfold "$F --bar-ends course --bar-rows 2" --run $R/pb-anas-24-o-course-m4-c stretch "$C --resume" --run $R/pb-liu-24-wale-m4-r300 stretch "$W"
