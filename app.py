import html, importlib, io, json, os, time
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageDraw

import dock
import ui


def _hot_reload(*mods):
    """The file watcher is off (it is slow once torch is loaded), so a running server would keep serving an old
    copy of ui.py / dock.py after a deploy. Reload them whenever their file on disk has changed."""
    for m in mods:
        t = os.path.getmtime(m.__file__)
        if getattr(m, "__lm_mtime__", None) != t:
            importlib.reload(m)
            m.__lm_mtime__ = t


_hot_reload(dock, ui)

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")

st.set_page_config(page_title="Lumen", page_icon="🫁", layout="centered")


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
    import torch
    crop = auto_crop(img.convert("RGB"))
    arr = np.asarray(crop.resize((224, 224), Image.BILINEAR), dtype=np.float32) / 255.0
    arr = (arr - np.array(mean, dtype=np.float32)) / np.array(std, dtype=np.float32)
    return torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0), crop


def predict(model, x):
    import torch
    with torch.inference_mode():
        return torch.softmax(model(pixel_values=x).logits, dim=-1)[0]


@st.cache_data(show_spinner=False, max_entries=8)
def prepare_preview(data):
    """Decode + resize + encode the uploaded image once, not on every Streamlit rerun."""
    image = Image.open(io.BytesIO(data))
    shown = image.convert("RGB")
    shown.thumbnail((768, 768))
    return ui.data_uri(shown), image.size


@st.cache_data(show_spinner=False)
def get_samples():
    return dock.load_samples()


def class_labels():
    """Read the class names from the config file so the page can draw before the model is loaded."""
    with open(os.path.join(MODEL_DIR, "config.json")) as f:
        id2label = json.load(f)["id2label"]
    return [id2label[str(i)] for i in range(len(id2label))]


def lung_mask(gray):
    """Lungs = non-saturated regions fully enclosed by the (saturated white) body wall."""
    from scipy import ndimage as ndi
    sat = ndi.binary_closing(gray >= 235, iterations=2)
    holes = ndi.binary_opening(ndi.binary_fill_holes(sat) & ~sat, iterations=3)
    lab, _ = ndi.label(holes)
    keep = np.zeros_like(holes)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() >= 0.015 * gray.size:
            keep[sl] |= comp
    return ndi.binary_fill_holes(ndi.binary_closing(keep, iterations=8))


def find_opacities(gray, lungs):
    """Bright (white/hazy) patches inside the lungs, ignoring thin vessels."""
    from scipy import ndimage as ndi
    inner = ndi.binary_erosion(lungs, iterations=3)
    if inner.sum() < 500:
        return np.zeros_like(lungs)
    base = np.median(gray[inner])
    bright = inner & (gray > max(base + 32, 120))
    bright = ndi.binary_opening(bright, iterations=2)
    bright = ndi.binary_dilation(ndi.binary_closing(bright, iterations=4), iterations=2)
    lab, _ = ndi.label(bright)
    out = np.zeros_like(bright)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() >= 0.0015 * gray.size:
            out[sl] |= comp
    return out & lungs


def highlight_opacities(crop, label="", size=512, banner=True):
    """Tint and outline the white opacities inside the lungs; optionally add a label banner."""
    from scipy import ndimage as ndi
    img = crop.resize((size, size), Image.BILINEAR).convert("RGB")
    gray = np.asarray(img.convert("L")).astype(np.float32)
    op = find_opacities(gray, lung_mask(gray))
    arr = np.asarray(img).astype(np.float32)
    arr[op] = 0.45 * arr[op] + 0.55 * np.array([255, 60, 60], dtype=np.float32)
    edge = op & ~ndi.binary_erosion(op, iterations=2)
    arr[edge] = [255, 230, 0]
    out = Image.fromarray(arr.astype(np.uint8))
    if banner:
        d = ImageDraw.Draw(out)
        d.rectangle([0, 0, size, 30], fill=(0, 0, 0))
        d.text((8, 9), label, fill=(255, 255, 255))
    lab, n = ndi.label(op)
    return out, n


st.markdown(ui.GLOBAL_CSS, unsafe_allow_html=True)

labels = class_labels()
ss = st.session_state
ss.setdefault("res", None)
ss.setdefault("uk", 0)

hero_ph = st.empty()

if ss.res is not None:
    r = ss.res
    hero_ph.markdown(ui.hero(2), unsafe_allow_html=True)
    block = ui.result_html(r["orig"], r["hl"], html.escape(r["name"]), r["covid"], r["pct"], r["n"])
    if hasattr(st, "iframe"):
        st.iframe(block, height="content")
    else:                                   # older Streamlit
        components.html(block, height=640, scrolling=False)
    if st.button("Analyse another scan"):
        ss.res = None
        ss.uk += 1
        st.rerun()
else:
    upload = st.file_uploader("Drop a chest CT slice (PNG or JPG)", type=["png", "jpg", "jpeg"], key=f"up{ss.uk}")
    if upload is None:
        hero_ph.markdown(ui.hero(0), unsafe_allow_html=True)
    else:
        hero_ph.markdown(ui.hero(1), unsafe_allow_html=True)
        data = upload.getvalue()
        try:
            preview, (w, h) = prepare_preview(data)
        except Exception:                       # not an image, corrupt, or absurdly large (decompression bomb)
            st.error("That file could not be read as an image. Please upload a PNG or JPG chest CT slice.")
            st.stop()
        meta = (html.escape(upload.name), f"{w} × {h}", max(1, round(len(data) / 1024)))
        stage_ph = st.empty()
        stage_ph.markdown(ui.stage(preview, *meta), unsafe_allow_html=True)
        if st.button("Analyse scan", type="primary"):
            stage_ph.markdown(ui.stage(preview, *meta, beam=True), unsafe_allow_html=True)
            t0 = time.time()
            import engine
            model, mean, std = engine.get_model()      # waits only if the background load is still running
            x, crop = preprocess(Image.open(io.BytesIO(data)), mean, std)
            probs = predict(model, x)
            p_covid = probs[labels.index("COVID-19")].item()
            covid = p_covid >= 0.5
            square = crop.resize((512, 512), Image.BILINEAR).convert("RGB")
            hl, n = highlight_opacities(crop, banner=False) if covid else (square, 0)
            time.sleep(max(0.0, 1.3 - (time.time() - t0)))      # one full sweep of the scan beam
            ss.res = {
                "orig": ui.data_uri(square), "hl": ui.data_uri(hl), "name": upload.name,
                "covid": covid, "pct": (p_covid if covid else 1 - p_covid) * 100, "n": n,
            }
            st.rerun()

st.markdown(ui.FOOTER, unsafe_allow_html=True)
dock.mount(st, get_samples())          # sample-scan folder (bottom-right)

import engine          # starts loading the model in a background thread, after the page is drawn
