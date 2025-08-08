from flask import Flask, render_template, request, redirect, url_for
import os
from werkzeug.utils import secure_filename

from utils.document_parser import extract_document_text
from utils.video_transcriber import transcribe_video
from utils.qna_engine import ask_question

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {'mp4', 'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return "No file part"
        file = request.files['file']
        if file.filename == '':
            return "No selected file"
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            return redirect(url_for('results', filename=filename))
    return render_template('index.html')

@app.route('/results', methods=['GET', 'POST'])
def results():
    filename = request.args.get('filename')
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    ext = os.path.splitext(filename)[1].lower()

    display_content = None
    is_video = False

    # Step 1: Extract content
    if ext in ['.pdf', '.docx']:
        content = extract_document_text(file_path)
    elif ext == '.mp4':
        transcript_text, segments = transcribe_video(file_path)
        content = segments  # Send full segment data to Gemini
        is_video = True

        # Create clickable transcript
        display_lines = []
        for seg in segments:
            start = seg['start']
            text = seg['text'].strip()
            link = url_for('play_video', filename=filename, start=start)
            line = f'<a href="{link}" target="_blank">[{start:.2f}s]</a> {text}'
            display_lines.append(line)
        display_content = "<br>".join(display_lines)
    else:
        content = "Unsupported file type."

    # Step 2: Q&A
    answer = None
    if request.method == 'POST':
        question = request.form['question']
        answer = ask_question(content, question, is_video=is_video)

    return render_template('results.html', filename=filename, answer=answer, display_content=display_content)

@app.route('/play_video')
def play_video():
    filename = request.args.get('filename')
    start = float(request.args.get('start', 0))
    return render_template('play_video.html', filename=filename, start=start)

if __name__ == '__main__':
    app.run(debug=True)
