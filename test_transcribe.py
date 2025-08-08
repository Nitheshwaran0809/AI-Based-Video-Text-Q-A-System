from utils.video_transcriber import transcribe_video

video_path = "static/uploads/sample.mp4"
text, segments = transcribe_video(video_path)

print("Transcript:\n", text)
print("\nTimestamps:")
for seg in segments:
    print(f"{seg['start']} - {seg['end']}: {seg['text']}")
