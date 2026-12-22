"""scripts/tools/final_tables.py (final report tables) on synthetic folders, and the number check of the report: every number of a results sentence in docs/WRITEUP.md
must be in docs/RESULTS_FINAL.md, or its paragraph must name a source (paper, PARAMETER_TABLE or REPORT_NOTES) whose record in the repository holds it.
Run: python tests/test_final_tables.py          (laptop python: matplotlib)"""
import json, re, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'scripts' / 'tools'))
import final_tables as ft

# folder names -> (test, pattern); bar-ends, orientation and continuation suffixes; other tags and unknown patterns are left out
for n, want in (('t-jersey-12-m3', ('relaxed', 'jersey')), ('t-seed-12-m3-c', ('relaxed', 'seed')), ('pb-jersey-12-course-bc-m3', ('course', 'jersey')), ('pb-rib-12-wale-m3', ('wale', 'rib')), ('bx-garter-12-m3', ('biaxial', 'garter')),
                ('t-anas-24-w-m3-c', ('relaxed', 'anas-w')), ('t-anas-24-o-m3', ('relaxed', 'anas-o')), ('pb-anas-24-w-course-m3', ('course', 'anas-w')), ('pb-garter-12-wale-bw-m3-r300', ('wale', 'garter')), ('pb-garter-12-wale-bw-m3-r40', None), ('t-jersey-12-m2', None), ('pb-t-rib-12-wale-nt', None), ('t-foo-12-m3', None)):
    assert ft.parse(n, 'm3') == want, (n, ft.parse(n, 'm3'))
assert ft.grip_gap(dict(rows=[dict(breaks=0, force_imbalance_N=1.0), dict(breaks=0, force_imbalance_N=-6.0), dict(breaks=2, force_imbalance_N=9.0)])) == 3.0 and ft.grip_gap({}) is None
ref = ft.references(); assert ref['nu', 'rib', 'wale'] == 0.289 and ref['band_nu', '', ''] == 0.15
assert ft.refresh('a\n<!-- BEGIN table x (generated) -->\nold\n<!-- END table x -->\nb', {'x': 'NEW'}) == 'a\n<!-- BEGIN table x (generated) -->\nNEW\n<!-- END table x -->\nb'
try: ft.refresh('<!-- BEGIN table gone -->\n<!-- END table gone -->', {}); raise SystemExit('an unknown table name must fail')
except KeyError: pass

with tempfile.TemporaryDirectory() as t:          # the last matching verdict wins; coverage words; the biaxial row stops at the first break
    R = Path(t); V = [dict(pattern='*', use='DEAD'), dict(pattern='bx-*-m3', use='RUNNING'), dict(pattern='bx-rib-12-m3', use='KEEP'), dict(pattern='pb-rib-12-wale-m3', use='READY')]
    for n, k in (('bx-rib-12-m3', 'fetched'), ('bx-seed-12-m3', 'running'), ('bx-garter-12-m3', 'fetched'), ('pb-rib-12-wale-m3', '')):
        (R / n).mkdir(); (R / n / 'kaggle.json').write_text(json.dumps(dict(state=k)))
    (R / 'bx-rib-12-m3' / 'biaxial_summary.json').write_text(json.dumps(dict(first_break=dict(eg=0.3, force_N=12.34), overall_auxeticity={k: dict(mean=m, share=0.25) for k, m in (('pnu_xy', 0.1), ('pnu_yx', 0.2), ('pnu_area', -0.3))})))
    (R / 'bx-rib-12-m3' / 'biaxial_curve.csv').write_text('step,breaks,pnu_xy,pnu_yx,pnu_area\nrelaxed,0,,,\n0,0,0.1,0.2,-0.5\n1,0,0.3,0.4,0.1\n2,0,,,\n3,5,9,9,9\n')
    runs = ft.collect(R, 'm3', V); assert {x['name']: x['use'] for x in runs} == {'bx-rib-12-m3': 'KEEP', 'bx-seed-12-m3': 'RUNNING', 'bx-garter-12-m3': 'RUNNING', 'pb-rib-12-wale-m3': 'READY'}
    assert [ft.cell(runs, k, 'biaxial') for k in ('rib', 'seed', 'garter', 'jersey')] == ['done', 'running', 'fetched, not judged', 'not run'] and ft.cell(runs, 'rib', 'wale') == 'not run'
    assert ft.cell([dict(key='rib', test='wale', use='REFERENCE', kaggle='fetched')], 'rib', 'wale') == 'judged, not usable yet'
    assert ft.cell([dict(key='rib', test='wale', use='RUNNING', kaggle='pushed')], 'rib', 'wale') == 'running'
    b = ft.biaxial(runs, ['rib', 'seed']).splitlines(); assert '| done | 2 | 0.10 to 0.30; 0.10 | 0.20 to 0.40; 0.20 | -0.50 to 0.10; -0.30 | 0.25 | 0.30 | 12.3 |' in b[2] and '| running |' in b[3], b

