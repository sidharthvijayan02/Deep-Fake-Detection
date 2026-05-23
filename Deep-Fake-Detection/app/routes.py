from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from . import mysql
from .deepfake_detector import detect_deepfake, detector
from PIL import Image
import cv2
import os

main = Blueprint("main", __name__)

# Allowed file types
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg','webp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}

def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

def allowed_video(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_VIDEO_EXTENSIONS


@main.route("/")
def home():
    return "✅ Flask + MySQL + Deepfake Detector is running!"


# ------------------ USER ROUTES ------------------

@main.route("/add_user", methods=["POST"])
def add_user():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (name, email) VALUES (%s, %s)", (name, email))
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "User added successfully"}), 201


@main.route("/users", methods=["GET"])
def get_users():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, email FROM users")
    users = [{"id": row[0], "name": row[1], "email": row[2]} for row in cur.fetchall()]
    cur.close()
    return jsonify(users), 200


# ------------------ IMAGE UPLOAD ------------------

@main.route("/upload", methods=["POST"])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    if file and allowed_image(file.filename):
        filename = secure_filename(file.filename)
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        os.makedirs(os.path.dirname(upload_path), exist_ok=True)
        file.save(upload_path)

        results = detect_deepfake(upload_path)
        best_result = max(results, key=lambda x: x['score'])
        label = best_result['label']
        confidence = best_result['score']

        return jsonify({
            "message": "Image uploaded successfully",
            "file_path": upload_path,
            "deepfake_label": label,
            "confidence": confidence
        }), 200

    return jsonify({'error': 'Invalid file type'}), 400


# ------------------ VIDEO UPLOAD ------------------
@main.route("/uploadVideo", methods=["POST"])
def upload_video():
    if 'file' not in request.files:
        return jsonify({'error': 'No video uploaded'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    if not allowed_video(file.filename):
        return jsonify({'error': 'Invalid video type'}), 400

    filename = secure_filename(file.filename)
    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    os.makedirs(os.path.dirname(upload_path), exist_ok=True)
    file.save(upload_path)

    cap = cv2.VideoCapture(upload_path)

    if not cap.isOpened():
        return jsonify({'error': 'Failed to process video'}), 500

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    max_frames = 30
    step = max(1, total_frames // max_frames)

    fake_count = 0
    results = []
    count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if count % step == 0:
            try:
                pil_image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                frame_result = detector(pil_image)

                if not frame_result:
                    continue

                results.append(frame_result)

                label = frame_result[0]['label'].lower()
                score = frame_result[0]['score']

                print("Frame label:", label, "Score:", score)

                # Treat anything NOT explicitly real/human as fake
                if label not in ['real', 'human']:
                    fake_count += 1

            except Exception as e:
                print("Frame processing error:", str(e))

        count += 1

    cap.release()

    total_checked = len(results)

    if total_checked == 0:
        return jsonify({
            "message": "Video processed but no frames analyzed",
            "video_label": "UNKNOWN",
            "fake_frames": 0,
            "total_frames_checked": 0,
            "average_confidence": 0
        }), 200

    fake_ratio = fake_count / total_checked

    # More sensitive threshold (20%)
    video_label = "FAKE" if fake_ratio > 0.2 else "REAL"

    # Confidence = fake ratio (cleaner meaning)
    avg_confidence = round(fake_ratio, 4)

    print("Fake frames:", fake_count)
    print("Total checked:", total_checked)
    print("Fake ratio:", fake_ratio)

    return jsonify({
        "message": "Video uploaded successfully",
        "file_path": upload_path,
        "video_label": video_label,
        "fake_frames": fake_count,
        "total_frames_checked": total_checked,
        "average_confidence": avg_confidence
    }), 200
