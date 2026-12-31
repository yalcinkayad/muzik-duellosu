import json,glob,re,unicodedata,sys,hashlib
oku=lambda f:[l.strip() for l in open(f,encoding='utf8') if l.strip() and l[0]!='#']
def d(s):
    s=s.replace('İ','i').replace('I','i').replace('ı','i').lower()
    s=''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+',' ',s.replace("'",'').replace('’','')).strip()
KOTU=re.compile(r'\b(live|canli|konser\w*|remix\w*|rmx|karaoke|enstrumantal|instrumental|akustik|acoustic|version|versiyon\w*|mix|edit|demo|cover|intro|outro|interlude|skit|teaser|commentary|speed|sped|slowed|reverb|medley|potpori|session\w*|senfonik|unplugged|orchestra|dub|extended|rework|bootleg|voice memo|a cappella|acapella|tribute|reprise|soundtrack version|jenerik|fon muzigi)\b')
fav={d(x) for x in oku('data/favoriler.txt')}
gor=set(); 
for f in('data/sanatcilar_tr.txt','data/sanatcilar_yabanci.txt'):
    for l in open(f,encoding='utf8'):
        if 'eklenen' in l: break
        if l[0]!='#': gor.add(l.strip())
sira=oku('data/sanatcilar_tr.txt')+oku('data/sanatcilar_yabanci.txt')
out=[];var=set();rapor=[]
for a in sira:
    try: j=json.load(open('ham/'+hashlib.md5(a.encode()).hexdigest()+'.json'))
    except FileNotFoundError: rapor.append((a,'yok'));continue
    n=0; lim=(26 if a in gor else 18) if j['dil']=='tr' else 12; da=d(a)
    for favTur in(1,0):
      for r in j['sonuc']:
        if r.get('artistId')==282145420 or r.get('kind')!='song' or not r.get('previewUrl'): continue
        ka=d(r['artistName'])
        if ka!=da and not any(d(p)==da for p in re.split(r',|&| ve | feat\.? | x ',r['artistName'])): continue
        ad=r['trackName']; t=re.sub(r'\s*[\(\[](feat|with|ft)\.?[^\)\]]*[\)\]]','',ad,flags=re.I)
        t=re.sub(r'\s*[-–(\[]\s*(\d{4}\s*)?(digital(ly)?\s*)?remaster(ed)?[^)\]]*[\)\]]?$','',t,flags=re.I).strip()
        if KOTU.search(d(t)) or KOTU.search(d(r.get('collectionName',''))) : continue
        if not 90000<r.get('trackTimeMillis',0)<600000: continue
        kok=d(re.split(r'[\(\[]| - ',t)[0]) or d(t); f=kok in fav and a in gor
        if bool(favTur)!=f or (da,kok) in var: continue
        if n>=lim and not f: break
        p=r['previewUrl'].split('/itunes-assets/'); c=r['artworkUrl100'].split('/image/thumb/')
        if len(p)<2 or 'audio-ssl.itunes.apple.com' not in p[0]: continue
        var.add((da,kok)); out.append([r['trackId'],t,r['artistName'],p[1],c[1].replace('100x100bb','300x300bb') if len(c)>1 else '',0 if j['dil']=='tr' else 1,n,1 if f else 0]); n+=1
    rapor.append((a,n))
# aynı kaydın iki sanatçı altında tekrarını at
ids=set();out=[o for o in out if not(o[0] in ids or ids.add(o[0]))]
v=json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
open('muzik-duellosu.html','w',encoding='utf8').write(open('sablon.html',encoding='utf8').read().replace('/*VERI*/[]',v).replace('/*BASLA*/{}',open('data/basla.json').read()))
print('toplam',len(out),'türkçe',sum(o[5]==0 for o in out),'yabancı',sum(o[5] for o in out),'favori',sum(o[7] for o in out))
print('az:',[x for x in rapor if x[1]=='yok' or x[1]<5])
