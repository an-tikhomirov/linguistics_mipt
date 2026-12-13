import csv, json, random, re, hashlib, unicodedata
from pathlib import Path
from urllib.request import urlretrieve
from importlib.metadata import version
import pymorphy3
from razdel import tokenize

ROOT = Path(__file__).resolve().parent
URL = 'https://raw.githubusercontent.com/SmartEngines/RuLexNorm/main/data/RuLexNorm.norm'
raw = ROOT / 'RuLexNorm.norm'
if not raw.exists():
    urlretrieve(URL, raw)

def clean(text):
    text = unicodedata.normalize('NFC', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'(?<!\w)@[\w]+', ' ', text)
    return ' '.join(text.split())

def save(name, rows):
    if not rows: return
    with (ROOT / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

pool = []
seen = set()
for i, block in enumerate(re.split(r'\n\s*\n', raw.read_text(encoding='utf-8-sig')), 1):
    original = ' '.join(line.split('\t',1)[0] for line in block.splitlines() if line.strip())
    cleaned = clean(original)
    if not re.search('[А-Яа-яЁё]', cleaned) or cleaned in seen: continue
    seen.add(cleaned)
    pool.append(dict(id=f'R{i}', subset='real', text=cleaned))
real = random.Random(42).sample(pool, 100)
audit = {r['id'] for r in random.Random(43).sample(real, 20)}
with (ROOT/'challenge.csv').open(encoding='utf-8-sig') as f:
    challenge = list(csv.DictReader(f))
data = real + [dict(id=r['id'], subset='challenge', text=clean(r['text'])) for r in challenge]
for r in data: r['audit'] = r['id'] in audit or r['subset']=='challenge'
save('dataset.csv', data)
morph = pymorphy3.MorphAnalyzer(lang='ru')
rows = []
for r in data:
    for i, t in enumerate(tokenize(r['text']), 1):
        parses = morph.parse(t.text); p = parses[0]
        rows.append(dict(id=r['id'], subset=r['subset'], audit=r['audit'], token_id=i, start=t.start, stop=t.stop, token=t.text, lemma=p.normal_form, tag=str(p.tag), pos=p.tag.POS or '', known=morph.word_is_known(t.text), score=p.score, candidates=json.dumps([dict(lemma=q.normal_form,tag=str(q.tag),score=q.score) for q in parses],ensure_ascii=False)))
save('morph.csv',rows)
review = [dict(**r, gold_lemma='', gold_pos='', gold_tag='', error_type='', comment='') for r in rows if r['audit'] and re.search('[А-Яа-яЁё]',r['token'])]
save('review.csv',review)
meta = dict(source=URL, sha256=hashlib.sha256(raw.read_bytes()).hexdigest(), pool=len(pool), packages={p:version(p) for p in ['pymorphy3','pymorphy3-dicts-ru','razdel']}, counts={s:dict(texts=sum(r['subset']==s for r in data),tokens=sum(r['subset']==s for r in rows), cyrillic_tokens=sum(r['subset']==s and bool(re.search('[А-Яа-яЁё]',r['token'])) for r in rows)) for s in ['real','challenge']}, audit_ids=sorted(audit))
(ROOT/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(meta,ensure_ascii=False,indent=2))
