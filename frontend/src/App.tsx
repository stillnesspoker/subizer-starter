import { useState, useEffect, useRef } from "react";

export default function App() {
  const [videoURL, setVideoURL] = useState<string>();
  const [srtURL, setSrtURL] = useState<string>();
  const [segments, setSegments] = useState<any[]>([]);
  const [jobId, setJobId] = useState<string>();
  const [progress, setProgress] = useState<string>();
  const [error, setError] = useState<string | null>(null);

  const pollingInterval = useRef<number>();

  async function pollStatus(jobId: string) {
    const res = await fetch(`http://localhost:8000/status/${jobId}`);
    if (!res.ok) {
      const t = await res.text();
      throw new Error(t || res.statusText);
    }
    const data = await res.json();
    setProgress(data.status);

    if (data.status === "Hoàn thành") {
      if (pollingInterval.current) clearInterval(pollingInterval.current);
      setSegments(data.result.segments || []);
      const dl = `http://localhost:8000/download_srt?path=${encodeURIComponent(data.result.srt)}`;
      setSrtURL(dl);
      setJobId(undefined);
    } else if (data.status === "Lỗi") {
      if (pollingInterval.current) clearInterval(pollingInterval.current);
      setError(data.error || "Processing failed");
      setJobId(undefined);
    }
  }

  useEffect(() => {
    if (jobId) {
      setProgress("Đang chờ xử lý...");
      pollingInterval.current = setInterval(() => {
        pollStatus(jobId);
      }, 2000);
    } 
    // Cleanup
    return () => {
      if (pollingInterval.current) clearInterval(pollingInterval.current);
    }
  }, [jobId]);

  async function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0]; if (!f) return;
    setVideoURL(URL.createObjectURL(f));
    setSegments([]); setSrtURL(undefined); setError(null); setProgress(undefined);

    const fd = new FormData(); fd.append("video", f);
    try {
      const res = await fetch("http://localhost:8000/upload", { method: "POST", body: fd });
      if (!res.ok) {
        const t = await res.text();
        throw new Error(t || res.statusText);
      }
      const data = await res.json();
      setJobId(data.job_id);
    } catch (err:any) {
      setError(err.message || "Upload/processing failed");
    }
  }

  const busy = !!jobId;

  return (
    <div style={{padding: 16, fontFamily: 'Inter, system-ui, sans-serif'}}>
      <h1>Subizer — Dev</h1>
      <input type="file" accept="video/*" onChange={onUpload} disabled={busy}/>
      {busy && <div><b>Trạng thái:</b> {progress}</div>}
      {error && <div style={{color:'crimson'}}>{error}</div>}
      {videoURL && (
        <div style={{marginTop: 16}}>
          <video src={videoURL} controls width={720}></video>
        </div>
      )}
      {srtURL && (
        <div style={{marginTop: 16}}>
          <a href={srtURL}>Tải SRT tiếng Việt</a>
        </div>
      )}
      {segments.length > 0 && (
        <div style={{marginTop: 24}}>
          <h3>Segments</h3>
          <ol>
            {segments.map((s:any, i:number) => (
              <li key={i}>
                [{s.start.toFixed(2)} → {s.end.toFixed(2)}] {s.text} 
                <br/>
                <strong>VI:</strong> {s.text_vi}
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}