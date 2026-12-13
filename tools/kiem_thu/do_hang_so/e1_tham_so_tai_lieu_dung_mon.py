import pickle,os,json,os,warnings
from chung import *
from collections import defaultdict
from app.services.rag.search import tokens
from app.services.rag import relevance as R
docs,files,PAGES=pickle.load(open(os.path.join(TMP,"e1.pkl"),"rb"))
dfs=defaultdict(int)
for d in docs:
    for t in set(tokens(d)):dfs[t]+=1
N=len(docs)
def spec(t,generic=True,minlen=5):
    parts=t.split("_")
    ok=all(w.isascii() and w.isalpha() and w.islower() and len(w)>=3 for w in parts) and len(t)>=minlen
    return ok and (not generic or not all(w in R.GENERIC for w in parts))
def fp(maxdf,generic=True,minlen=5):
    return frozenset(t for t,c in dfs.items() if spec(t,generic,minlen) and c/N<=maxdf)
def share(pages,terms,hits):
    return sum(len(p&terms)>=hits for p in pages)/len(pages)
def table(terms,hits):
    return {f:share(PAGES[f],terms,hits) for f in PAGES}
def summ(sh):
    g=lambda lab:[v for f,v in sh.items() if files[f]==lab]
    on,adj,off=g("on"),g("adj"),g("off")
    return min(on),max(adj,default=0),max(off)
name=lambda f:os.path.basename(f)[9:40]
out={}
t=fp(0.15); print("N docs",N,"fingerprint size (default)",len(t))
sh=table(t,4)
print("=== MẶC ĐỊNH (MAX_DF=15%, 4 thuật ngữ/trang) ===")
for lab in("on","adj","off","en"):
    for f,v in sorted(sh.items(),key=lambda x:-x[1]):
        if files[f]==lab:print(f"{lab:4}{v*100:6.1f}%  {name(f)}")
out["default"]={name(f):round(v,4) for f,v in sh.items()}
out["bai_bao_ngan"]={name(f):round(v,4) for f,v in sh.items() if files[f]=="en"}
print("\n=== QUÉT MAX_DF × số thuật ngữ/trang : (R nhỏ nhất đúng môn | R lớn nhất cùng lĩnh vực | R lớn nhất ngoài môn) ===")
grid=[]
for md in (0.05,0.10,0.15,0.20,0.30,0.50,1.0):
    for h in (1,2,3,4,5,6):
        a,b,c=summ(table(fp(md),h)); grid.append((md,h,len(fp(md)),a,b,c))
        print(f"MAX_DF={md:4.2f} hits={h} |FP|={len(fp(md)):4d}  on_min={a*100:5.1f}  adj_max={b*100:5.1f}  off_max={c*100:5.1f}  {'TÁCH ĐƯỢC' if a>=0.5 and c<0.3 else ''}")
out["grid"]=grid
print("\n=== BỎ DANH SÁCH TỪ PHỔ THÔNG (GENERIC) / ĐỔI ĐỘ DÀI TỐI THIỂU ===")
for gen in (True,False):
    for ml in (4,5,6,8):
        terms=fp(0.15,gen,ml);a,b,c=summ(table(terms,4))
        print(f"generic={gen!s:5} minlen={ml} |FP|={len(terms):4d} on_min={a*100:5.1f} adj_max={b*100:5.1f} off_max={c*100:5.1f}")
print("\n=== ĐỘ ỔN ĐỊNH THEO SỐ CÂU HỎI NỀN (lấy mẫu con, 20 lần) ===")
import random
rnd=random.Random(7)
for n in (15,30,60,100,200):
    res=[]
    for _ in range(20):
        sub=rnd.sample(docs,min(n,N)); df2=defaultdict(int)
        for d in sub:
            for t_ in set(tokens(d)):df2[t_]+=1
        terms=frozenset(t_ for t_,c in df2.items() if spec(t_) and c/len(sub)<=0.15)
        if len(terms)<20: res.append(None);continue
        a,b,c=summ(table(terms,4)); res.append((a,c))
    ok=[r for r in res if r]
    print(f"n={n:3d}: kích hoạt được {len(ok)}/20 lần; on_min trung bình {sum(r[0] for r in ok)/max(1,len(ok))*100:5.1f}%; off_max lớn nhất {max((r[1] for r in ok),default=0)*100:5.1f}%")
save("e1_tai_lieu_dung_mon.json",out)
