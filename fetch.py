import csv, json, urllib.request
from datetime import datetime, timezone, date
DIVS=['N1','I1','I2','P1']
def num(v):
    try:
        if v is None or v=='': return None
        return float(str(v).replace(',','.'))
    except: return None
def fmt_time(v):
    if not v: return ''
    s=str(v).strip()
    try:
        n=float(s)
        if 0<=n<1:
            m=round(n*24*60); return f"{m//60:02d}:{m%60:02d}"
    except: pass
    return s[:5] if ':' in s else s
def parse_d(s):
    try:
        d,m,y=s.split('/'); return date(int(y),int(m),int(d))
    except: return None
def fetch_csv(url):
    req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', errors='ignore')
def make_jogo(div, row):
    odd=num(row.get('MaxD')) if num(row.get('MaxD')) is not None else (num(row.get('B365D')) if num(row.get('B365D')) is not None else num(row.get('AvgD')))
    fonte='MaxD' if num(row.get('MaxD')) is not None else ('B365D' if num(row.get('B365D')) is not None else ('AvgD' if num(row.get('AvgD')) is not None else ''))
    ftr=(row.get('FTR') or '').strip()
    hg=row.get('FTHG') or ''; ag=row.get('FTAG') or ''
    resultado=f"{hg}-{ag}" if hg!='' and ag!='' else ''
    return {'liga':div,'data':str(row.get('Date',''))[:10],'hora':fmt_time(row.get('Time','')),'casa':row.get('HomeTeam'),'fora':row.get('AwayTeam'),'odd':odd,'fonte':fonte,'ftr':ftr,'resultado':resultado}
today=date.today()
# key -> jogo, resultados têm prioridade sobre fixtures (têm FTR)
jogos_map={}
# 1) Resultados por liga (passado + ROI)
for div in DIVS:
    try:
        text=fetch_csv(f'https://www.football-data.co.uk/mmz4281/2627/{div}.csv')
    except Exception as e:
        print(div, 'resultados falhou', e); continue
    for row in csv.DictReader(text.splitlines()):
        if not row.get('HomeTeam') or not row.get('AwayTeam'): continue
        j=make_jogo(div, row)
        # Guarda jogos com odd, e futuros mesmo sem odd (para a secção sem odd)
        if j['odd'] is None and (parse_d(j['data']) is None or parse_d(j['data']) < today): continue
        key=(div, j['data'], j['casa'], j['fora'])
        jogos_map[key]=j
# 2) Fixtures - próximos jogos com odds (ficheiro separado)
try:
    text=fetch_csv('https://www.football-data.co.uk/fixtures.csv')
    nfix=0
    for row in csv.DictReader(text.splitlines()):
        div=(row.get('Div') or '').strip()
        if div not in DIVS: continue
        if not row.get('HomeTeam') or not row.get('AwayTeam'): continue
        j=make_jogo(div, row)
        key=(div, j['data'], j['casa'], j['fora'])
        # Se já existe com resultado (FTR), não sobrescreve. Se existe sem odd e o fixture tem odd, substitui.
        old=jogos_map.get(key)
        if old and old.get('ftr'): continue
        if old and old.get('odd') is not None and j['odd'] is None: continue
        jogos_map[key]=j; nfix+=1
    print(f'fixtures: {nfix} jogos')
except Exception as e:
    print('fixtures falhou', e)
jogos=list(jogos_map.values())
with open('jogos.json','w',encoding='utf-8') as f:
    json.dump({'jogos':jogos,'updatedAt':datetime.now(timezone.utc).isoformat(),'count':len(jogos)}, f, ensure_ascii=False)
print(f'{len(jogos)} jogos no total')
