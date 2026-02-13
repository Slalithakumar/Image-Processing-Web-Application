from flask import Flask, render_template, request, send_from_directory
import cv2, numpy as np, os, base64, uuid, datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'static'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ── helper ────────────────────────────────────────────────────────────────────
def dataurl_to_cv2(data_url: str):
    _, encoded = data_url.split(',', 1)
    img_data = base64.b64decode(encoded)
    nparr = np.frombuffer(img_data, np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

# ── core operation dispatcher ────────────────────────────────────────────────
def apply_operations(img, op, params):
    if op == 'resize':
        w = int(params.get('resize_w', 300) or 300)
        h = int(params.get('resize_h', 300) or 300)
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_LINEAR)

    elif op == 'blur':
        k = int(params.get('blur_k', 51) or 51)
        k = k if k % 2 == 1 else k + 1
        img = cv2.blur(img, (k, k))

    elif op == 'grayscale':
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    elif op == 'rotate':
        angle = float(params.get('angle', 90) or 90)
        h, w = img.shape[:2]
        m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        img = cv2.warpAffine(img, m, (w, h))

    elif op == 'edge':
        blur = cv2.GaussianBlur(img, (3, 3), 0)
        img = cv2.Canny(blur, 50, 150)

    elif op == 'segment':
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        _, img = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    elif op == 'erode':
        kernel = np.ones((3, 3), np.uint8)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        img = cv2.erode(gray, kernel, iterations=1)

    elif op == 'brightness':
        beta = int(params.get('brightness_value', 50) or 50)
        img = cv2.convertScaleAbs(img, alpha=1, beta=beta)

    elif op == 'contrast':
        alpha = float(params.get('contrast_value', 1.5) or 1.5)
        img = cv2.convertScaleAbs(img, alpha=alpha, beta=0)

    return img

# ── routes ───────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html', image_path=None)

@app.route('/process', methods=['POST'])
def process():
    op = request.form.get('operation')
    params = request.form
    img = None

    # Webcam capture
    data_url = request.form.get('capturedImage', '').strip()
    if data_url.startswith('data:image'):
        img = dataurl_to_cv2(data_url)

    # File upload
    if img is None and 'image' in request.files and request.files['image'].filename:
        file = request.files['image']
        img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)

    if img is None:
        return "❌ No image supplied. Capture (or upload) an image first.", 400

    processed = apply_operations(img, op, params)

    filename = f"processed_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.jpg"
    out_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    if len(processed.shape) == 2:
        cv2.imwrite(out_path, processed)
    else:
        cv2.imwrite(out_path, cv2.cvtColor(processed, cv2.COLOR_BGR2RGB))

    return render_template('index.html', image_path=out_path)

@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
