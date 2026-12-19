import io
import re
import sys
from pathlib import Path
from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Cm, Pt, RGBColor

root=Path(sys.argv[1])
diagram=Path("D:/3. TLCN/SoDo")
previous=Document(next(Path("D:/3. TLCN/NopBai/Ban_nop_051f7bf6a/BaoCao").glob("*.docx")))
out=root/"Bao_cao_tung_chuong_051f7bf6a"
out.mkdir(exist_ok=True)
refs={
 "anderson":("Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). ","A taxonomy for learning, teaching, and assessing: A revision of Bloom's taxonomy of educational objectives",". Longman. ","https://library.ines.ac.rw/cgi-bin/koha/opac-detail.pl?biblionumber=7417"),
 "aun":("ASEAN University Network. (2020). ","Guide to AUN-QA assessment at programme level"," (Version 4.0). ","https://www.aunsec.org/application/files/2816/7290/3752/Guide_to_AUN-QA_Assessment_at_Programme_Level_Version_4.0_4.pdf"),
 "cormack":("Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. In ","Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval"," (pp. 758–759). Association for Computing Machinery. ","https://doi.org/10.1145/1571941.1572114"),
 "kelley":("Kelley, T. L. (1939). The selection of upper and lower groups for the validation of test items. ","Journal of Educational Psychology, 30","(1), 17–24. ","https://doi.org/10.1037/h0057123"),
 "kuder":("Kuder, G. F., & Richardson, M. W. (1937). The theory of the estimation of test reliability. ","Psychometrika, 2","(3), 151–160. ","https://doi.org/10.1007/BF02288391"),
 "lewis":("Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. ","Advances in Neural Information Processing Systems, 33",", 9459–9474. ","https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html"),
 "moodle-a":("Moodle. (n.d.-a). ","External services"," (Version 4.5). Moodle Developer Resources. ","https://moodledev.io/docs/4.5/apis/subsystems/external"),
 "moodle-b":("Moodle. (n.d.-b). ","Local plugins"," (Version 4.5). Moodle Developer Resources. ","https://moodledev.io/docs/4.5/apis/plugintypes/local"),
 "moodle-c":("Moodle. (n.d.-c). ","Moodle XML format"," (Version 4.5). MoodleDocs. ","https://docs.moodle.org/405/en/Moodle_XML_format"),
 "moodle-d":("Moodle. (n.d.-d). ","Quiz settings"," (Version 4.5). MoodleDocs. ","https://docs.moodle.org/405/en/mod/quiz/mod"),
 "phan":("Phan, T. T. T., Pham, H. T., & Vo, X. T. (2023). Building system for measuring the achievement of expected learning outcomes at program level: Application model at Ho Chi Minh City University of Technology and Education. ","Journal of Technical Education Science, 18","(Special Issue 02), 1–12. ","https://doi.org/10.54644/jte.75B.2023.1292"),
 "quaigrain":("Quaigrain, K., & Arhin, A. K. (2017). Using reliability and item analysis to evaluate a teacher-developed test in educational measurement and evaluation. ","Cogent Education, 4","(1), Article 1301013. ","https://doi.org/10.1080/2331186X.2017.1301013"),
 "reimers":("Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. In K. Inui, J. Jiang, V. Ng, & X. Wan (Eds.), ","Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)"," (pp. 3982–3992). Association for Computational Linguistics. ","https://doi.org/10.18653/v1/D19-1410"),
 "robertson":("Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. ","Foundations and Trends in Information Retrieval, 3","(4), 333–389. ","https://doi.org/10.1561/1500000019"),
 "sentence":("Sentence Transformers. (n.d.). ","paraphrase-multilingual-MiniLM-L12-v2"," [Model card]. Hugging Face. ","https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"),
 "spady":("Spady, W. G. (1994). ","Outcome-based education: Critical issues and answers",". American Association of School Administrators. ","https://files.eric.ed.gov/fulltext/ED380910.pdf")
}
use_refs={"01":list(refs),"02":["phan"],"03":["cormack","moodle-a","moodle-b","robertson","sentence"]}
names=["Mo_dau","Chu_co_so_ly_thuyet","Khao_sat_va_phan_tich_yeu_cau","Thiet_ke_he_thong","Cai_dat_trien_khai_va_kiem_chung","Ket_luan","Phu_luc_so_do_va_doi_chieu"]
names[1]="Co_so_ly_thuyet"
def link(p, url):
    hyperlink=OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=OxmlElement("w:r")
    props=OxmlElement("w:rPr")
    style=OxmlElement("w:rStyle")
    style.set(qn("w:val"),"Hyperlink")
    props.append(style)
    r.append(props)
    t=OxmlElement("w:t")
    t.text=url
    r.append(t)
    hyperlink.append(r)
    p._p.append(hyperlink)
