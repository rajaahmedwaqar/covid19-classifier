"""Sample-scan dock: a small folder at the bottom-right of the screen.

Click it and the sample scans slide out. Drag one into the upload area (or just click it) and it flies into the
uploader, which then runs the normal flow. This lets you demo the app without opening any other window.

How it works: a small script is injected into the page. It builds the folder + tray, animates the drag, and hands
the picture to Streamlit's own file input (as if the user had chosen it), so the app code needs no special path.
"""
import base64
import io
import json
import os

from PIL import Image

SAMPLES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")
EXTS = (".png", ".jpg", ".jpeg")


def load_samples():
    """Read every image in samples/. Optional samples/manifest.json maps file name -> label text."""
    if not os.path.isdir(SAMPLES_DIR):
        return []
    labels = {}
    mpath = os.path.join(SAMPLES_DIR, "manifest.json")
    if os.path.isfile(mpath):
        try:
            with open(mpath, encoding="utf-8") as f:
                labels = json.load(f)
        except Exception:
            labels = {}
    out = []
    for name in sorted(os.listdir(SAMPLES_DIR)):
        if not name.lower().endswith(EXTS):
            continue
        path = os.path.join(SAMPLES_DIR, name)
        with open(path, "rb") as f:
            raw = f.read()
        mime = "image/png" if name.lower().endswith(".png") else "image/jpeg"
        thumb = Image.open(io.BytesIO(raw)).convert("RGB")
        thumb.thumbnail((240, 240))
        buf = io.BytesIO()
        thumb.save(buf, "JPEG", quality=82)
        out.append({
            "name": name,
            "label": str(labels.get(name, "") or ""),
            "data": f"data:{mime};base64," + base64.b64encode(raw).decode(),
            "thumb": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
        })
    return out


