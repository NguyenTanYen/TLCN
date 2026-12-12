from __future__ import annotations

import contextlib
import io
import os
import shutil
import signal
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path

try:
    import fcntl
except ImportError:
    fcntl = None
    import msvcrt

import pymupdf

TIMEOUT_S = 150
MAX_UNZIPPED = 600 * 1024 * 1024
MAX_PAGES = 2000
LOCK_WAIT_S = 600
LOCK = Path(tempfile.gettempdir()) / "tlcn_soffice.lock"
SUBSTITUTE = {"Calibri": "Liberation Sans", "Calibri Light": "Liberation Sans", "Cambria": "Liberation Serif",
              "Segoe UI": "Liberation Sans", "Tahoma": "Liberation Sans", "Verdana": "Liberation Sans"}


def _profile(work: str) -> None:
    pairs = "".join(
        f'<node oor:name="_{i}" oor:op="replace"><prop oor:name="Always" oor:op="fuse"><value>true</value></prop>'
        f'<prop oor:name="OnScreenOnly" oor:op="fuse"><value>false</value></prop>'
        f'<prop oor:name="ReplaceFont" oor:op="fuse"><value>{a}</value></prop>'
        f'<prop oor:name="SubstituteFont" oor:op="fuse"><value>{b}</value></prop></node>'
        for i, (a, b) in enumerate(SUBSTITUTE.items()))
    conf = ('<?xml version="1.0" encoding="UTF-8"?>\n<oor:items xmlns:oor="http://openoffice.org/2001/registry" '
            'xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<item oor:path="/org.openoffice.Office.Common/Font/Substitution"><prop oor:name="Replacement" oor:op="fuse"><value>true</value></prop></item>'
            f'<item oor:path="/org.openoffice.Office.Common/Font/Substitution/FontPairs">{pairs}</item></oor:items>')
    user = Path(work, "profile", "user")
    user.mkdir(parents=True, exist_ok=True)
    (user / "registrymodifications.xcu").write_text(conf, encoding="utf-8")

ZIP_EXT = {".pptx", ".pptm", ".ppsx", ".docx", ".docm", ".odp", ".odt"}
OLE_EXT = {".ppt", ".doc"}
TEXT_EXT = {".rtf"}
OFFICE_EXT = ZIP_EXT | OLE_EXT | TEXT_EXT
SLIDE_EXT = {".pptx", ".pptm", ".ppsx", ".ppt", ".odp"}
PDF_SUFFIX = " (bản PDF)"


class ConvertError(RuntimeError):
    pass


def ext_of(name: str) -> str:
    return os.path.splitext(name or "")[1].lower()


def is_office(name: str) -> bool:
    return ext_of(name) in OFFICE_EXT


def accepted_label() -> str:
    return ", ".join(sorted(e.lstrip(".") for e in OFFICE_EXT))


def check_input(data: bytes, name: str) -> None:
    ext = ext_of(name)
    if not data:
        raise ConvertError("Tệp rỗng")
    if ext in ZIP_EXT:
        if data[:4] != b"PK\x03\x04":
            raise ConvertError(f"Tệp {ext} không đúng định dạng (không phải tệp Office/OpenDocument hợp lệ)")
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > MAX_UNZIPPED:
                    raise ConvertError("Tệp giải nén quá lớn, không đổi sang PDF")
                if any(i.flag_bits & 0x1 for i in z.infolist()):
                    raise ConvertError("Tệp có mật khẩu, không đọc được")
        except zipfile.BadZipFile as ex:
            raise ConvertError(f"Tệp {ext} bị hỏng: {ex}") from ex
    elif ext in OLE_EXT:
        if data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
            raise ConvertError(f"Tệp {ext} không đúng định dạng")
    elif ext in TEXT_EXT:
        if not data.lstrip()[:5].lower() == b"{\\rtf":
            raise ConvertError("Tệp .rtf không đúng định dạng")
    else:
        raise ConvertError(f"Chưa hỗ trợ đuôi {ext or '(không có)'}")


