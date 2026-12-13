from chung import *
import pickle,re,zlib,random,json,glob,fitz
W=re.compile(r"\w+",re.U)
def words(path,maxp=60):
    d=fitz.open(path);t=" ".join(d[i].get_text() for i in range(min(maxp,len(d))));return W.findall(t.lower())
def sh(ws,n):return frozenset(zlib.crc32(" ".join(ws[i:i+n]).encode()) for i in range(max(0,len(ws)-n+1)))
def ov(a,b):return len(a&b)/min(len(a),len(b)) if min(len(a),len(b))>=1 else None
fs={k:pdf(k) for k in ["Chuong_2_-_DWH","C2.pdf","Kimball","Rainardi","Slide_BigData","Beerepoot","Hall_2020"]}
fs={k:v for k,v in fs.items() if v}
OFF=[k for k in ("Slide_BigData","Beerepoot","Hall_2020") if k in fs]
base=words(fs["Chuong_2_-_DWH"],36);print(len(base),"từ gốc")
rnd=random.Random(5)
def edit(ws,rate,kind):
    o=[]
    for w in ws:
        if rnd.random()<rate:
            if kind=="replace":o.append("zz"+str(rnd.randint(0,999)))
            elif kind=="delete":continue
            else:o+= [w,"xx"+str(rnd.randint(0,99))]
        else:o.append(w)
    return o
res={"edit":{},"fp":{}}
print("Sao chép có sửa: tỷ lệ từ bị thay -> share theo N")
for rate in (0,0.01,0.02,0.05,0.10,0.20):
    row={}
    for n in (3,4,5,7,10):
        row[n]=round(ov(sh(base,n),sh(edit(base,rate,"replace"),n)),3)
    res["edit"][rate]=row;print(f"{rate:.2f}",row)
print("Cắt 1 nửa đầu vs cả file (bao hàm)")
half=base[:len(base)//2]
for n in (3,5,10):print(n,round(ov(sh(half,n),sh(base,n)),3))
print("Khác tài liệu (không phải bản sao): share lớn nhất")
pairs=[("Chuong_2_-_DWH","C2.pdf"),("Kimball","Rainardi"),("Chuong_2_-_DWH","Kimball"),("C2.pdf","Rainardi")]+[("Chuong_2_-_DWH",o) for o in OFF]
pairs=[p for p in pairs if p[0] in fs and p[1] in fs]
ws={k:words(v,40) for k,v in fs.items()}
for a,b in pairs:
    row={n:round(ov(sh(ws[a],n),sh(ws[b],n)),3) for n in (3,4,5,7,10)}
    res["fp"][a+"|"+b]=row;print(a,b,len(ws[a]),len(ws[b]),row)
# nguyên văn gốc trong 1 trang cắt: số shingle tối thiểu
print("MIN_SHINGLES: số shingle N=5 của 1 trang / 1 slide:")
d=fitz.open(fs["Chuong_2_-_DWH"]);import statistics
c=[len(sh(W.findall(d[i].get_text().lower()),5)) for i in range(len(d))]
print("slide chương2: median",statistics.median(c),"min",min(c),"max",max(c),"n<60:",sum(x<60 for x in c),"/",len(c))
save("e2_trung_lap.json",res)
