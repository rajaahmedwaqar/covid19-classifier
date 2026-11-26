import json, os
import numpy as np
import streamlit as st
import torch
from PIL import Image
from transformers import AutoModelForImageClassification

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")

st.set_page_config(page_title="CT Scan Classifier", page_icon="🫁", layout="centered")


@st.cache_resource
def load_model():
    model = AutoModelForImageClassification.from_pretrained(MODEL_DIR).float().eval()
    with open(os.path.join(MODEL_DIR, "preprocessor_config.json")) as f:
        cfg = json.load(f)
    return model, cfg["image_mean"], cfg["image_std"]


def auto_crop(img, margin=80, min_frac=0.30):
    """Keep the body region like the training crop did: measure this image's own background
    (top rows) and keep rows/columns that are clearly brighter than it."""
    gray = np.asarray(img.convert("L")).astype(np.float32)
    bg = np.median(gray[:15, :])
    mask = gray > bg + margin
    rows = np.where(mask.mean(axis=1) > min_frac)[0]
    cols = np.where(mask.mean(axis=0) > min_frac)[0]
    if len(rows) == 0 or len(cols) == 0:
        return img
    box = (int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1)
    if (box[2] - box[0]) * (box[3] - box[1]) < 0.25 * img.size[0] * img.size[1]:
        return img                      # crop looks wrong -> keep the original image
    return img.crop(box)


def preprocess(img, mean, std):
    img = auto_crop(img.convert("RGB")).resize((224, 224), Image.BILINEAR)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    arr = (arr - np.array(mean, dtype=np.float32)) / np.array(std, dtype=np.float32)
    return torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0)


st.title("COVID-19 Detection from Chest CT Scans")
st.write(
    "A pre-trained transformer (fine-tuned on the COVIDx CT-3A dataset) classifies a "
    "chest CT slice as **COVID-19**, **Normal** or **Pneumonia**."
)
st.warning(
    "Educational ML prototype for a university course. This is NOT a medical "
    "diagnosis tool and must not be used for clinical decisions."
)

model, mean, std = load_model()
labels = [model.config.id2label[i] for i in range(model.config.num_labels)]

upload = st.file_uploader("Upload a chest CT slice (PNG or JPG)", type=["png", "jpg", "jpeg"])
if upload is not None:
    image = Image.open(upload)
    st.image(image, caption="Uploaded image", use_container_width=True)
    if st.button("Predict", type="primary"):
        with torch.no_grad():
            probs = torch.softmax(model(pixel_values=preprocess(image, mean, std)).logits, dim=-1)[0]
        best = int(torch.argmax(probs))
        st.subheader(f"Prediction: {labels[best]}  ({probs[best].item() * 100:.1f}%)")
        for name, p in zip(labels, probs.tolist()):
            st.write(name)
            st.progress(min(max(p, 0.0), 1.0), text=f"{p * 100:.1f}%")
        st.caption("Confidence scores come from a softmax over the model's three outputs.")
