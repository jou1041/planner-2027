"""把 src/ 的名詞、假日填進 src/index.src.html，產生 site/index.html。"""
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
(R / 'site/index.html').write_text(s, 'utf-8')
print('site/index.html', len(s))
