# LARGE folding pieces, guided fold on the GPU (FIRE), final relaxation on the CPU (pn): bash scripts/kaggle/packs/26_large_gpu.sh guide|final p1|miura|jersey          rule: REPORT_NOTES 25 Dec 10:55
# guide = GPU session of at most 6 h (weekly quota 30 h, reset Saturday 05:30 IST); it also begins the final relaxation and is stopped by the cap; fetch, then final = CPU session, --resume, L-BFGS never needed again
set -e
W=${1:?guide or final}; R=webui/results
case ${2:?p1, miura or jersey} in p1) d=$R/t-patternone-36x40-m5;; miura) d=$R/t-miura-40-m5;; jersey) d=$R/t-jerseycontrol-36x40-m5;; esac
F="--ne 10.0 --outer 6000 --settle-rounds 400 --maxiter 300 --sides 16 --contact-outer auto --corotate --ds-over-r 1.0 --gain 0 --ref-scale 0 --edges bound --final-solver pn --corot-blend 1e-9,1e-2 --pn-lazy 8"
if [ $W = guide ]; then [ -f $d/kaggle.json ] && { echo "already pushed: $d"; exit 1; }; mkdir -p $d; python - $d/shell_settings.json $2 <<'PY'
import json, sys
s = json.load(open('webui/results/t-patternone-24-m5/shell_settings.json')); m = [''.join(map(str, r)) for r in s['matrix']]; z = '1'*10 + '2'*10; turn = lambda k: z[-k:] + z[:-k] if k else z
M = dict(p1=[r*2 for r in m[:12]]*3, jersey=['1'*40]*36, miura=[turn(k if k <= 10 else 20 - k)*2 for k in range(20)]*2)[sys.argv[2]]
s.update(matrix=[[int(c) for c in r] for r in M], tiles=1, source_note='S13 25 Dec: large piece, guide on the GPU; settings of t-patternone-24-m5'); json.dump(s, open(sys.argv[1], 'w'), indent=1); print(len(M), 'x', len(M[0]))
PY
  [ "$DRY" ] || python scripts/kaggle/yarn_kaggle.py push $d --shellfold --hours 6 --job f "$F --solver fire"
else python scripts/kaggle/yarn_kaggle.py push $d --cpu --fold --hours 12 --job f "$F --solver lbfgs --resume"; fi
