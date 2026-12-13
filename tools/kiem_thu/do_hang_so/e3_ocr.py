from chung import *
import sys,glob,time,json,re,warnings
import pymupdf
from collections import Counter
from app.services.rag import ocr
W=re.compile(r"\w+",re.U)
files=first("Chuong_2_-_DWH","Slide_BigData","Beerepoot")
pages=[]
for f in files:
    d=fitz=pymupdf.open(f)
    n=len(d);idx=[i for i in range(0,n,max(1,n//5))][:5]
    for i in idx:
        t=d[i].get_text()
        if len(W.findall(t))>=25:pages.append((f,i,d[i],t))
print(len(pages),"trang")
def f1(ref,hyp):
    r,h=Counter(ref),Counter(hyp);c=sum((r&h).values())
    p=c/max(1,sum(h.values()));rc=c/max(1,sum(r.values()));return p,rc
out={}
for dpi in (100,150,200,300):
    t0=time.time();raw=[]
    for f,i,pg,t in pages:
        png=pg.get_pixmap(dpi=dpi).tobytes("png");raw.append(ocr._tsv(png))
    el=(time.time()-t0)/len(pages)
    for mc in (0,30,50,70):
        P=R=0
        for (f,i,pg,t),ws in zip(pages,raw):
            hyp=[x for w in ws if w["conf"]>=mc and not ocr._JUNK.match(w["text"]) for x in W.findall(w["text"].lower())]
            p,r=f1(W.findall(t.lower()),hyp);P+=p;R+=r
        P/=len(pages);R/=len(pages)
        out[f"{dpi}|{mc}"]={"precision":round(P,3),"recall":round(R,3),"s_per_page":round(el,2)}
        print(dpi,mc,round(P,3),round(R,3),round(el,2),"s/trang")
save("e3_ocr.json",out)
