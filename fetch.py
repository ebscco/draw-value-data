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
today=date.today()
jogos=[]
for div in DIVS:
    url=f'https://www.football-data.co.uk/mmz4281/2627/{div}.csv'
    req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            text=r.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(div, 'falhou', e); continue
    for row in csv.DictReader(text.splitlines()):
        if not row.get('HomeTeam') or not row.get('AwayTeam'): continue
        d=parse_d(str(row.get('Date','')))
        odd=num(row.get('MaxD')) if num(row.get('MaxD')) is not None else (num(row.get('B365D')) if num(row.get('B365D')) is not None else num(row.get('AvgD')))
        if odd is None and (d is None or d < today): continue
        fonte='MaxD' if num(row.get('MaxD')) is not None else ('B365D' if num(row.get('B365D')) is not None else ('AvgD' if num(row.get('AvgD')) is not None else ''))
        ftr=(row.get('FTR') or '').strip()
        hg=row.get('FTHG') or ''; ag=row.get('FTAG') or ''
        resultado=f"{hg}-{ag}" if hg!='' and ag!='' else ''
        jogos.append({'liga':div,'data':str(row.get('Date',''))[:10],'hora':fmt_time(row.get('Time','')),'casa':row.get('HomeTeam'),'fora':row.get('AwayTeam'),'odd':odd,'fonte':fonte,'ftr':ftr,'resultado':resultado})
with open('jogos.json','w',encoding='utf-8') as f:
    json.dump({'jogos':jogos,'updatedAt':datetime.now(timezone.utc).isoformat(),'count':len(jogos)}, f, ensure_ascii=False)
print(f'{len(jogos)} jogos')
