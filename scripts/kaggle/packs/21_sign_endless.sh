# THE SIGN on endless repeats (K's yes 24 Dec 05:43): the two own fabrics, a foldable knit, a deep zigzag, plain jersey and two narrow zigzags; each folded without friction and pulled without and with it, and each with friction throughout. No edge, clamp or roll. One session, 20 jobs
# bash scripts/kaggle/packs/21_sign_endless.sh plan|push [ends3]     rule: REPORT_NOTES 24 Dec 05:54. Judge: python scripts/tools/judge_tiles.py <all folders>. Cut off or not at rest: fetch, keep a copy of tile_result.json, push again with the same arguments and --start
set -e
M=${1:?plan or push}; W=${2:-t11}; Q=deep_check/data/ready; R=${RES:-webui/results}; YP=${YP:-scripts/kaggle/yarn_pack.py}
B="--contact-outer auto --ref-scale 0 --reset 0 --free-size --solver pn --rounds 300 --max-verts 25000"
P="$B --do rest,poisson --strain 0.02,0.05,0.1,0.15,0.2,0.1,0.05"; F="--mu 0.36 --friction-law ipc"; G="--mu-pull 0.36 --friction-law ipc"; A=()          # F: friction from the flat build on; G: rest without friction, stretch without AND with it
add() { local d=$R/$2; [ -e $d ] || { mkdir -p $d; cp $Q/$1/meta.json $d/; }; [ -f $d/kaggle.json ] && { echo "already pushed: $2"; exit 1; }; A+=(--run $d tile "$3"); }
case $W in
t11) O="$B --do rest,poisson --strain 0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,0.95,1.0,0.9,0.8,0.7,0.6,0.5,0.4,0.3,0.2,0.1"          # own fabrics (Batch A, Ne 10): measured from 0.25 to 1.0
     for f in own-pattern1 own-miura; do add tile-$f tile-$f "$O $G"; done; add tile-own-jersey-12x8 tile-own-jersey-12x8 "$P $G"
     for f in tir-foldable tir-jersey-12x8 tir-z4x6 tir-z4x8; do add tile-$f tile-$f "$P $G --bend-scale 0.0079"; done; add tile-rant-zig-12x12 tile-rant-zig-12x12 "$P $G --bend-scale 0.0133"; add tile-rant-jersey-6x6 tile-rant-jersey-6x6 "$B --do rest --bend-scale 0.0133"
     add tile-tir-foldable tile-tir-foldable-s1 "$P $G --bend-scale 0.0079 --seed 1 --perturb 0.2"; add tile-own-pattern1 tile-own-pattern1-s1 "$O $G --seed 1 --perturb 0.2"
     for f in own-pattern1 own-miura; do add tile-$f tile-$f-mu "$O $F"; done; add tile-own-jersey-12x8 tile-own-jersey-12x8-mu "$P $F"
     for f in tir-foldable tir-jersey-12x8 tir-z4x6 tir-z4x8; do add tile-$f tile-$f-mu "$P --bend-scale 0.0079 $F"; done; add tile-rant-zig-12x12 tile-rant-zig-12x12-mu "$P --bend-scale 0.0133 $F"; add tile-rant-jersey-6x6 tile-rant-jersey-6x6-mu "$B --do rest --bend-scale 0.0133 $F";;
ends3) O="$B --do rest,poisson --strain 0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,0.95,1.0,0.9,0.8,0.7,0.6,0.5,0.4,0.3,0.2,0.1 --bend-scale 0.005262"          # the own fabrics are three parallel ends of Ne 30: bending stiffness one third of a single Ne 10 (lower bound)
     for f in own-pattern1 own-miura; do add tile-$f tile-$f-ends3 "$O $G"; done; add tile-own-jersey-12x8 tile-own-jersey-12x8-ends3 "$P $G --bend-scale 0.005262";;
*) echo "t11 or ends3"; exit 1;;
esac
python $YP $M "${A[@]}" "${@:3}"          # more jobs for the same session: --run <folder> <lane> "<args>"
