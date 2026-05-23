from transformers import pipeline
from PIL import Image

# Load model once at startup
detector = pipeline("image-classification", model="umm-maybe/AI-image-detector")

def detect_deepfake(image_path):
    """
    Detects if the given image is AI-generated or not.
    """
    image = Image.open(image_path)
    results = detector(image)
    return [{"label": r["label"], "score": round(r["score"], 4)} for r in results]
