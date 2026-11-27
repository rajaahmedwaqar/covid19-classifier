import json, os
import numpy as np
import streamlit as st
import torch
from PIL import Image, ImageDraw
from scipy import ndimage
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
    crop = auto_crop(img.convert("RGB"))
    arr = np.asarray(crop.resize((224, 224), Image.BILINEAR), dtype=np.float32) / 255.0
    arr = (arr - np.array(mean, dtype=np.float32)) / np.array(std, dtype=np.float32)
    return torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0), crop


def predict_with_cam(model, x, target=None):
    """Return softmax probs and a Grad-CAM map (224x224, 0..1) for the target class."""
    with torch.enable_grad():
        x = x.clone().requires_grad_(True)
        out = model(pixel_values=x, output_hidden_states=True)
        probs = torch.softmax(out.logits, dim=-1)[0].detach()
        cls = int(torch.argmax(probs)) if target is None else target
        try:
            maps = [h for h in out.reshaped_hidden_states if h.shape[-1] >= 14]
            feat = maps[-1] if maps else out.reshaped_hidden_states[-1]   # finest sensible stage (14x14)
            grad = torch.autograd.grad(out.logits[0, cls], feat, retain_graph=True, allow_unused=True)[0]
            if grad is None:
                return probs, None
            cam = torch.relu((grad.mean(dim=(2, 3), keepdim=True) * feat).sum(1, keepdim=True))
            cam = torch.nn.functional.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False)[0, 0]
            cam = cam.detach().numpy()
            cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
            return probs, cam
        except Exception:
            return probs, None             # Grad-CAM failed: still return the prediction


def circle_regions(crop, cam, label, thresh=0.6, size=512):
    """Draw ellipses around the strongest-evidence regions and a text label."""
    img = crop.resize((size, size), Image.BILINEAR).convert("RGB")
    cam_big = np.asarray(Image.fromarray((cam * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)) / 255.0
    m = size // 12
    cam_big[:m, :] = 0; cam_big[-m:, :] = 0; cam_big[:, :m] = 0; cam_big[:, -m:] = 0  # ignore borders
    lab, n = ndimage.label(cam_big > thresh)
    d = ImageDraw.Draw(img)
    count = 0
    for sl in ndimage.find_objects(lab)[:8]:
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) * (x1 - x0) < 0.01 * size * size:
            continue
        pad = 10
        d.ellipse([x0 - pad, y0 - pad, x1 + pad, y1 + pad], outline=(255, 40, 40), width=4)
        count += 1
    d.rectangle([0, 0, size, 30], fill=(0, 0, 0))
    d.text((8, 9), label, fill=(255, 255, 255))
    return img, count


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
        x, crop = preprocess(image, mean, std)
        probs, cam = predict_with_cam(model, x)
        covid_idx = labels.index("COVID-19")
        p_covid = probs[covid_idx].item()
        p_not = 1.0 - p_covid                      # Normal + Pneumonia merged
        if p_covid >= 0.5:
            st.subheader(f"Prediction: COVID-19  ({p_covid * 100:.1f}%)")
            _, cam_c = predict_with_cam(model, x, target=covid_idx)
            if cam_c is None:
                st.warning("Could not compute the highlighted regions for this image.")
            else:
                shown, n = circle_regions(crop, cam_c, f"COVID-19 {p_covid * 100:.0f}% - circled = regions driving the prediction")
                st.image(shown, caption=f"Red circles: {n} region(s) the model relied on most for COVID-19", use_container_width=True)
                st.info("Circles come from Grad-CAM (model attention), not from a radiologist. "
                        "They show where the model looked, not confirmed lesions.")
        else:
            st.subheader(f"Prediction: Not COVID-19  ({p_not * 100:.1f}%)")
            st.success("No COVID-19 regions highlighted.")
        st.caption("The model was trained on 3 classes (Normal, Pneumonia, COVID-19). For this demo, Normal and "
                   "Pneumonia are grouped as 'Not COVID-19'. Percentage = model confidence, not a probability of disease.")
