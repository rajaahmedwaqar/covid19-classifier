"""Model loading in a background thread.

Importing torch/transformers and reading the weights is slow (seconds on a good machine, much more on a cold
one). Starting it here, in a thread that begins as soon as this module is first imported, means the page can be
drawn and used (upload, preview) while the model loads. `get_model()` waits for it only when it is really needed.
"""
import json
import os
import threading

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
_lock = threading.Lock()
_model = None


def get_model():
    """Return (model, mean, std). Loads once; concurrent callers wait for the same load."""
    global _model
    with _lock:
        if _model is None:
            from transformers import AutoModelForImageClassification
            model = AutoModelForImageClassification.from_pretrained(MODEL_DIR).float().eval()
            with open(os.path.join(MODEL_DIR, "preprocessor_config.json")) as f:
                cfg = json.load(f)
            _model = (model, cfg["image_mean"], cfg["image_std"])
        return _model


def _warm():
    try:
        get_model()
    except Exception:           # the real error surfaces when the user clicks Analyse
        pass


threading.Thread(target=_warm, daemon=True, name="model-warmup").start()
