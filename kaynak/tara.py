# Kesitlerde şarkı adının söylendiği anları bulur. Şarkı sözü kaydedilmez, yalnızca süreler ve benzerlik puanları yazılır.
# Kullanım: python tara.py PARÇA PARÇA_SAYISI ÇIKTI [ADET]
import sys,json,re,subprocess,numpy as np,unicodedata,tempfile,time,urllib.request,concurrent.futures as cf
from faster_whisper import WhisperModel
p,n,cikti=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; adet=int(sys.argv[4]) if len(sys.argv)>4 else None
def sade(s):
    s=unicodedata.normalize('NFD',s.replace('İ','i').replace('I','i').replace('ı','i').lower())
    return re.sub('[^a-z0-9]','',''.join(c for c in s if not unicodedata.combining(c)))
def benzer(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        c=[i]
        for j,y in enumerate(b,1): c.append(min(d[j]+1,c[-1]+1,d[j-1]+(x!=y)))
        d=c
    return 1-d[-1]/max(len(a),len(b),1)
def on(k,h): # kelime çekim eki almışsa kökü karşılaştır (yalnızlık / yalnızlığım)
    return max(benzer(k,h), benzer(k[:len(h)],h)*.97 if len(h)>3 and len(k)>len(h) else 0)
s=open('../index.html',encoding='utf8').read(); V=json.JSONDecoder().raw_decode(s[s.index('const VERI=')+11:])[0][p::n][:adet]
def indir(v):
    for i in range(4):
        try:
            f=tempfile.NamedTemporaryFile(suffix='.m4a',delete=False)
            f.write(urllib.request.urlopen('https://audio-ssl.itunes.apple.com/itunes-assets/'+v[3],timeout=30).read()); f.close(); return f.name
        except Exception as e: h=e; time.sleep(3*(i+1))
    return None
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4); out={}; bas=time.time()
with cf.ThreadPoolExecutor(1) as ex:
    for v,yol in zip(V,ex.map(indir,V)):
        if not yol: out[v[0]]={'hata':1}; continue
        try:
            x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',yol,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
            seg,b=m.transcribe(x,language='tr' if v[5]==0 else None,word_timestamps=True,beam_size=5,condition_on_previous_text=False,temperature=[0,.4])
            W=[(sade(w.word),round(w.start,2),round(w.end,2),w.probability) for g in seg for w in g.words]
        except Exception as e: print(v[0],repr(e)); out[v[0]]={'hata':2}; continue
        W=[w for w in W if w[0]]
        T=[sade(x) for x in re.split(r'[\(\[]| - ',v[1])[0].split()]; T=[t for t in T if t] or [sade(v[1])]; ad=''.join(T); H=[];K=[]
        for i in range(len(W)):
            for L in range(max(1,len(T)-1),len(T)+3):
                if i+L<=len(W):
                    q=on(''.join(w[0] for w in W[i:i+L]),ad)
                    if q>=.6: H.append([W[i][1],W[i+L-1][2],round(q,2)])
            if len(T)>1:
                q=max([on(W[i][0],t) for t in T if len(t)>3] or [0])
                if q>=.8: K.append([W[i][1],W[i][2],round(q,2)])
        out[v[0]]={'sure':round(b.duration,1),'dil':b.language,'kelime':len(W),'guven':round(sum(w[3] for w in W)/len(W),2) if W else 0,'ses':[[w[1],w[2]] for w in W],'ad':H,'parca':K}
        if adet: print(v[1],'|',v[2],len(W),out[v[0]]['guven'],'AD',H,'PARCA',K,flush=True)
if all("hata" in x for x in out.values()): sys.exit("hiçbir kesit okunamadı")
print('süre',time.time()-bas,'şarkı',len(out)); json.dump(out,open(cikti,'w'),separators=(',',':'))
