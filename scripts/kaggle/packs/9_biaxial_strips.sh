# biaxial side ratios from strip pulls: one fabric = 4 pulls (x and y, steps 0.01 and 0.005): bash scripts/kaggle/packs/9_biaxial_strips.sh plan|push <rounds> <pattern>=<source fold> [...]
# e.g. push 300 jersey-12=t-jersey-12-m4 rib-12=t-rib-12-m5     rule: REPORT_NOTES 23 Dec 08:20 (amended after the garter pilot, which ran with 100 rounds under the name -strip-*). Folders bx-<pattern>-m5-strip<rounds>-x|y[-h]
# judge: python scripts/tools/biaxial_strips.py <..-x-h> <..-y-h> --half <..-x> <..-y>
set -e
M=${1:?plan or push}; Q=${2:?rounds}; shift 2; R=webui/results
B="--direction biaxial --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --ref-scale 0 --pull-ties selvedge --rounds $Q --align --max-strain 0.6 --biax-start built --biax-probe 0 --biax-control displacement --clip-corner 2 --stop-at-break --accept-failed-source"
A=()
for p in "$@"; do N=${p%=*}; S=${p#*=}
  for j in "x-h:x:0.005:0.0025" "y-h:y:0.005:0.0025" "x:x:0.01:0.005" "y:y:0.01:0.005"; do IFS=: read -r e a s f <<< "$j"; d=$R/bx-$N-m5-strip$Q-$e
    mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }
    for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/$S/$x $d/; done
    A+=(--run $d stretch "$B --biax-axis $a --step $s --fine-step $f"); done; done
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