def pdf_name(name: str) -> str:
    stem = os.path.splitext(name)[0] or "hoc_lieu"
    return f"{stem}{PDF_SUFFIX}.pdf"[:250]


@contextlib.contextmanager
def _exclusive(path: Path, wait: float = LOCK_WAIT_S):
    with open(path, "a+") as lock:
        deadline = time.monotonic() + wait
        while True:
            try:
                if fcntl:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                else:
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise ConvertError("Hệ thống đang đổi tệp khác quá lâu, hãy thử lại sau ít phút") from None
                time.sleep(0.5)
        try:
            yield
        finally:
            if not fcntl:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def _kill(proc: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def soffice_path() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def available() -> bool:
    return soffice_path() is not None


def to_pdf(data: bytes, name: str, timeout: float = TIMEOUT_S) -> bytes:
    check_input(data, name)
    exe = soffice_path()
    if not exe:
        raise ConvertError("Máy chủ chưa cài LibreOffice nên chưa đổi được sang PDF – hãy xuất sang PDF rồi tải lên")
    ext = ext_of(name)
    work = tempfile.mkdtemp(prefix="doi_pdf_")
    try:
        src, out = Path(work, f"tai_lieu{ext}"), Path(work, "out")
        out.mkdir()
        src.write_bytes(data)
        _profile(work)
        cmd = [exe, "--headless", "--norestore", "--nolockcheck", "--nodefault", "--nologo", "--nofirststartwizard",
               f"-env:UserInstallation={Path(work, 'profile').as_uri()}", "--convert-to", "pdf", "--outdir", str(out), str(src)]
        if os.name == "nt":
            env = {**os.environ, "TEMP": work, "TMP": work}
        else:
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": work, "LANG": "C.UTF-8", "TMPDIR": work}
        with _exclusive(LOCK):
            proc = subprocess.Popen(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
            try:
                proc.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                _kill(proc)
                raise ConvertError(f"Đổi sang PDF quá {int(timeout)} giây – tệp quá nặng, hãy xuất sang PDF rồi tải lên") from None
            finally:
                if proc.poll() is None:
                    _kill(proc)
        pdf = Path(out, "tai_lieu.pdf")
        if not pdf.is_file():
            raise ConvertError("LibreOffice không đọc được tệp này (tệp hỏng, có mật khẩu hoặc định dạng không hỗ trợ)")
        result = pdf.read_bytes()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    _verify(result)
    return result


def _verify(pdf: bytes) -> None:
    if pdf[:4] != b"%PDF":
        raise ConvertError("Kết quả đổi sang PDF không hợp lệ")
    try:
        with pymupdf.open(stream=pdf, filetype="pdf") as doc:
            n = doc.page_count
    except Exception as ex:
        raise ConvertError(f"Kết quả đổi sang PDF không đọc được: {ex}") from ex
    if n < 1:
        raise ConvertError("Tệp không có trang nào sau khi đổi sang PDF")
    if n > MAX_PAGES:
        raise ConvertError(f"Quá nhiều trang sau khi đổi ({n}), tối đa {MAX_PAGES}")


FRAGMENT_LIMIT = 0.02


def quality_note(pdf: bytes) -> str | None:
    try:
        with pymupdf.open(stream=pdf, filetype="pdf") as doc:
            lines = [ln.strip() for page in doc for ln in page.get_text().splitlines() if ln.strip()]
    except Exception:
        return None
    lone = sum(1 for ln in lines if len(ln) == 1 and not ln.isascii() and ln.isalpha())
    if len(lines) >= 20 and lone / len(lines) >= FRAGMENT_LIMIT:
        return ("Một số chữ có dấu trong tệp bị tách rời sau khi đổi sang PDF (phông không đủ chữ Việt) – "
                "nên xuất PDF từ chính PowerPoint/Word rồi tải bản PDF lên để tìm kiếm chính xác hơn")
    return None
