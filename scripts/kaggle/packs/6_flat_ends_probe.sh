# short session: flat-end folds for the surprise pulls whose jaws overlap or nearly do (S11 23 Dec), and the biaxial probe check (CLAUDE.md pending 4): bash scripts/kaggle/packs/6_flat_ends_probe.sh plan|push
# inner jaw gap before levelling, mm: surprise-5 course -1.62 (certain refusal), surprise-6 wale 0.91, surprise-8 course 1.04 (levelling takes 1.8 to 3.6 at Ne 10). A flat-end piece is pulled only after the direct pull is refused.
set -e
M=${1:?plan or push}; R=webui/results
F="--ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn --bar-rows 2"
for p in 5:bc 6:bw 8:bc; do d=$R/t-surprise${p%:*}-${p#*:}-m5; mkdir -p $d; cp $R/t-surprise${p%:*}-m5/shell_settings.json $d/; done
mkdir -p $R/bx-garter-12-m5-probe
for x in edge_ties.csv fab_axis.csv fab_edges.csv fab_nodes.csv fold_checkpoint.npz fold_source.json fold_summary.json meta.json relaxed_axis.csv relaxed_l0.csv relaxed_turns.csv relaxed_turns_l0.csv shell.npz state.json; do cp $R/t-garter-12-m5/$x $R/bx-garter-12-m5-probe/; done
python scripts/kaggle/yarn_pack.py $M --run $R/t-surprise5-bc-m5 shellfold "--ne 26 --tpi 17.3 $F --bar-ends course" --run $R/t-surprise6-bw-m5 shellfold "--ne 14 --tpi 13.5 $F --bar-ends wale" --run $R/t-surprise8-bc-m5 shellfold "--ne 24 --tpi 16.2 $F --bar-ends course" \
  --run $R/bx-garter-12-m5-probe stretch "--direction biaxial --solver pn --corot-blend 1e-9,1e-2 --contact-law neckar --ref-scale 0 --pull-ties selvedge --rounds 100 --align --max-strain 0.04 --step 0.01 --fine-step 0.005 --biax-start built --biax-probe 0.005 --biax-control displacement --clip-corner 2 --biax-probe-reset --stop-at-break --accept-failed-source --biax-probe-diag"
