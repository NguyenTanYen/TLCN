from chung import *
import sys,random,json,warnings,itertools
import numpy as np,cv2,fitz
from app.services import paper as P,omr
o=P.SheetOptions(n_questions=40,student_digits=8,version_codes=["01","02"])
L=P.sheet_layout(o)
rnd=random.Random(1);np.random.seed(1)
truth={q:rnd.choice("ABCD") for q in range(1,41)}
page=fitz.open(stream=P.sheet_pdf(o,prefills=[{"student":"22130007","version":"02","answers":{}}]),filetype="pdf")[0]
pix=page.get_pixmap(matrix=fitz.Matrix(150/72,150/72),colorspace=fitz.csGRAY)
base=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width).copy()
s=150/25.4;r=int(L["r"]*s)
pos={(b["q"],b["label"]):(int(b["x"]*s),int(b["y"]*s)) for b in L["answers"]}
def sheet(level,cov,noise):
    g=base.copy()
    for q,l in truth.items():
        x,y=pos[(q,l)]
        m=np.zeros_like(g);cv2.circle(m,(x,y),max(1,int(r*cov)),255,-1)
        g=np.where(m>0,np.minimum(g,level),g).astype(np.uint8)
    if noise:g=np.clip(g.astype(np.float32)+np.random.normal(0,noise,g.shape),0,255).astype(np.uint8)
    return cv2.GaussianBlur(g,(3,3),0)
def acc(g):
    res=omr.read_sheet(g,o);a=res["answers"]
    return sum(a.get(q,"")==truth[q] for q in truth)/40
scen={"tô đậm kín (gray40,cov0.9)":(40,0.9,3),"bút chì vừa (gray110,cov0.9)":(110,0.9,3),"bút chì nhạt (gray170,cov0.9)":(170,0.9,3),
      "tô một nửa ô (gray60,cov0.5)":(60,0.5,3),"tô rất nhạt (gray200,cov0.9)":(200,0.9,3)}
sheets={k:sheet(*v) for k,v in scen.items()}
blank=sheet(255,0.1,3)
out={}
print("FILL_MIN FILL_GAP | "+" | ".join(scen)+" | ô trống bị đọc nhầm (phiếu trắng)")
for fm,fg in itertools.product((0.15,0.20,0.25,0.30,0.40,0.50),(0.08,0.12,0.18,0.25)):
    omr.FILL_MIN,omr.FILL_GAP=fm,fg
    row=[round(acc(g),3) for g in sheets.values()]
    res=omr.read_sheet(blank,o);fp=sum(1 for v in res["answers"].values() if v)
    out[f"{fm}|{fg}"]={"acc":dict(zip(scen,row)),"blank_false_marks":fp}
    print(fm,fg,"|",row,"|",fp,flush=True)
save("e6_omr.json",out)
