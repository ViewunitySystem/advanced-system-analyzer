# app.py
import os
import shutil
from flask import Flask, request, render_template, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
from cleanup import finde_verlinkte_dateien, finde_zu_loeschende_dateien, ausfuehren

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'html'}

app = Flask(__name__, static_folder='static')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Limit upload size

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Clear upload folder
        if os.path.exists(UPLOAD_FOLDER):
            shutil.rmtree(UPLOAD_FOLDER)
        os.makedirs(UPLOAD_FOLDER)

        files = request.files.getlist('files')
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        return redirect(url_for('review'))
    return render_template('index.html')

@app.route('/review')
def review():
    old_cwd = os.getcwd()
    os.chdir(UPLOAD_FOLDER)
    links = finde_verlinkte_dateien().union({'index.html'})
    unused = finde_zu_loeschende_dateien(links)
    os.chdir(old_cwd)
    return render_template('review.html', unused=unused)

@app.route('/delete', methods=['POST'])
def delete():
    old_cwd = os.getcwd()
    os.chdir(UPLOAD_FOLDER)
    links = finde_verlinkte_dateien().union({'index.html'})
    unused = finde_zu_loeschende_dateien(links)
    result = ausfuehren(unused)
    os.chdir(old_cwd)
    return render_template('result.html', result=result)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
