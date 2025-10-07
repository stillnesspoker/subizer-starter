import os, tempfile, csv, uuid
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .media import extract_wav_16k
from .asr import transcribe
from .translate import translate_segments
from .srt import to_srt

app = FastAPI(title="Subizer Dev API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job store
JOBS = {}

def load_glossary(path="app/glossary.csv"):
    d = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("term_en") and row.get("term_vi"):
                    d[row["term_en"]] = row["term_vi"]
    return d

def process_video_task(job_id: str, video_path: str):
    """The actual long-running task"""
    print(f"[Job {job_id}] Bắt đầu xử lý video: {video_path}")
    try:
        JOBS[job_id]["status"] = "Đang trích xuất âm thanh..."
        print(f"[Job {job_id}] Đang trích xuất âm thanh...")
        wav = extract_wav_16k(video_path)

        JOBS[job_id]["status"] = "Đang tải mô hình nhận dạng giọng nói (có thể mất vài phút)..."
        print(f"[Job {job_id}] Đang tải mô hình...")
        segs_en = transcribe(wav)

        JOBS[job_id]["status"] = "Đang dịch phụ đề..."
        print(f"[Job {job_id}] Đang dịch phụ đề...")
        glossary = load_glossary()
        def tm_lookup(_s: str): return None, 0.0
        segs_vi = translate_segments(segs_en, glossary, tm_lookup)
        
        JOBS[job_id]["status"] = "Đang tạo file SRT..."
        print(f"[Job {job_id}] Đang tạo file SRT...")
        srt_text = to_srt(segs_vi)

        out_path = tempfile.mktemp(suffix=".srt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(srt_text)

        print(f"[Job {job_id}] Xử lý hoàn tất. Kết quả: srt={out_path}")
        JOBS[job_id]["status"] = "Hoàn thành"
        JOBS[job_id]["result"] = {"srt": out_path, "segments": segs_vi}

    except Exception as e:
        print(f"[Job {job_id}] Gặp lỗi: {e}")
        JOBS[job_id]["status"] = "Lỗi"
        JOBS[job_id]["error"] = str(e)


@app.get("/health")
def health():
    return {"ok": True}

@app.post("/upload")
async def upload(background_tasks: BackgroundTasks, video: UploadFile = File(...)):
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {"status": "Đang lưu tệp..."}

    # Save upload to tmp
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(video.filename)[1]) as f:
        content = await video.read()
        f.write(content)
        video_path = f.name
    
    background_tasks.add_task(process_video_task, job_id, video_path)
    
    return JSONResponse({"job_id": job_id})

@app.get("/status/{job_id}")
def get_status(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        return JSONResponse({"status": "Không tìm thấy job"}, status_code=404)
    return JSONResponse(job)


@app.get("/download_srt")
def download_srt(path: str):
    return FileResponse(path, media_type="text/plain", filename="sub_vi.srt")