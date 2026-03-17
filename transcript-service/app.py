from fastapi import FastAPI, HTTPException
from youtube_transcript_api import YouTubeTranscriptApi

app = FastAPI(title="YouTube Transcript Service")
ytt_api = YouTubeTranscriptApi()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/transcript/{video_id}")
def get_transcript(video_id: str, lang: str = "en"):
    try:
        transcript = ytt_api.fetch(video_id, languages=[lang, "en"])
        segments = transcript.to_raw_data()
        full_text = " ".join(seg["text"] for seg in segments)
        return {
            "video_id": video_id,
            "language": transcript.language_code,
            "transcript": full_text,
            "segments": segments[:5],
            "word_count": len(full_text.split()),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/transcript/{video_id}/summary-ready")
def get_summary_ready(video_id: str, max_words: int = 3000, lang: str = "en"):
    try:
        transcript = ytt_api.fetch(video_id, languages=[lang, "en"])
        segments = transcript.to_raw_data()
        full_text = " ".join(seg["text"] for seg in segments)
        words = full_text.split()
        trimmed = " ".join(words[:max_words])
        return {
            "video_id": video_id,
            "language": transcript.language_code,
            "transcript": trimmed,
            "segments": segments[:5],
            "word_count": len(trimmed.split()),
            "total_words": len(words),
            "trimmed_to": min(max_words, len(words)),
            "was_trimmed": len(words) > max_words,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
