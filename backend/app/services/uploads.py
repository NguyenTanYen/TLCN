from fastapi import HTTPException, UploadFile

CHUNK = 1024 * 1024


async def read_limited(file: UploadFile, limit: int, message: str) -> bytes:
    buf = bytearray()
    while True:
        chunk = await file.read(CHUNK)
        if not chunk:
            break
        buf += chunk
        if len(buf) > limit:
            raise HTTPException(413, message)
    return bytes(buf)
