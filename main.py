import os, uuid, shutil, subprocess
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
app = FastAPI(title="CINEAI Cloud Starter")
app.mount("/web", StaticFiles(directory=ROOT / "web"), name="web")

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "web" / "index.html").read_text()

@app.get("/api/health")
def health():
    return {"ok": True, "ffmpeg": shutil.which("ffmpeg") is not None}

@app.post("/api/process")
async def process_video(video: UploadFile = File(...)):
    if not video.filename:
        raise HTTPException(400, "Missing filename")
    suffix = Path(video.filename).suffix.lower()
    if suffix not in {".mp4", ".mov", ".mkv", ".webm", ".avi"}:
        raise HTTPException(400, "Unsupported video format")
    if not shutil.which("ffmpeg"):
        raise HTTPException(503, "FFmpeg is not installed on this server")
    job = uuid.uuid4().hex
    source = WORK / f"{job}_input{suffix}"
    output = WORK / f"{job}_cineai.mp4"
    try:
        with source.open("wb") as f:
            shutil.copyfileobj(video.file, f)
        cmd = [
            "ffmpeg", "-y", "-i", str(source),
            "-vf", "scale='min(1920,iw)':-2:force_original_aspect_ratio=decrease,eq=contrast=1.06:saturation=1.12:brightness=0.01,hqdn3d=1.5:1.5:6:6",
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(output)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
        if result.returncode != 0 or not output.exists():
            raise HTTPException(500, "Video processing failed: " + result.stderr[-1200:])
        return {"ok": True, "download_url": f"/api/download/{output.name}", "message": "Basic enhancement complete"}
    finally:
        source.unlink(missing_ok=True)

@app.get("/api/download/{name}")
def download(name: str):
    if "/" in name or "\\\\" in name:
        raise HTTPException(400, "Invalid filename")
    path = WORK / name
    if not path.exists() or not path.is_file():
        raise HTTPException(404, "Output not found")
    return FileResponse(path, media_type="video/mp4", filename="CINEAI_Enhanced.mp4")
