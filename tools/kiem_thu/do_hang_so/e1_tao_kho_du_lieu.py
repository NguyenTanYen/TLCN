import json,glob,os,collections,itertools,statistics,pickle
from chung import *
import pymupdf
from app.services.rag.search import tokens
from app.services.rag import relevance as R
D=DATA+os.sep
qs=json.load(open(D+"cau_hoi.json",encoding="utf-8")); dc=json.load(open(D+"de_cuong.json",encoding="utf-8"))
docs=[c[1] for c in dc["clos"]]+[q["noi_dung"]+"\n"+"\n".join(q["phuong_an"]) for q in qs]
CORPUS={"on":["C2.pdf","Chuong_2_-_DWH","Kimball-Dimensional","Becker","Rainardi","ETL.pdf","Data_Warehousing_Fundamentals","Expert_Cube","Deciphering"],
"adj":["Carlo_Vercellis","Database-System-Concepts","Slide_BigData"],
"off":["CTDT_CNTT","CTDT_KTDL","QDCTDT-CapNhat-KeToan","studocu","SLIDE_-_TLCN","Phieu_tra_loi_Python"],
"en":["Beerepoot","Hall_2020","Han_2024","LeThiBichHang","Malhotra","Pham_2025a","Pham_2025b","PhamDucMinh","Quaigrain","VoThiKimAnh"]}
files={}
for lab,ps in CORPUS.items():
    for p in ps:
        f=pdf(p)
        if f is None:
            print("thiếu tệp:",p)
            continue
        files[f]=lab
PAGES={}
for f,lab in files.items():
    d=pymupdf.open(f); n=min(len(d),400)
    PAGES[f]=[set(tokens(d[i].get_text())) for i in range(n)]
    print(lab,len(d),os.path.basename(f)[:45],flush=True)
import pickle; pickle.dump((docs,files,PAGES),open(os.path.join(TMP,"e1.pkl"),"wb"))