# ---- the number check ----
NUM = re.compile(r'(?<![\w.])\d+(?:\.\d+)?')
DROP = (r'\d+(?:\.\d+)* x \d+(?:\.\d+)*', r'\(\d{4}[a-z]?\)|\b(?:19|20)\d\d\b', r'(?:[Ss]ections?|[Ff]igures?|Fig\.|Tables?|Supp\. Tables?|pp?\.|SI pp?\.|eq\.|sec\.) \d+[a-z]?(?:\.\d+)*(?:(?:,| and| to) \d+(?:\.\d+)*)*', r'`[^`]*`', r'\[[^\]]*\]\([^)]*\)', r'^\s*(?:#+ )?\d+\.(?:\d+\.?)* ', r'\d+ (?:December|Dec)\b', r'arXiv:\S+|doi:\S+')


def numbers(text):
    for d in DROP: text = re.sub(d, ' ', text, flags=re.M)
    return {n.rstrip('.') for n in NUM.findall(text)}


def unsupported(writeup, results, sources):
    """[(paragraph start, numbers)] of the results sections (## 5 up to the references) that neither the results file nor a named source holds; generated blocks are skipped"""
    body = re.sub(r'<!-- BEGIN table.*?<!-- END table \w+ -->', '', writeup, flags=re.S); body = body[body.index('\n## 5.'):body.index('\n## 9. References')]
    R = {str(float(n)) for n in NUM.findall(results)}; bad = []
    for par in re.split(r'\n\s*\n', body):
        have = R | {str(float(n)) for key, txt in sources.items() if key in par for n in NUM.findall(txt)}
        miss = {n for n in numbers(par) if str(float(n)) not in have}
        if miss: bad.append((par.strip()[:80], sorted(miss)))
    return bad


rd = lambda *p: (ROOT.joinpath(*p)).read_text(encoding='utf-8')
assert unsupported('\n## 5. R\n\nThe value is 0.777 and 0.12.\n\nAs X et al. found, 3.5.\n\n## 9. References', '| 0.12 |', {'X et al.': '3.50'}) == [('The value is 0.777 and 0.12.', ['0.777'])]
if '<!-- BEGIN table' not in rd('docs', 'WRITEUP.md'): print('NOT CHECKED: docs/WRITEUP.md has no generated tables yet (still the old report): its numbers are not verified')
elif (ROOT / 'docs' / 'RESULTS_FINAL.md').exists():
    W, F = rd('docs', 'WRITEUP.md'), rd('docs', 'RESULTS_FINAL.md'); src = rd('SOURCES.md') + rd('docs', 'research', 'benchmark_cotton.md') + ''.join(p.read_text(encoding='utf-8') for p in (ROOT / 'data' / 'benchmarks').glob('*.csv'))
    bad = unsupported(W, F, {'et al.': src, 'PARAMETER_TABLE': rd('docs', 'PARAMETER_TABLE.md'), 'REPORT_NOTES': rd('docs', 'REPORT_NOTES.md')}); assert not bad, 'numbers without a source in WRITEUP.md: %s' % bad
    B = re.findall(r'<!-- BEGIN table (\w+)[^\n]*-->\n(.*?)\n<!-- END table', W, flags=re.S); assert B and all(b in F for _, b in B), 'WRITEUP.md tables differ from RESULTS_FINAL.md: run final_tables.py'
    print('report: %d generated tables, results sections checked' % len(B))
print('ALL OK')
