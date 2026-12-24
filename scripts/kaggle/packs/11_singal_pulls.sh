# pulls of the benchmark's own fabric (after pack 10), to the paper's force limit, 30 N x stitches / 31: bash scripts/kaggle/packs/11_singal_pulls.sh plan|push <stitches: 12 or 24> <course|wale|both> [patterns, default: jersey garter rib seed]
# rule: REPORT_NOTES 23 Dec 07:15. Clamps hold the same share of the piece as his (about 8 of 31 stitches): 2 + 2 rows of 12 would hold too much, so 1.5 + 1.5; 3 + 3 of 24. Judge: stretch_report.py, then scripts/tools/singal_fabric.py report <stitches>
set -e
M=${1:?plan or push}; N=${2:?stitches}; E=${3:?course, wale or both}; shift 3; Q="${*:-jersey garter rib seed}"; [ $E = both ] && E="course wale"; R=webui/results; T=${TAG:-sf}          # S13: TAG=sf3 for the folds with the right contact
FM=$(python -c "print(round(30*$N/31, 3))"); G=$(python -c "print($N/8)")
P="--step 0.02 --solver pn --corot-blend 1e-9,1e-2 --bend-scale 0.002522 --contact-outer 1.0 --contact-law neckar --grip $G --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 40 --no-turns --max-force $FM --accept-failed-source"
A=()
for D in $E; do for p in $Q; do s=$R/t-$p-$N-$T; d=$R/pb-$p-$N-$D-$T
  mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }
  for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $s/$x $d/; done
  A+=(--run $d stretch "--direction $D $P"); done; done
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
