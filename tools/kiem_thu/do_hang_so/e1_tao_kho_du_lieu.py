import json,glob,os,collections,itertools,statistics,pickle
from chung import *
import pymupdf
from app.services.rag.search import tokens
from app.services.rag import relevance as R
D=DATA+os.sep
qs=json.load(open(D+"cau_hoi.json",encoding="utf-8")); dc=json.load(open(D+"de_cuong.json",encoding="utf-8"))
docs=[c[1] for c in dc["clos"]]+[q["noi_dung"]+"\n"+"\n".join(q["phuong_an"]) for q in qs]
CORPUS={"on":["C2.pdf","Chuong_2_-_DWH","Kimball-Dimensional","Becker","Rainardi","ETL.pdf","Data_Warehousing_Fundamentals","Expert_Cube","Deciphering","Chuong_4_OLAP","OLAP QUERIES"],
"adj":["Carlo_Vercellis","Database-System-Concepts","Slide_BigData"],
"off":["CTDT_CNTT","CTDT_KTDL","QDCTDT-CapNhat-KeToan","studocu","SLIDE_-_TLCN","Phieu_tra_loi_Python","AnToanThongTin.2026","CongNgheThongTin_Viet-Nhat.2026","14_Nganh","15_Nganh","16_Nganh","Xay_Dung_He_Thong"],
"en":["Beerepoot","Hall_2020","Han_2024","LeThiBichHang","Malhotra","Pham_2025a","Pham_2025b","PhamDucMinh","Quaigrain","VoThiKimAnh"]}
for xl in [x for x in os.environ.get("CAU_HOI_THEM", os.path.join(REPO, "docs", "kiem_thu", "cau_hoi_G4", "cau_hoi_G4.xlsx")).split(os.pathsep) if x]:
    if os.path.exists(xl):
        import openpyxl
        for r in list(openpyxl.load_workbook(xl, read_only=True).active.iter_rows(values_only=True))[1:]:
            if r and r[0]:
                docs.append("\n".join(str(c) for c in r[:11] if c))
files={}
for lab,ps in CORPUS.items():
    for p in ps:
        f=pdf(p,(".pdf",".pptx"))
        if f is None:
            print("thiếu tệp:",p)
            continue
        files[f]=lab
PAGES={}
for f,lab in files.items():
    PAGES[f]=R.strip_boilerplate(pages_of(f))
    print(lab,len(PAGES[f]),os.path.basename(f)[:45],flush=True)
import pickle; pickle.dump((docs,files,PAGES),open(os.path.join(TMP,"e1.pkl"),"wb"))