def table(doc,rows):
    tab=doc.add_table(rows=0,cols=len(rows[0]))
    tab.style="Table Grid"
    for i,values in enumerate(rows):
        assert len(values)==len(rows[0]), values
        row=tab.add_row()
        pr=row._tr.get_or_add_trPr()
        pr.append(OxmlElement("w:cantSplit"))
        if i==0:pr.append(OxmlElement("w:tblHeader"))
        for cell,value in zip(row.cells,values,strict=True):
            p=cell.paragraphs[0]
            p.paragraph_format.space_before=Pt(3)
            p.paragraph_format.space_after=Pt(3)
            p.paragraph_format.line_spacing=1.13
            run=p.add_run(value)
            run.font.size=Pt(11)
            if i==0:
                run.bold=True
                sh=OxmlElement("w:shd")
                sh.set(qn("w:fill"),"E7EDF4")
                cell._tc.get_or_add_tcPr().append(sh)
def image_data(path):
    if not path.startswith("@"):
        return (diagram/path).read_bytes()
    match=next(p for p in previous.paragraphs if p.style.name=="Caption Hinh" and p.text.startswith("Hình "+path[1:]+"."))
    blip=match._p.getprevious().xpath(".//a:blip")[0]
    return match.part.related_parts[blip.get(qn("r:embed"))].blob
def picture(doc, line, code, n):
    path,title,note=line[1:].split("|")
    data=image_data(path)
    im=Image.open(io.BytesIO(data))
    w,h=im.size
    scale=min(15.6/w,17.5/h)
    p=doc.add_paragraph()
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next=True
    p.paragraph_format.space_before=Pt(6)
    p.add_run().add_picture(io.BytesIO(data),width=Cm(w*scale))
    cap=doc.add_paragraph()
    cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next=True
    cap.add_run(f"Hình {int(code) if code!='06' else 'PL'}.{n}. {title}").bold=True
    p=doc.add_paragraph()
    p.paragraph_format.space_after=Pt(10)
    p.paragraph_format.left_indent=Cm(.4)
    p.paragraph_format.right_indent=Cm(.4)
    run=p.add_run(("Nguồn hình: báo cáo v47 của nhóm. " if path.startswith("@") else "Nguồn hình: sơ đồ do nhóm xây dựng. ")+note)
    run.italic=True
    run.font.size=Pt(11)
    return path
def setup(s):
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Cm(21)
    sec.page_height=Cm(29.7)
    sec.left_margin=Cm(3.3)
    sec.right_margin=Cm(2.1)
    sec.top_margin=Cm(2.35)
    sec.bottom_margin=Cm(2.25)
    p=sec.header.paragraphs[0]
    p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    r=p.add_run("TIỂU LUẬN CHUYÊN NGÀNH • NHÓM 01")
    r.font.name="Times New Roman"
    r.font.size=Pt(9)
    r.font.color.rgb=RGBColor.from_string("516174")
    p=sec.footer.paragraphs[0]
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement("w:fldSimple")
    field.set(qn("w:instr"),"PAGE")
    p._p.append(field)
    normal=doc.styles["Normal"]
    normal.font.name="Times New Roman"
    normal.font.size=Pt(13)
    normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing=1.33
    normal.paragraph_format.space_after=Pt(6)
    for name,size in [("Title",17),("Heading 1",14),("Heading 2",13)]:
        style=doc.styles[name]
        style.font.name="Times New Roman"
        style.font.size=Pt(size)
        style.font.bold=True
        style.font.color.rgb=RGBColor.from_string("13243A")
        style.paragraph_format.keep_with_next=True
        style.paragraph_format.space_before=Pt(10)
        style.paragraph_format.space_after=Pt(6)
    p=doc.add_paragraph(s,"Title")
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    return doc
text=(root/"content.txt").read_text(encoding="utf-8-sig")
counts={}
for part in text.strip().split("@@")[1:]:
    head,*body=part.strip().splitlines()
    code,title=head.split("|",1)
    doc=setup(title)
    pending=[]
    n=0
    paths=[]
    for line in body+[""]:
        if line.startswith("|"):
            pending.append(line[1:].split("|"))
            continue
        if pending:
            table(doc,pending)
            pending=[]
        if not line.strip():continue
        if line.startswith("# "):doc.add_heading(line[2:],level=1)
        elif line.startswith("## "):doc.add_heading(line[3:],level=2)
        elif line.startswith("!"):
            n+=1
            paths.append(picture(doc,line,code,n))
        elif line.startswith("="):
            p=doc.add_paragraph()
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(line[1:].strip()).bold=True
        else:
            p=doc.add_paragraph(line.replace("; ", ". ").replace("Giám đốc","Giám đốc"))
            if line.startswith("Ghi chú."):
                p.runs[0].italic=True
    if code in use_refs:
        doc.add_heading("Tài liệu tham khảo",level=1)
        for key in use_refs[code]:
            pre,italic,post,url=refs[key]
            p=doc.add_paragraph()
            p.paragraph_format.left_indent=Cm(1.27)
            p.paragraph_format.first_line_indent=Cm(-1.27)
            p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.keep_together=True
            p.add_run(pre)
            p.add_run(italic).italic=True
            p.add_run(post)
            link(p,url)
    doc.core_properties.title=title
    doc.core_properties.author="Nhóm 01"
    doc.save(out/f"{code}_{names[int(code)]}.docx")
    counts[code]=(n,len(use_refs.get(code,[])),paths)
print(counts)
