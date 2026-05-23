import streamlit as st
import requests
import os
from datetime import datetime

# Flask backend URL
FLASK_URL = os.getenv("FLASK_URL", "http://127.0.0.1:5000")

# ---------------------- PAGE CONFIG ----------------------
st.set_page_config(
    page_title="Deepfake Detection System",
    page_icon="🧠",
    layout="centered"
)

# ---------------------- CUSTOM STYLING ----------------------
st.markdown("""
<style>
body {
    background: #f7f9fc;
    font-family: "Inter", sans-serif;
}
.stTabs [data-baseweb="tab-list"] {
    justify-content: center;
    border-bottom: 2px solid #E0E0E0;
}
.stTabs [data-baseweb="tab"] {
    padding: 10px 25px;
    border-radius: 10px;
    margin: 0 5px;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background-color: #4f46e5 !important;
    color: white !important;
}
.result-box {
    background: rgba(255,255,255,0.9);
    border-radius: 16px;
    padding: 20px 25px;
    box-shadow: 0 8px 25px #808080;
    text-align: center;
    margin-top: 25px;
    backdrop-filter: blur(12px);
    transition: transform 0.25s ease;
}
.result-box:hover {
    transform: translateY(-3px);
}
.result-label {
    font-size: 32px;
    font-weight: 700;
    margin-top: 5px;
    margin-bottom: 10px;
}
.real {
    color: #16a34a;
}
.fake {
    color: #dc2626;
}
.confidence-container {
    background: #e5e7eb;
    height: 24px;
    border-radius: 12px;
    overflow: hidden;
    position: relative;
    margin: 12px auto;
    width: 80%;
}
.confidence-bar {
    height: 100%;
    border-radius: 12px;
    transition: width 1.2s ease-in-out;
    background: linear-gradient(90deg, #22c55e, #15803d);
    animation: glow 1.5s infinite alternate;
}
.fake-bar {
    background: linear-gradient(90deg, #ef4444, #b91c1c);
}
@keyframes glow {
    from { box-shadow: 0 0 8px rgba(0,0,0,0.2); }
    to { box-shadow: 0 0 16px rgba(0,0,0,0.4); }
}
.analyze-btn {
    display: flex;
    justify-content: center;
    margin-top: 20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------------- HEADER ----------------------
st.title("🧠 Deepfake Detection System")
st.markdown("Upload an **image or video** to determine if it's AI-generated or real.")

if "history" not in st.session_state:
    st.session_state.history = []

# ---------------------- CONFIDENCE BAR FUNCTION ----------------------
def render_confidence_bar(label, confidence):
    percent = round(confidence * 100, 2)
    color_class = "fake-bar" if label == "AI-Generated" else ""
    st.markdown(f"""
        <div class="confidence-container">
            <div class="confidence-bar {color_class}" style="width: {percent}%;"></div>
        </div>
        <p><b>Confidence:</b> {percent}%</p>
    """, unsafe_allow_html=True)

# ---------------------- DETECTION TABS ----------------------
tab1, tab2, tab3 = st.tabs(["📷 Image Detection", "🎥 Video Detection", "📊 Detection History"])

# ================= IMAGE DETECTION =================
with tab1:
    st.subheader("Detect Deepfakes in Images")
    image_file = st.file_uploader("Upload an Image", type=["jpg", "jpeg", "png"], label_visibility="collapsed")

    if image_file:
        st.image(image_file, caption="Uploaded Image", width=300)

        if st.button("Analyze Image", use_container_width=True, type="primary"):
            files = {"file": (image_file.name, image_file, image_file.type)}
            with st.spinner("🔍 Analyzing image..."):
                response = requests.post(f"{FLASK_URL}/upload", files=files)

            if response.status_code == 200:
                data = response.json()
                label_raw = data["deepfake_label"].lower()
                confidence = data["confidence"]

                label = "Real" if label_raw == "human" else "AI-Generated"
                color_class = "real" if label == "Real" else "fake"

                st.markdown(f"""
                    <div class="result-box">
                        <div class="result-label {color_class}">{label}</div>
                """, unsafe_allow_html=True)

                render_confidence_bar(label, confidence)

                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown('<div class="analyze-btn">', unsafe_allow_html=True)
                if st.button("Analyze Another"):
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

                st.session_state.history.append({
                    "type": "Image",
                    "filename": image_file.name,
                    "label": label,
                    "confidence": confidence,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            else:
                st.error(f"Error: {response.text}")

# ================= VIDEO DETECTION =================
with tab2:
    st.subheader("Detect Deepfakes in Videos")
    video_file = st.file_uploader("Upload a Video", type=["mp4", "avi", "mov", "mkv"], label_visibility="collapsed")

    if video_file:
        import cv2
        import tempfile

        # Save temporarily to check dimensions
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(video_file.read())

        cap = cv2.VideoCapture(tfile.name)
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        cap.release()

        video_file.seek(0)  # Reset pointer after reading

        # If portrait video
        if height > width:
            col1, col2, col3 = st.columns([1, 1.5, 1])
            with col2:
                st.video(video_file)
        else:
            # Landscape → normal full width
            st.video(video_file)


        if st.button("Analyze Video", use_container_width=True, type="primary"):
            files = {"file": (video_file.name, video_file, video_file.type)}
            with st.spinner("🎞️ Analyzing video frames..."):
                response = requests.post(f"{FLASK_URL}/uploadVideo", files=files)

            if response.status_code == 200:
                data = response.json()
                label_raw = data["video_label"].lower()
                avg_confidence = data["average_confidence"]

                label = "Real" if label_raw == "real" else "AI-Generated" 
                color_class = "real" if label == "Real" else "fake"

                st.markdown(f"""
                    <div class="result-box">
                        <div class="result-label {color_class}">{label}</div>
                """, unsafe_allow_html=True)

                render_confidence_bar(label, avg_confidence)

                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown('<div class="analyze-btn">', unsafe_allow_html=True)
                if st.button("Analyze Another Video"):
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

                st.session_state.history.append({
                    "type": "Video",
                    "filename": video_file.name,
                    "label": label,
                    "confidence": avg_confidence,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            else:
                st.error(f"Error: {response.text}")

# ================= HISTORY =================
with tab3:
    st.subheader("🧾 Detection History")
    if st.session_state.history:
        for record in reversed(st.session_state.history[-10:]):
            color_class = "real" if record['label'] == "Real" else "fake"
            st.markdown(f"""
                <div class="result-box">
                    <div class="result-label {color_class}">{record['label']}</div>
                    <p><b>{record['type']}</b> — {record['filename']}</p>
            """, unsafe_allow_html=True)
            render_confidence_bar(record['label'], record['confidence'])
            st.markdown(f"<p><i>{record['time']}</i></p></div>", unsafe_allow_html=True)
    else:
        st.info("No detections yet. Upload an image or video to start.")
