# FRICTION TEST, WAITS FOR K (not to be pushed without a yes): the friction law that holds (ipc) with 0.36 against the present one (sqrt, 0.5, which acts as about 0.35). Rule fixed on 23 Dec 21:20 (REPORT_NOTES, proposal b and c)
# bash scripts/kaggle/packs/20_friction_test.sh plan|push pulls|folds|all     (all = one session, about 9 h: the course pulls took 7 to 8 h) pulls: the same four pulls as in the result tables, from the same folds, only the friction changed; folds: closed edges with ipc at 0.36 and 0.2 (jersey, rib)
# PASS (all present results stay, named "friction 0.36"): ratio within 0.06 along the courses and 0.08 along the wales, strain at the force limit within 7 %, first break along the courses within 5 %; folds at 0.36: at rest, below one loop unravelled, area within 7 %. Else everything is run again with one setting. The folds at 0.2 only show whether the open edges or the friction destroyed the knit
set -e
M=${1:?plan or push}; S=webui/results; R=${RES:-webui/results}; A=()
P="--solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --grip 2 --ref-scale 0 --pull-ties selvedge --align --max-strain 40 --no-turns --accept-failed-source --friction-law ipc --mu 0.36"
C="--direction course --rounds 100 $P"; W="--direction wale --step 0.02 --tear-frac 0.5 --rounds 300 --level-rounds 100 $P"
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --solver lbfgs --final-solver pn --corot-blend 1e-9,1e-2 --friction-law ipc"
new() { [ -f $1/kaggle.json ] && { echo "already pushed: $1"; exit 1; }; mkdir -p $1; }
pull() { local d=$R/$2; new $d; for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $S/$1/$x $d/; done; A+=(--run $d stretch "$3"); }
fold() { local d=$R/$2; new $d; cp $S/$1/shell_settings.json $d/; A+=(--run $d shellfold "$F --mu $3"); }
case ${2:?pulls, folds or all} in
pulls|all) pull t-garter-12-bw-m4 x-fric-garter-wale "$W"; pull t-seed-12-m5 x-fric-seed-wale "$W"; pull t-jersey-12-bc-m5 x-fric-jersey-course "$C"; pull t-rib-12-m5 x-fric-rib-course "$C";;&
folds|all) for m in 0.36 0.2; do for p in jersey-12-m4 rib-12-m5; do fold t-$p x-fric-fold-${p%%-*}-${m#0.} $m; done; done;;
esac
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