CSS = """
<style>
.lm-dock{position:fixed;right:22px;bottom:76px;z-index:2147483000;display:flex;flex-direction:column;align-items:flex-end;gap:12px;font-family:'Inter',system-ui,sans-serif;color:#EAF1F7}
.lm-dock.lm-hidden{display:none}
.lm-folder{position:relative;width:60px;height:60px;border-radius:18px;border:1px solid rgba(255,255,255,.14);background:rgba(16,24,38,.94);cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0;
  box-shadow:0 14px 40px -10px rgba(0,0,0,.7),0 0 30px -8px rgba(46,196,182,.5);transition:transform .25s cubic-bezier(.22,1,.36,1),box-shadow .25s}
.lm-folder:hover{transform:translateY(-3px);box-shadow:0 18px 44px -10px rgba(0,0,0,.7),0 0 38px -4px rgba(46,196,182,.75)}
.lm-folder:focus-visible,.lm-card:focus-visible{outline:2px solid #2EC4B6;outline-offset:3px}
.lm-fsvg{overflow:visible}
.lm-fflap{transform-box:fill-box;transform-origin:50% 100%;transition:transform .35s cubic-bezier(.34,1.4,.64,1)}
.lm-fpaper{transition:transform .35s cubic-bezier(.34,1.4,.64,1)}
.lm-open .lm-fflap{transform:scaleY(.72) skewX(-7deg)}
.lm-open .lm-fpaper{transform:translateY(-5px)}
.lm-badge{position:absolute;top:-7px;right:-7px;min-width:21px;height:21px;padding:0 6px;border-radius:999px;background:linear-gradient(90deg,#2EC4B6,#5B6CFF);color:#050913;font:600 11px/21px 'JetBrains Mono',ui-monospace,monospace;text-align:center;box-sizing:border-box}
.lm-tray{width:min(92vw,440px);box-sizing:border-box;padding:14px 14px 16px;border-radius:22px;background:rgba(14,21,34,.97);border:1px solid rgba(255,255,255,.12);
  box-shadow:0 30px 80px -20px rgba(0,0,0,.8);opacity:0;transform:translateY(16px) scale(.94);transform-origin:bottom right;pointer-events:none;
  transition:opacity .22s ease,transform .38s cubic-bezier(.34,1.3,.64,1)}
.lm-open .lm-tray{opacity:1;transform:none;pointer-events:auto}
.lm-head{display:flex;flex-direction:column;gap:2px;margin:0 2px 12px}
.lm-head b{font:600 12px 'Inter',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#8EA0B3}
.lm-head span{font-size:13px;color:#B7C4D1}
.lm-cards{display:flex;gap:12px;flex-wrap:wrap;justify-content:flex-start}
.lm-card{width:124px;display:flex;flex-direction:column;gap:7px;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;
  opacity:0;transform:translate(26px,52px) scale(.3) rotate(8deg);transition:opacity .25s ease,transform .5s cubic-bezier(.34,1.45,.64,1);transition-delay:calc(var(--i)*70ms)}
.lm-open .lm-card{opacity:1;transform:none}
.lm-card.lm-lifted{opacity:.28 !important;transition-delay:0s}
.lm-card:active{cursor:grabbing}
.lm-card img{width:124px;height:124px;object-fit:cover;border-radius:14px;display:block;background:#03060C;box-shadow:inset 0 0 0 1px rgba(255,255,255,.1),0 10px 26px -10px rgba(0,0,0,.8);pointer-events:none}
.lm-cap{display:flex;flex-direction:column;align-items:flex-start;gap:5px;font:500 11px 'JetBrains Mono',ui-monospace,monospace;color:#B7C4D1}
.lm-cap i{font-style:normal;white-space:nowrap;padding:2px 8px;border-radius:999px;background:rgba(46,196,182,.14);border:1px solid rgba(46,196,182,.4);color:#BFF5EF}
.lm-ghost{position:fixed;left:0;top:0;width:150px;height:150px;z-index:2147483600;border-radius:16px;overflow:hidden;pointer-events:none;will-change:transform;
  box-shadow:0 26px 60px -10px rgba(0,0,0,.85),0 0 0 1px rgba(255,255,255,.28),0 0 44px -4px rgba(46,196,182,.8)}
.lm-ghost img{width:100%;height:100%;object-fit:cover;display:block}
.lm-zone{position:fixed;z-index:2147483100;pointer-events:none;border-radius:22px;border:2px solid #2EC4B6;background:rgba(46,196,182,.09);
  box-shadow:0 0 0 6px rgba(46,196,182,.12),0 0 60px rgba(46,196,182,.45) inset,0 0 44px rgba(46,196,182,.5);animation:lm-pulse 1s ease-in-out infinite}
.lm-zone::after{content:"Drop to analyse";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);padding:9px 18px;border-radius:999px;background:rgba(7,11,20,.85);
  border:1px solid rgba(46,196,182,.6);font:600 14px 'Sora','Inter',sans-serif;color:#BFF5EF}
@keyframes lm-pulse{0%,100%{opacity:.75}50%{opacity:1}}
.lm-ripple{position:fixed;width:24px;height:24px;margin:-12px 0 0 -12px;border-radius:50%;border:2px solid #8FFFF4;z-index:2147483200;pointer-events:none;animation:lm-rip .75s ease-out forwards}
@keyframes lm-rip{to{transform:scale(16);opacity:0}}
[data-testid="stElementContainer"]:has(.lm-dock-marker){display:none}
@media (prefers-reduced-motion:reduce){.lm-card,.lm-tray,.lm-fflap,.lm-fpaper{transition:none}.lm-zone{animation:none}.lm-ripple{display:none}}
@media (max-width:560px){.lm-dock{right:14px;bottom:76px}.lm-card,.lm-card img{width:calc((92vw - 56px)/3)}.lm-card img{height:calc((92vw - 56px)/3)}}
</style>
"""

