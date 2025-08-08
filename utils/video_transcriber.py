import whisper

model = whisper.load_model("base")  # or "small", "medium", "large"

def transcribe_video(video_path):
    result = model.transcribe(video_path)
    transcript_text = result["text"]
    segments = result["segments"]  # contains timestamps
    return transcript_text, segments  # ✅ Return both
