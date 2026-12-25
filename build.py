"""把 src/ 的名詞、假日填進 src/index.src.html，產生 docs/index.html（GitHub Pages）和 artifact/index.html（Claude）。"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'src'))
from terms import FIN, TEC, TH
from holidays import HOL
s = (R / 'src/index.src.html').read_text('utf-8')
data = dict(FIN=FIN, TEC=TEC, TH=TH, HOL={f'{m}-{d}': n for (m, d), n in HOL.items()})
for k, v in data.items():
    s = s.replace(f'/*{k}*/', json.dumps(v, ensure_ascii=False, separators=(',', ':')))
(R / 'artifact').mkdir(exist_ok=True)
(R / 'artifact/index.html').write_text(s, 'utf-8')
HEAD = '''<meta name="robots" content="noindex">
<meta name="theme-color" content="#ffffff"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="我的手帳">
<script>window.PLANNER_DB={url:"https://ezhvybaggwhgjytrunbl.supabase.co",key:"sb_publishable_YAuIDckJ6hWIbom1ldrQiA_S8IhjF1o"}</script>
<script src="vendor/supabase.js" defer></script>
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png">
'''
(R / 'docs/index.html').write_text(s.replace('<link rel="stylesheet"', HEAD + '<link rel="stylesheet"', 1), 'utf-8')
print('docs/index.html, artifact/index.html', len(s))
