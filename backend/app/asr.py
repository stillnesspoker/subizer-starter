import os
from faster_whisper import WhisperModel

_MODEL = None

def get_model():
    global _MODEL
    if _MODEL is None:
        model_path = "/models/faster-whisper-medium.en"
        device = "cuda" if os.getenv("ASR_USE_CUDA", "0") == "1" else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
        _MODEL = WhisperModel(model_path, device=device, compute_type=compute_type)
    return _MODEL

def transcribe(wav_path: str):
    model = get_model()
    segments, info = model.transcribe(
        wav_path, beam_size=5, vad_filter=True, vad_parameters=dict(min_silence_duration_ms=500)
    )
    out = []
    for seg in segments:
        out.append({
            "start": float(seg.start),
            "end": float(seg.end),
            "text": seg.text.strip()
        })
    return out