JS = r"""
<script>
(function(){
var D = __HOST__;           // st.html runs in the app document itself; only our own hidden frame needs the parent
var W = D.defaultView;
if (W.__lmDock) return;                                                // already mounted: keep a single dock
W.__lmDock = true;
var cs = D.createElement('style'); cs.id = 'lm-dock-css'; cs.textContent = __CSS__; D.head.appendChild(cs);   // styles live in the SAME document as the dock
var SAMPLES = __DATA__;
var reduce = false; try { reduce = W.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

var FOLDER = '<svg class="lm-fsvg" viewBox="0 0 64 56" width="36" height="32" fill="none" aria-hidden="true"><defs><linearGradient id="lmfg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2EC4B6"/><stop offset="1" stop-color="#5B6CFF"/></linearGradient></defs>'
  + '<path d="M4 10a4 4 0 0 1 4-4h14l6 6h28a4 4 0 0 1 4 4v28a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z" fill="url(#lmfg)" opacity=".55"/>'
  + '<rect class="lm-fpaper" x="13" y="15" width="38" height="24" rx="3" fill="#EAF1F7" opacity=".92"/>'
  + '<path class="lm-fflap" d="M4 22a4 4 0 0 1 4-4h48a4 4 0 0 1 4 4v24a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z" fill="url(#lmfg)"/></svg>';

function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

var root = D.createElement('div');
root.className = 'lm-dock lm-hidden'; root.id = 'lm-dock';
var cards = SAMPLES.map(function(s, i){
  return '<div class="lm-card" data-i="' + i + '" style="--i:' + i + '" tabindex="0" role="button" aria-label="Use sample scan ' + (i + 1) + '">'
    + '<img src="' + s.thumb + '" alt="" draggable="false"></div>';
}).join('');
root.innerHTML = '<div class="lm-tray" role="dialog" aria-label="Sample scans" aria-hidden="true"><div class="lm-head"><b>Sample scans</b><span>Drag a scan into the upload area, or click it</span></div><div class="lm-cards">' + cards + '</div></div>'
  + '<button class="lm-folder" type="button" aria-expanded="false" aria-label="Open sample scans">' + FOLDER + '<span class="lm-badge">' + SAMPLES.length + '</span></button>';
D.body.appendChild(root);

var folder = root.querySelector('.lm-folder'), tray = root.querySelector('.lm-tray');
function isOpen(){ return root.classList.contains('lm-open'); }
function setOpen(v){ root.classList.toggle('lm-open', v); folder.setAttribute('aria-expanded', v); tray.setAttribute('aria-hidden', !v); }
folder.addEventListener('click', function(){ setOpen(!isOpen()); });
D.addEventListener('keydown', function(e){ if (e.key === 'Escape') setOpen(false); });
D.addEventListener('pointerdown', function(e){ if (isOpen() && !root.contains(e.target)) setOpen(false); });

function zone(){ return D.querySelector('[data-testid="stFileUploaderDropzone"]'); }
setInterval(function(){                                      // the dock only exists while the upload area is on screen
  var z = zone(); root.classList.toggle('lm-hidden', !z); if (!z) setOpen(false);
}, 350);

async function ingest(s){                                    // hand the picture to Streamlit's own uploader
  var blob = await (await fetch(s.data)).blob();
  var file = new File([blob], s.name, { type: blob.type || 'image/png' });
  var input = D.querySelector('[data-testid="stFileUploaderDropzone"] input[type="file"]') || D.querySelector('input[type="file"]');
  if (!input) return;
  var dt = new DataTransfer(); dt.items.add(file); input.files = dt.files;
  input.dispatchEvent(new Event('input', { bubbles: true }));
  input.dispatchEvent(new Event('change', { bubbles: true }));
}

var glow = null;
function showGlow(z){
  var r = z.getBoundingClientRect();
  if (!glow) { glow = D.createElement('div'); glow.className = 'lm-zone'; D.body.appendChild(glow); }
  glow.style.left = r.left + 'px'; glow.style.top = r.top + 'px'; glow.style.width = r.width + 'px'; glow.style.height = r.height + 'px';
}
function hideGlow(){ if (glow) { glow.remove(); glow = null; } }
function over(z, x, y){ var r = z.getBoundingClientRect(), m = 24; return x > r.left - m && x < r.right + m && y > r.top - m && y < r.bottom + m; }

function makeGhost(s, x, y){
  var g = D.createElement('div'); g.className = 'lm-ghost'; g.innerHTML = '<img src="' + s.thumb + '" alt="">'; D.body.appendChild(g);
  place(g, x, y, 0, 1); return g;
}
function place(g, x, y, rot, sc){ g.style.transform = 'translate(' + (x - 75) + 'px,' + (y - 75) + 'px) rotate(' + rot + 'deg) scale(' + sc + ')'; }

function absorb(g, s, x, y){                                  // fly into the upload area ("into the model"), then ingest
  var z = zone(); hideGlow();
  if (!z) { g.remove(); return; }
  var r = z.getBoundingClientRect(), tx = r.left + r.width / 2, ty = r.top + r.height / 2;
  g.style.transition = reduce ? 'opacity .2s' : 'transform .55s cubic-bezier(.55,0,.2,1), opacity .55s ease .1s';
  requestAnimationFrame(function(){
    if (reduce) g.style.opacity = '0'; else { place(g, tx, ty, 0, .12); g.style.opacity = '0'; }
  });
  setTimeout(function(){
    var rp = D.createElement('div'); rp.className = 'lm-ripple'; rp.style.left = tx + 'px'; rp.style.top = ty + 'px'; D.body.appendChild(rp);
    setTimeout(function(){ rp.remove(); }, 800);
    g.remove(); ingest(s); setOpen(false);
  }, reduce ? 200 : 520);
}
function giveBack(g, card){                                   // dropped somewhere else: slide back to the tray
  hideGlow(); var r = card.getBoundingClientRect();
  g.style.transition = 'transform .35s cubic-bezier(.34,1.3,.64,1), opacity .3s ease';
  requestAnimationFrame(function(){ place(g, r.left + r.width / 2, r.top + 62, 0, .8); g.style.opacity = '0'; });
  setTimeout(function(){ g.remove(); card.classList.remove('lm-lifted'); }, 360);
}

var st = null;
root.addEventListener('pointerdown', function(e){
  var card = e.target.closest('.lm-card'); if (!card || (e.button && e.button !== 0)) return;
  st = { s: SAMPLES[+card.dataset.i], card: card, x0: e.clientX, y0: e.clientY, lastX: e.clientX, moved: false, g: null };
  try { card.setPointerCapture(e.pointerId); } catch (err) {}
});
root.addEventListener('pointermove', function(e){
  if (!st) return;
  if (!st.moved && Math.hypot(e.clientX - st.x0, e.clientY - st.y0) > 6) {
    st.moved = true; st.card.classList.add('lm-lifted'); st.g = makeGhost(st.s, e.clientX, e.clientY);
  }
  if (st.moved) {
    var tilt = Math.max(-14, Math.min(14, (e.clientX - st.lastX) * 1.4)); st.lastX = e.clientX;
    place(st.g, e.clientX, e.clientY, tilt, 1.04);
    var z = zone(); if (z && over(z, e.clientX, e.clientY)) showGlow(z); else hideGlow();
  }
});
function finish(e){
  if (!st) return; var cur = st; st = null;
  var z = zone();
  if (cur.moved) {
    if (z && over(z, e.clientX, e.clientY)) { absorb(cur.g, cur.s, e.clientX, e.clientY); cur.card.classList.remove('lm-lifted'); }
    else giveBack(cur.g, cur.card);
  } else if (z) {                                              // a plain click also works (keyboard / touch / no dragging)
    var r = cur.card.getBoundingClientRect(); var g = makeGhost(cur.s, r.left + r.width / 2, r.top + 62);
    absorb(g, cur.s, 0, 0);
  }
}
root.addEventListener('pointerup', finish);
root.addEventListener('pointercancel', function(e){ if (st && st.g) { st.g.remove(); st.card.classList.remove('lm-lifted'); } hideGlow(); st = null; });
root.addEventListener('keydown', function(e){
  var card = e.target.closest && e.target.closest('.lm-card');
  if (card && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault(); var z = zone(); if (!z) return;
    var s = SAMPLES[+card.dataset.i], r = card.getBoundingClientRect(); absorb(makeGhost(s, r.left + r.width / 2, r.top + 62), s, 0, 0);
  }
});
})();
</script>
"""


def dock_html(samples, host="document"):
    data = json.dumps(samples)
    css_text = CSS.replace("<style>", "").replace("</style>", "").strip()
    body = (JS.replace("__HOST__", host).replace("__DATA__", data).replace("__CSS__", json.dumps(css_text))
            .replace("<script>", "", 1).rsplit("</script>", 1)[0])
    # Streamlit's HTML sanitiser mangles scripts that contain HTML-looking strings, so ship the script encoded
    # and let a tiny bootstrap decode and run it.
    enc = base64.b64encode(body.encode("utf-8")).decode()
    boot = ("<script>(function(){var s=document.createElement('script');"
            "s.textContent=decodeURIComponent(escape(atob('" + enc + "')));document.head.appendChild(s);})();</script>")
    return boot + '<div class="lm-dock-marker" style="display:none"></div>'


def mount(st, samples):
    """Render the dock. Uses st.html with JavaScript when available, else a hidden same-origin frame."""
    if not samples:
        return
    html = dock_html(samples)
    try:
        st.html(html, unsafe_allow_javascript=True)
    except TypeError:                           # older Streamlit without unsafe_allow_javascript
        import streamlit.components.v1 as components
        components.html(dock_html(samples, host="window.parent.document"), height=0)
