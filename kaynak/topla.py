import json,os,time,subprocess,hashlib,collections
def oku(f): return [l.strip() for l in open(f,encoding='utf8') if l.strip() and l[0]!='#']
S=[(a,'tr') for a in oku('data/sanatcilar_tr.txt')]+[(a,'yb') for a in oku('data/sanatcilar_yabanci.txt')]
yol=lambda a:'ham/'+hashlib.md5(a.encode()).hexdigest()+'.json'
K=collections.deque((a,d,0) for a,d in S if not os.path.exists(yol(a)))
bas=time.time(); red=0
while K and time.time()-bas<6600:
    a,d,n=K.popleft()
    r=subprocess.run(['curl','-sS','-m','30','-G','https://itunes.apple.com/search','--data-urlencode','term='+a,'-d','country=tr&media=music&entity=song&limit=100'],capture_output=True,text=True)
    try: j=json.loads(r.stdout)
    except Exception:
        red+=1
        if n<15: K.append((a,d,n+1))
        time.sleep(5+min(red,5)*2); continue
    red=0
    json.dump({'sanatci':a,'dil':d,'sonuc':j['results']},open(yol(a),'w'))
    print(int(time.time()-bas),a,j['resultCount'],'kalan',len(K),flush=True); time.sleep(5)
print('BITTI kalan',[k[0] for k in K])
