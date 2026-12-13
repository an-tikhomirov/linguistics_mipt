import pandas as pd, json, re
from pathlib import Path
root=Path(__file__).resolve().parent; out=root
m=pd.read_csv(root/'morph.csv',keep_default_na=False); r=pd.read_csv(root/'review.csv',keep_default_na=False)
# Context-based review; all unchanged rows were reviewed against their sentence.
# Full tags are compared as sets. Exclusions are explicit; partial cases retain lemma/POS.
changes={}; excluded={}; partial={}; notes={}
def fix(id,n,lemma,tag,why): changes[id,n]=(lemma,tag,why)
def skip(id,n,why): excluded[id,n]=why
def part(id,n,lemma,pos,why): partial[id,n]=(lemma,pos,why)
# Real audit
skip('R205',3,'Фрагмент без завершённой конструкции; частица/местоимение неоднозначны')
skip('R205',4,'Фрагмент без завершённой конструкции; возможны частица и местоименная форма')
fix('R205',6,'весь','ADJF,Subx,Apro inan,plur,accs','Устойчивое выражение во все тяжкие: определение согласовано с тяжкие')
skip('R205',13,'Название игры из двух токенов; нет единого эталона для транслитерации')
skip('R205',14,'Название игры из двух токенов; не аббревиатура в данном контексте')
skip('R2262',1,'Изолированная реплика; союз или дискурсивная частица')
for n in [2,3,4]: skip('R2262',n,'Изолированная реплика: дискурсивная функция неоднозначна')
fix('R4493',3,'пунпун','NOUN,anim,masc sing,accs','Перечитаю Пунпуна: название манги через имя персонажа; альтернативный одушевлённый разбор')
# title metonymy makes choice debatable; leave as excluded instead
changes.pop(('R4493',3)); skip('R4493',3,'Название манги/имя персонажа; точный род и одушевлённость зависят от трактовки')
fix('R4493',14,'что','NPRO,neut sing,ablt','Не могу сказать чем: вопросительное местоимение в творительном, а не союз')
skip('R6271',1,'Граница токена нарушена: спасибо слито с эмодзи; оценка морфологии после исправления невозможна')
fix('R760',9,'пока','CONJ','Временной союз вводит придаточное пока не поздно')
skip('R760',18,'Хештег: морфологический разбор зависит от трактовки метки')
skip('R760',20,'Хештег: морфологический разбор зависит от трактовки метки')
fix('R6029',1,'да','PRCL','Экспрессивное растяжение частицы да; нормализуемая лемма')
for n in [1,16]: skip('R1024',n,'Нерасшифрованная аббревиатура ЛД; недостаточно контекста')
fix('R1024',7,'весь','ADJF,Subx,Apro plur,nomn','Все мои проблемы: согласование во множественном числе')
skip('R1024',19,'Хештег: падеж метки вне синтаксического контекста не определён')
skip('R1024',21,'Составной хештег, нуждается в отдельной сегментации')
part('R3113',6,'крашина','NOUN','О крашине: предложный падеж, однако лемма и одушевлённость нового слова не вполне устойчивы')
# explicitly use context for case; preserve plausible dictionary hypothesis
partial.pop(('R3113',6)); skip('R3113',6,'О крашине: предложный, а не дательный; лемма и одушевлённость неустойчивы')
fix('R3113',10,'я','NPRO,1per sing,gent','Предлог у требует родительного падежа')
fix('R2974',2,'деньги','NOUN,inan,Pltm plur,accs','Современная лексема деньги (pluralia tantum), а не устаревшее деньга; выбран нормативный эталон')
skip('R376',1,'Ясно как самостоятельная дискурсивная реплика: предикатив/частица')
fix('R6388',1,'один','ADJF,Apro,Anum plur,datv','Одним приходило, другим: параллелизм, дательный множественного')
fix('R6388',9,'полтора','NUMR femn,accs','За полторы недели: длительность, винительный')
for n in [13,14]: skip('R6388',n,'Всё равно — устойчивое многословное выражение; отдельные POS зависят от схемы')
skip('R6388',17,'Слияние долго с эмодзи; ошибка токенизации')
fix('R6388',19,'ахахах','INTJ','Передача смеха; междометное употребление, а не существительное')
skip('R1915',1,'Сокращение радфем; без контекста неясны лемма и грамматическая функция')
skip('R1915',3,'Экспрессивное междометное/частичное употребление; спорный POS')
fix('R828',2,'раз','NOUN,inan,masc sing,accs','Каждый раз: обстоятельственная группа в винительном единственного')
fix('R828',9,'жмахнуть','VERB,perf,tran masc,sing,past,indc','Прямое дополнение меня; переходное употребление')
fix('R828',18,'этот','ADJF,Subx,Apro,Anph masc,sing,loct','В этом мире: согласование с мир')
skip('R828',22,'Жмахать: новообразование, точный вид и переходность без объекта неопределённы')
skip('R2922',1,'Что за — вопросительная конструкция; тег отдельного слова зависит от схемы')
skip('R2922',2,'Что за — вопросительная конструкция; тег отдельного слова зависит от схемы')
skip('R5799',3,'Название/эллипсис лебединое [озеро]; падеж зависит от восстановления')
fix('R4400',1,'ебать','INTJ','Экспрессивная реакция в начале фразы, а не действие инфинитива; лемма сохраняется')
fix('R6025',6,'шубенков','NOUN,anim,masc,Sgtm,Surn sing,nomn','Фамилия подлежащего; согласование с ответил')
# Challenge
fix('C01',3,'задеплоить','VERB,perf,tran masc,sing,past,indc','Совершенный вид: завершённое развёртывание')
fix('C01',5,'модель','NOUN,inan,femn sing,accs','Прямой объект задеплоил')
fix('C02',2,'закринжевать','VERB,perf,intr plur,past,indc','Начинательное/результативное новообразование; в данном контексте непереходное')
fix('C02',4,'этот','ADJF,Subx,Apro,Anph masc,sing,gent','От этого ролика: согласование с ролик')
fix('C03',2,'завайбиться','VERB,perf,intr plur,past,indc','Начинательное значение, совершенный вид')
fix('C06',2,'мыть','VERB,impf,tran femn,sing,past,indc','Сказуемое, согласуется с мама')
fix('C08',2,'лечить','VERB,impf,tran sing,1per,pres,indc','Лечу зубы: переходный глагол')
fix('C10',2,'начать','VERB,perf,tran femn,sing,past,indc','Фазовый глагол перед инфинитивом')
fix('C12',1,'книга','NOUN,inan,femn plur,nomn','Подлежащее, согласуется с лежат')
fix('C13',2,'я','NPRO,1per sing,gent','Предлог у требует родительного')
fix('C14',3,'книга','NOUN,inan,femn plur,accs','Прямое дополнение читаю')
fix('C16',1,'цветок','NOUN,inan,masc plur,nomn','Подлежащее, согласуется с завяли')
fix('C17',2,'ключ','NOUN,inan,masc sing,accs','Прямое дополнение взял')
fix('C18',1,'найти','VERB,perf,tran plur,past,indc','Нашли ключ: прошедшее множественное, не императив наслать')
fix('C18',2,'ключ','NOUN,inan,masc sing,accs','Прямое дополнение нашли; значение ключа неоднозначно')
fix('C20',5,'чат','NOUN,inan,masc,Slng sing,accs','Написал в чат: направление, винительный')
fix('C21',3,'через','PREP','Сокращённая запись предлога через')
fix('C21',5,'минута','NOUN,inan,femn plur,gent','Сокращение минут после 5, не мина; нормативная лемма')
fix('C22',2,'вообще','ADVB','Разговорная форма вообще')
fix('C22',4,'понять','VERB,perf,tran masc,sing,past,indc','Опечатка в понял')
fix('C23',2,'очень','ADVB','Экспрессивное удлинение; нормативная лемма')
fix('C24',3,'кофе','NOUN,inan,masc,Fixd,Ms-f sing,accs','Прямой объект взял; условно единственное число')
fix('C24',7,'чай','NOUN,inan,masc sing,accs','Объект восстановленного взял')
fix('C27',4,'уютный','ADJF,Qual femn,sing,ablt','Предикативный комплемент при сделала')
fix('C28',2,'ноутбук','NOUN,inan,masc sing,accs','Прямое дополнение купил')
fix('C29',3,'брат','NOUN,anim,masc sing,accs','Попросила кого? Винительный одушевлённого')
# ambiguous fragment: syntactic tag as given acceptable, but not unique.
# Full-tag matching: order of grammemes irrelevant.
def grams(s): return set(re.split('[ ,]+',s.strip())) if s else set()
def pos(s): return re.split('[ ,]+',s.strip())[0] if s else ''
records=[]
for x in r.to_dict('records'):
 k=(x['id'],x['token_id']); l,t=x['lemma'],x['tag']; p=x['pos']; comment='Контекстный разбор согласуется с первым вариантом в принятой схеме'; status='included'
 if k in excluded:
  status='excluded'; gl=gp=gt='';comment=excluded[k]
 elif k in changes:
  gl,gt,comment=changes[k];gp=pos(gt)
 elif k in partial:
  gl,gp,comment=partial[k];gt=''; status='partial'
 else: gl,gp,gt=l,p,t
 cs=json.loads(x['candidates']); le=(l==gl) if gl else None; pe=(p==gp) if gp else None; te=(grams(t)==grams(gt) and l==gl) if gt else None
 oracle=any(c['lemma']==gl and grams(c['tag'])==grams(gt) for c in cs) if gt else None
 err=[]
 if status=='excluded': err=['excluded']
 else:
  if le is False:err.append('lemma')
  if pe is False:err.append('POS')
  if gt and grams(t)!=grams(gt):err.append('tag')
  if te is False:err.append('ranking' if oracle else 'missing_candidate')
 x.update(gold_lemma=gl,gold_pos=gp,gold_tag=gt,error_type=';'.join(err),comment=comment,audit_status=status,lemma_ok=le,pos_ok=pe,full_ok=te,oracle_ok=oracle)
 records.append(x)
a=pd.DataFrame(records); a.to_csv(out/'review_annotated.csv',index=False,encoding='utf-8-sig')
# reconstruct cleaned text using exact offsets
rows=[]
for id,g in m.groupby('id',sort=False):
 s=''; end=0
 for x in g.sort_values('token_id').itertuples():
  s+=' '*(x.start-end)+x.token;end=x.stop
 rows.append(dict(id=id,subset=g.iloc[0]['subset'],audit=g.iloc[0]['audit'],text=s))
d=pd.DataFrame(rows);d.to_csv(out/'dataset_reconstructed.csv',index=False,encoding='utf-8-sig')
for sub,g in a.groupby('subset'):
 print(sub,len(g),'excluded',sum(g.audit_status=='excluded'))
 for col in ['lemma_ok','pos_ok','full_ok','oracle_ok']:
  v=g[col].dropna();print(col,sum(v),len(v),round(100*sum(v)/len(v),2))
 print(g[g.full_ok==False][['id','token','lemma','gold_lemma','tag','gold_tag','error_type']].to_string(index=False))
 print('known',g.known.value_counts().to_dict())
print('all known',m[m.token.str.contains('[А-Яа-яЁё]',regex=True)].groupby(['subset','known']).size())
