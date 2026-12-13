from chung import *
import sys,glob,random,json,re,time,warnings,itertools
from app.services.rag import ingest,chunk,search
fs=first("Chuong_2_-_DWH","C2.pdf","Kimball")
rnd=random.Random(3)
pages_all=[ingest.read_pdf(f) for f in fs]
SENT=re.compile(r"(?<=[.!?])\s+|\n")
def mkq():
    Q=[]
    for fi,pgs in enumerate(pages_all):
        for p in pgs:
            ss=[s for s in SENT.split(p.text) if len(s.split())>=8]
            if not ss:continue
            s=rnd.choice(ss);ws=[w for w in re.findall(r"\w+",s) if len(w)>2 and w.lower() not in search.STOP]
            if len(ws)<4:continue
            k=max(3,min(6,len(ws)));pick=sorted(rnd.sample(range(len(ws)),k))
            Q.append((fi,p.no," ".join(ws[i] for i in pick)))
    return Q
Q=mkq();print(len(Q),"truy vấn tổng hợp")
def run(label,setup=None):
    old={}
    if setup:
        for (m,k),v in setup.items():
            old[(m,k)]=getattr(m,k);setattr(m,k,v)
    try:
        hits=[0,0];n=0;ind=[]
        for fi,pgs in enumerate(pages_all):
            ps=chunk.build_passages(pgs)
            docs=[(i,search._doc_text(x.title,x.breadcrumb,x.caption,x.body,x.vlm_desc)) for i,x in enumerate(ps)]
            ix=search.Index.build(docs);ind.append((ix,ps))
        npass=sum(len(p) for _,p in ind)
        for fi,pg,q in Q:
            ix,ps=ind[fi];r=ix.score(q,3)
            pgs=[ps[pid].page for pid,_,_ in r]
            n+=1;hits[0]+= (pgs[:1]==[pg]);hits[1]+= pg in pgs
        return {"cfg":label,"passages":npass,"top1":round(hits[0]/n,3),"hit3":round(hits[1]/n,3)}
    finally:
        for (m,k),v in old.items():setattr(m,k,v)
R=[]
def go(label,setup=None):
    r=run(label,setup);R.append(r);print(r,flush=True)
go("mặc định")
for k1 in (0.6,0.9,1.5,2.0):go(f"K1={k1}",{(search,"K1"):k1})
for b in (0.3,0.5,0.9,1.0):go(f"B={b}",{(search,"B"):b})
for tw in (1,3,4):go(f"TITLE_WEIGHT={tw}",{(search,"TITLE_WEIGHT"):tw})
for t,mx,mn in ((200,400,40),(300,600,60),(600,1200,120),(800,1600,160),(100000,100000,0)):
    go(f"chunk TARGET={t} MAX={mx} MIN={mn}",{(chunk,"TARGET"):t,(chunk,"MAX"):mx,(chunk,"MIN"):mn})
save("e5_bm25_chunk.json",R)
