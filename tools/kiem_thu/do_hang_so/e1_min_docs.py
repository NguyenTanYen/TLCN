KQ=[]
import pickle,os,json,os,random,warnings
from chung import *
from collections import defaultdict
from app.services.rag.search import tokens
from app.services.rag import relevance as R
docs,files,PAGES=pickle.load(open(os.path.join(TMP,"e1.pkl"),"rb"))
def spec(t):return R.specific(t)
def fpset(sub,maxdf=0.15):
    df=defaultdict(int)
    for d in sub:
        for t in set(tokens(d)):df[t]+=1
    return frozenset(t for t,c in df.items() if spec(t) and c/len(sub)<=maxdf)
def share(f,terms):
    p=PAGES[f];return sum(len(x&terms)>=4 for x in p)/len(p)
rnd=random.Random(11)
print("n_cauhoi | số lần kích hoạt | tỷ lệ tệp ĐÚNG MÔN bị xếp 'off'(<30%) | 'low'(30-50%) | tệp NGOÀI MÔN bị xếp 'ok'(>=50%) | |FP| TB")
for n in (15,20,30,45,60,80,100,120,150,len(docs)):
    trials=60 if n<len(docs) else 1
    off=low=bad=tot_on=tot_off=act=0;fps=[]
    for _ in range(trials):
        sub=rnd.sample(docs,n) if n<len(docs) else docs
        terms=fpset(sub)
        if len(terms)<20:continue
        act+=1;fps.append(len(terms))
        for f,lab in files.items():
            s=share(f,terms)
            if lab=="on":
                tot_on+=1;off+=s<0.3;low+=(0.3<=s<0.5)
            elif lab=="off":
                tot_off+=1;bad+=s>=0.5
    KQ.append({"n":n,"on_off":round(100*off/max(1,tot_on),1),"on_low":round(100*low/max(1,tot_on),1),"off_ok":round(100*bad/max(1,tot_off),1),"fp":round(sum(fps)/max(1,len(fps)))})
    print(f"{n:4d} | {act}/{trials} | {100*off/max(1,tot_on):5.1f}% | {100*low/max(1,tot_on):5.1f}% | {100*bad/max(1,tot_off):4.1f}% | {sum(fps)/max(1,len(fps)):.0f}")
save("e1_min_docs.json",KQ)
