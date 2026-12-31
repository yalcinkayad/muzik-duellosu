# data/tarama.json'dan her şarkı için adının söylenmediği başlangıç saniyesini seçer: data/basla.json
# 0'dan başlayabilenler yazılmaz. -1: temiz yer yok ya da sözler duyulamadı, şarkının adı sorulan türlerde kullanılmaz.
import json,re,collections
s=open('../index.html',encoding='utf8').read(); V=json.JSONDecoder().raw_decode(s[s.index('const VERI=')+11:])[0]
D=json.load(open('data/tarama.json')); out={}; say=collections.Counter()
for v in V:
    d=D.get(str(v[0]))
    if not d or 'hata' in d: say['okunamadı']+=1; out[v[0]]=-1; continue
    n=len(re.sub(r'\W','',re.split(r'[\(\[]| - ',v[1])[0])); esik=.75 if n<5 else .7 if n<8 else .62
    H=[h for h in d['ad'] if h[2]>=esik]; sure=min(d['sure'],30)
    if d['kelime']<9 and not H: say['söz duyulamadı']+=1; out[v[0]]=-1; continue
    def bul(sn):
        a=[]
        for i in range(int(max(0,sure-sn)*2)+1):
            t=i/2
            if any(h[0]<t+sn+.3 and h[1]>t-.2 for h in H): continue
            parca=sum(k[0]<t+sn+.3 and k[1]>t-.2 for k in d['parca'])
            sessiz=not any(k[0]<t+3 and k[1]>t for k in d['ses'])
            a.append((parca,sessiz,t))
        return min(a)[2] if a else None
    t=bul(10); k='10 sn temiz'
    if t is None: t=bul(5); k='5 sn temiz'
    if t is None: t=-1; k='temiz yer yok'
    say[k]+=1; say['ad hiç duyulmadı' if not H else 'ad duyuldu']+=1
    if any(h[0]<5 for h in H): say['eskiden ilk 5 sn içinde ad geçen']+=1
    if t: out[v[0]]=t
json.dump(out,open('data/basla.json','w'),separators=(',',':')); print(len(V),dict(say),'kaydırılan',sum(x>0 for x in out.values()))
