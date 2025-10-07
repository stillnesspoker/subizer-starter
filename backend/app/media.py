import subprocess, tempfile, os

def extract_wav_16k(input_path: str) -> str:
    out = tempfile.mktemp(suffix=".wav")
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-ac", "1", "-ar", "16000",
        "-vn", out
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return out