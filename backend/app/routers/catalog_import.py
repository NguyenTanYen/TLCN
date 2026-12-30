from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require
from ..http_utils import XLSX, attachment
from ..services import catalog_import as imp, lms, program_import

router = APIRouter(prefix="/api/import", tags=["Nhập môn học, lớp học phần, phân công bằng Excel"])

MAX_BYTES = 5 * 1024 * 1024


@router.get("/template.xlsx")
def template(scope: str = Query(...), db: Session = Depends(get_db), _=Depends(require("admin"))):
    try:
        data = program_import.template_xlsx(db) if scope == program_import.SCOPE else imp.template_xlsx(db, scope)
    except imp.ImportFileError as ex:
        raise HTTPException(422, str(ex))
    return Response(data, media_type=XLSX, headers=attachment(f"Mau_nhap_{scope}.xlsx"))


@router.post("/catalog")
async def import_catalog(scope: str = Query(...), file: UploadFile = File(...), dry_run: bool = Query(True), db: Session = Depends(get_db), _=Depends(require("admin"))):
    raw = await file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "File quá lớn (tối đa 5 MB)")
    if not raw.startswith(b"PK"):
        raise HTTPException(422, "Cần file Excel định dạng .xlsx (không phải .xls hoặc .csv)")
    try:
        out = program_import.run_import(db, raw, apply=not dry_run) if scope == program_import.SCOPE else imp.run_import(db, raw, apply=not dry_run, scope=scope)
    except imp.ImportFileError as ex:
        raise HTTPException(422, str(ex))
    out["moodle_configured"] = lms.configured()
    if out.get("applied") and out.get("accounts"):
        if not lms.configured():
            out["moodle_accounts"] = {"status": "skipped"}
        else:
            try:
                r = lms.ensure_users([lms.person(a["lecturer_code"], a["full_name"], a["username"]) for a in out["accounts"]])
                out["moodle_accounts"] = {"status": "ok", "created": r.get("created", 0)}
            except lms.MoodleWSError as ex:
                out["moodle_accounts"] = {"status": "error", "message": str(ex)}
    return out
