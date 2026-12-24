# the fabric of the benchmark itself: Singal et al. 2024, cotton, built from the yarn data THEY MEASURED; no value fitted. bash scripts/kaggle/packs/10_singal_fabric.sh plan|push <stitches: 12 or 24> [tag]     tag sf = the runs of 23 Dec, contact 1.05 to 1.5 times too stiff; sf2 = contact as in Supp. Eq. 5 (REPORT_NOTES 24 Dec 04:42 and 05:54)
# rule, written before the runs: REPORT_NOTES 23 Dec 07:15. Sources: Supp. Tables 1, 3, 4 (pp. 24-26): yarn per stitch, yarn diameter, bending 70.8 mN mm^2, compression k 11.49 mN/mm^2, p 2.94; count 3/2 = Ne 1.5 (Halcyon Yarn: 1260 yards per pound)
# grid: our standard proportion CPI / WPI = 22 / 16; WPI = the grid whose build carries the measured yarn per stitch, or the densest one that clears the yarn core (jersey, seed), then --length-ratio = measured / built yarn per stitch
set -e
M=${1:?plan or push}; N=${2:?stitches}; T=${3:-sf2}; R=webui/results
F="--ne 1.5 --bend-scale 0.002522 --contact-outer 1.0 --ref-scale 0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --corotate --ds-over-r 1.0 --gain 0 --edges bound --corot-blend 1e-9,1e-2 --solver lbfgs --final-solver pn"
A=()
for j in "jersey:t-jersey-12-m4:8.05:11.07:1.31:0.8757" "garter:t-garter-12-m5:6.80:9.35:1.59:0.9995" "rib:t-rib-12-m5:6.48:8.91:1.38:1.0063" "seed:t-seed-12-m5:7.20:9.90:1.49:0.9161"; do IFS=: read -r p s w c dia l <<< "$j"; d=$R/t-$p-$N-$T
  mkdir -p $d; [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }
  python - "$R/$s/shell_settings.json" "$d/shell_settings.json" "$w" "$c" "$dia" "$N" <<'P'
import json, sys
s = json.load(open(sys.argv[1])); n = len(s['matrix']); s.update(ne=1.5, wpi=float(sys.argv[3]), cpi=float(sys.argv[4]), yarn_diameter_mm=float(sys.argv[5]), yarn_compression=[0.01149, 2.94], tiles=int(sys.argv[6])//n, source_note='fabric of Singal et al. 2024 (cotton) from their measured yarn data; REPORT_NOTES 23 Dec 07:15')
json.dump(s, open(sys.argv[2], 'w'), indent=1)
P
  A+=(--run $d shellfold "$F --length-ratio $l"); done
python scripts/kaggle/yarn_pack.py $M "${A[@]}"
