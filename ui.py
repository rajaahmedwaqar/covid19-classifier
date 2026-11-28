"""Lumen UI: styling and HTML snippets for the Streamlit app (visual layer only)."""
import base64
import io


def flat(s):
    """Collapse multi-line HTML so Streamlit's markdown does not treat indents as code blocks."""
    return "".join(line.strip() for line in s.splitlines())


def data_uri(img, quality=88):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=quality)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Sora:wght@600;700&display=swap');
html, body, .stApp { font-family: 'Inter', system-ui, sans-serif; }
.stApp { background: #070B14; }
.stApp::before, .stApp::after { content: ""; position: fixed; border-radius: 50%; pointer-events: none; z-index: 0; will-change: transform; }
.stApp::before { top: -280px; left: -220px; width: 780px; height: 780px;
  background: radial-gradient(circle, rgba(46,196,182,0.30) 0%, rgba(46,196,182,0) 66%); animation: lm-d1 46s ease-in-out infinite; }
.stApp::after { top: 160px; right: -300px; width: 880px; height: 880px;
  background: radial-gradient(circle, rgba(91,108,255,0.26) 0%, rgba(91,108,255,0) 66%); animation: lm-d2 58s ease-in-out infinite; }
@keyframes lm-d1 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(140px,90px) scale(1.12); } }
@keyframes lm-d2 { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(-160px,70px) scale(1.08); } }
@keyframes lm-rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
@keyframes lm-beam { from { top: -96px; } to { top: 100%; } }
@keyframes lm-outline { 0%,100% { opacity: .35; } 50% { opacity: .8; } }

#MainMenu, footer, .stDeployButton, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { position: relative; z-index: 1; max-width: 920px; padding: 56px 20px 48px; }
[data-testid="stVerticalBlock"] { gap: 1.6rem; }

/* hero */
.lm-hero { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 18px; animation: lm-rise 420ms cubic-bezier(.22,1,.36,1) both; }
.lm-logo { width: 54px; height: 54px; border-radius: 16px; display: flex; align-items: center; justify-content: center;
  background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.12); box-shadow: 0 0 44px -8px rgba(46,196,182,0.6); }
.lm-title { margin: 0; padding: 0; font-family: 'Sora','Inter',sans-serif; font-size: 52px; font-weight: 700; letter-spacing: -0.02em; line-height: 1.05;
  background: linear-gradient(180deg, #FFFFFF 25%, #8FEDE3 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
.lm-sub { margin: 0; padding: 0; font-size: 18px; line-height: 1.55; color: #8EA0B3; }
.lm-steps { list-style: none; margin: 6px 0 0; padding: 0; display: flex; align-items: center; justify-content: center; gap: 10px; flex-wrap: wrap; }
.lm-steps li { display: flex; align-items: center; gap: 10px; }
.lm-pill { display: inline-flex; align-items: center; gap: 8px; height: 32px; padding: 0 14px; border-radius: 999px;
  font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; font-weight: 500; transition: all 300ms cubic-bezier(.22,1,.36,1); }
.lm-pill i { width: 6px; height: 6px; border-radius: 50%; display: inline-block; }
@media (max-width: 560px) { .lm-title { font-size: 40px; } }

/* upload zone */
[data-testid="stFileUploader"] label p { text-align: center; font-family: 'Sora','Inter',sans-serif; font-size: 20px; font-weight: 600; letter-spacing: -0.01em; color: #EAF1F7; }
[data-testid="stFileUploaderDropzone"] { background: rgba(255,255,255,0.05); border: 1.5px dashed rgba(46,196,182,0.55); border-radius: 22px;
  min-height: 230px; padding: 36px 24px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 14px;
  box-shadow: 0 30px 80px -24px rgba(0,0,0,0.65);
  transition: transform 300ms cubic-bezier(.22,1,.36,1), border-color 300ms, background 300ms; }
[data-testid="stFileUploaderDropzone"]:hover { transform: translateY(-3px); border-color: rgba(91,108,255,0.85); background: rgba(255,255,255,0.035); }
[data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderDropzoneInstructions"] span { color: #8EA0B3; }
[data-testid="stFileUploaderDropzone"] button { border-radius: 999px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14); color: #EAF1F7; }
[data-testid="stFileUploaderFile"] { background: rgba(255,255,255,0.05); border-radius: 12px; }

/* glass + stage */
.lm-glass { position: relative; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.10); border-radius: 24px;
  box-shadow: 0 30px 80px -24px rgba(0,0,0,0.65); padding: 24px;
  display: flex; flex-direction: column; gap: 22px; animation: lm-rise 420ms cubic-bezier(.22,1,.36,1) both; }
.lm-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.lm-lbl { font-size: 12px; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; color: #8EA0B3; margin-right: 6px; }
.lm-chip { height: 28px; display: inline-flex; align-items: center; padding: 0 12px; border-radius: 999px; background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.10); font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; color: #B7C4D1; }
.lm-stage { position: relative; width: 100%; max-width: 520px; margin: 0 auto; aspect-ratio: 1 / 1; background: #03060C; border-radius: 18px;
  overflow: hidden; box-shadow: inset 0 0 0 1px rgba(255,255,255,0.08); }
.lm-stage img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; display: block; margin: 0; }
.lm-vig { position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(0,0,0,0.55) 100%); }
.lm-cn { position: absolute; width: 20px; height: 20px; border: 0 solid rgba(127,232,222,0.7); }
.lm-beamwrap { position: absolute; inset: 0; overflow: hidden; pointer-events: none; }
.lm-beam { position: absolute; left: 0; right: 0; top: -96px; height: 96px; animation: lm-beam 1.3s cubic-bezier(.45,0,.55,1) infinite;
  background: linear-gradient(180deg, rgba(46,196,182,0) 0%, rgba(46,196,182,0.22) 100%); border-bottom: 2px solid #8FFFF4; box-shadow: 0 6px 22px 2px rgba(46,196,182,0.75); }
.lm-status { display: inline-flex; align-items: center; justify-content: center; gap: 12px; height: 52px; padding: 0 22px; border-radius: 999px;
  background: rgba(46,196,182,0.10); border: 1px solid rgba(46,196,182,0.35); font-size: 15px; color: #BFF5EF; align-self: center; }

/* buttons */
.stButton, [data-testid="stButton"] { display: flex; justify-content: center; width: auto; }
[data-testid="stElementContainer"]:has([data-testid="stButton"]) { width: 100% !important; display: flex; justify-content: center; }
.stButton > button, [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-secondary"] {
  height: 52px; padding: 0 36px; border-radius: 999px; font-family: 'Sora','Inter',sans-serif; font-size: 16px; font-weight: 600;
  transition: box-shadow 300ms cubic-bezier(.22,1,.36,1), transform 120ms ease; }
[data-testid="stBaseButton-primary"] { border: 0; background: linear-gradient(90deg, #2EC4B6 0%, #5B6CFF 100%); color: #050913;
  box-shadow: 0 10px 32px -10px rgba(46,196,182,0.6); }
[data-testid="stBaseButton-primary"]:hover { color: #050913; box-shadow: 0 14px 44px -6px rgba(46,196,182,0.7), 0 0 0 1px rgba(255,255,255,0.18) inset; border: 0; }
[data-testid="stBaseButton-primary"]:active { transform: translateY(2px); }
[data-testid="stBaseButton-secondary"] { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.12); color: #EAF1F7; font-family: 'Inter', sans-serif; font-weight: 500; font-size: 14px; height: 44px; }
[data-testid="stBaseButton-secondary"]:hover { background: rgba(255,255,255,0.09); border-color: rgba(255,255,255,0.2); color: #EAF1F7; }

.lm-foot { padding-top: 24px; border-top: 1px solid rgba(255,255,255,0.08); text-align: center; font-size: 13px; line-height: 1.6; color: #8EA0B3; }
@media (max-width: 720px) { .stButton > button { width: 100%; } }
@media (prefers-reduced-motion: reduce) { .stApp::before, .stApp::after, .lm-beam { animation: none; } }
</style>
"""

LOGO = (
    '<svg aria-hidden="true" width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="url(#lmg)" stroke-width="1.5" '
    'stroke-linecap="round" stroke-linejoin="round"><defs><linearGradient id="lmg" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#2EC4B6"/><stop offset="1" stop-color="#5B6CFF"/></linearGradient></defs>'
    '<circle cx="12" cy="12" r="10"/><path d="M11 6.5v4.5c0 3.2-1.6 6.2-4 6.6-1.4.2-2-1.4-2-3.9 0-3.4 1.9-6 4-6.7"/>'
    '<path d="M13 6.5v4.5c0 3.2 1.6 6.2 4 6.6 1.4.2 2-1.4 2-3.9 0-3.4-1.9-6-4-6.7"/></svg>'
)
ARROW = ('<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#56677A" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="M13 6l6 6-6 6"/></svg>')


def hero(step):
    """step: 0 = upload, 1 = analyse, 2 = result."""
    pills = []
    for i, label in enumerate(["Upload", "Analyse", "Result"]):
        cur, done = i == step, i < step
        bg = "rgba(46,196,182,0.14)" if cur else "rgba(255,255,255,0.05)" if done else "rgba(255,255,255,0.03)"
        bd = "rgba(46,196,182,0.55)" if cur else "rgba(255,255,255,0.10)"
        fg = "#BFF5EF" if cur else "#EAF1F7" if done else "#8EA0B3"
        dot = "#2EC4B6" if cur else "rgba(46,196,182,0.55)" if done else "rgba(255,255,255,0.25)"
        glow = "0 0 24px -6px rgba(46,196,182,0.8)" if cur else "none"
        pills.append(
            f'<li><span class="lm-pill" style="background:{bg};border:1px solid {bd};color:{fg};box-shadow:{glow}">'
            f'<i style="background:{dot}"></i>{label}</span>{ARROW if i < 2 else ""}</li>'
        )
    return flat(
        f'<div class="lm-hero"><div class="lm-logo">{LOGO}</div><div class="lm-title" role="heading" aria-level="1">Lumen</div>'
        f'<p class="lm-sub">Upload a chest CT. Get a clear answer in seconds.</p>'
        f'<ol class="lm-steps" aria-label="Progress">{"".join(pills)}</ol></div>'
    )


CORNERS = (
    '<div style="position:absolute;inset:14px;pointer-events:none">'
    '<div class="lm-cn" style="left:0;top:0;border-left-width:1.5px;border-top-width:1.5px;border-top-left-radius:6px"></div>'
    '<div class="lm-cn" style="right:0;top:0;border-right-width:1.5px;border-top-width:1.5px;border-top-right-radius:6px"></div>'
    '<div class="lm-cn" style="left:0;bottom:0;border-left-width:1.5px;border-bottom-width:1.5px;border-bottom-left-radius:6px"></div>'
    '<div class="lm-cn" style="right:0;bottom:0;border-right-width:1.5px;border-bottom-width:1.5px;border-bottom-right-radius:6px"></div></div>'
)


def stage(img_uri, name, dims, size_kb, beam=False):
    """Glass card with the uploaded scan, file chips and (optionally) the scanning beam."""
    beam_html = '<div class="lm-beamwrap"><div class="lm-beam"></div></div>' if beam else ""
    return flat(
        f'<section class="lm-glass"><div class="lm-row"><span class="lm-lbl">Scan</span>'
        f'<span class="lm-chip" style="color:#EAF1F7">{name}</span><span class="lm-chip">{dims}</span>'
        f'<span class="lm-chip">{size_kb} KB</span></div>'
        f'<div class="lm-stage"><img src="{img_uri}" alt="Uploaded chest CT slice"/><div class="lm-vig"></div>{CORNERS}{beam_html}</div>'
        + ('<div class="lm-status"><span style="width:14px;height:14px;border-radius:50%;border:2px solid rgba(46,196,182,.25);'
           'border-top-color:#2EC4B6;display:inline-block;animation:lm-spin 1s linear infinite"></span>Analysing scan</div>'
           '<style>@keyframes lm-spin{to{transform:rotate(360deg)}}</style>' if beam else "")
        + '</section>'
    )


FOOTER = ('<div class="lm-foot">Trained on 3 classes: Normal, Pneumonia and COVID-19. '
          'Normal and Pneumonia are grouped as Not COVID-19.</div>')


RESULT_TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Sora:wght@600;700&display=swap" media="print" onload="this.media='all'">
<style>
*{box-sizing:border-box}
html,body{margin:0;background:transparent;color:#EAF1F7;font-family:'Inter',system-ui,sans-serif;overflow:hidden}
.res{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:24px;align-items:stretch;padding:4px 2px 12px}
@media(max-width:720px){.res{grid-template-columns:minmax(0,1fr)}}
.glass{position:relative;background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.10);border-radius:24px;box-shadow:0 30px 80px -24px rgba(0,0,0,0.65)}
.glass::before{content:"";position:absolute;left:28px;right:28px;top:-1px;height:1px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,0.45),rgba(255,255,255,0));pointer-events:none}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes inr{from{opacity:0;transform:scale(.9)}to{opacity:1;transform:none}}
.rise{animation:rise 420ms cubic-bezier(.22,1,.36,1) both}.rise2{animation-delay:120ms}
.scan{padding:20px;display:flex;flex-direction:column;gap:14px}
.row{display:flex;align-items:center;justify-content:space-between;gap:8px}
.lbl{font-size:12px;font-weight:500;letter-spacing:.12em;text-transform:uppercase;color:#8EA0B3}
.chip{height:28px;display:inline-flex;align-items:center;padding:0 12px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.10);font-family:'JetBrains Mono',monospace;font-size:12px;max-width:60%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.stage{position:relative;width:100%;aspect-ratio:1/1;background:#03060C;border-radius:18px;overflow:hidden;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}
.stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;display:block}
.hl{position:absolute;inset:0;clip-path:inset(0 0 0 46%)}
.banner{position:absolute;left:0;right:0;top:0;height:34px;display:flex;align-items:center;justify-content:flex-end;gap:8px;padding:0 14px;background:rgba(0,0,0,.8);font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:500}
.banner i{width:7px;height:7px;border-radius:50%;background:#FF5C7A;display:inline-block}
.vig{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 58%,rgba(0,0,0,.55) 100%)}
.cn{position:absolute;width:20px;height:20px;border:0 solid rgba(127,232,222,.7)}
.tags{position:absolute;left:14px;right:14px;bottom:14px;display:flex;justify-content:space-between;pointer-events:none;font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:500;letter-spacing:.08em;text-transform:uppercase}
.tags span{padding:6px 10px;border-radius:999px;background:rgba(7,11,20,.7);border:1px solid rgba(255,255,255,.12)}
.range{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;z-index:3}
.handle{position:absolute;top:0;bottom:0;left:46%;width:0;pointer-events:none;z-index:2}
.handle .line{position:absolute;top:0;bottom:0;left:-1px;width:2px;background:rgba(234,241,247,.92);box-shadow:0 0 14px rgba(46,196,182,.8)}
.knob{position:absolute;top:50%;left:-20px;width:40px;height:40px;margin-top:-20px;border-radius:50%;background:rgba(7,11,20,.72);border:1px solid rgba(255,255,255,.35);display:flex;align-items:center;justify-content:center}
.hint{font-size:13px;color:#8EA0B3;text-align:center}
.nocmp .hl,.nocmp .range,.nocmp .handle,.nocmp .tags,.nocmp .hint{display:none}
.vwrap{position:relative}
.vglow{position:absolute;left:0;right:0;top:6%;bottom:6%;border-radius:50%;background:radial-gradient(closest-side,__GLOW__,rgba(0,0,0,0));pointer-events:none}
.verdict{position:relative;height:100%;overflow:hidden;padding:30px 28px 26px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:18px}
.topbar{position:absolute;left:0;right:0;top:0;height:3px;background:__GRAD__}
.pred{display:flex;align-items:center;gap:10px}
.dot{width:8px;height:8px;border-radius:50%;background:__DOT__;box-shadow:0 0 12px __DOT__}
.vtxt{font-family:'Sora','Inter',sans-serif;font-size:44px;font-weight:700;letter-spacing:-.03em;line-height:1.05;background:__GRAD__;-webkit-background-clip:text;background-clip:text;color:transparent;white-space:nowrap}
.ringbox{position:relative;width:220px;height:220px}
.ring{transition:stroke-dashoffset 1.3s cubic-bezier(.22,1,.36,1)}
.cnt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}
.num{display:flex;align-items:baseline;font-family:'JetBrains Mono',monospace;font-variant-numeric:tabular-nums;line-height:1}
.num b{font-size:56px;font-weight:600;letter-spacing:-.03em}.num span{font-size:24px;font-weight:500;color:#8EA0B3;margin-left:2px}
.reg{font-size:14px;color:#8EA0B3}
@media(prefers-reduced-motion:reduce){.rise{animation:none}.ring{transition:none}}
</style></head><body>
<div class="res">
<section class="glass scan rise __CMP__">
<div class="row"><span class="lbl">Scan</span><span class="chip">__FNAME__</span></div>
<div class="stage" id="stage">
<img src="__ORIG__" alt="Original scan"/>
<div class="hl" id="hl"><img src="__HL__" alt="Scan with highlighted opacities"/>
<div class="banner"><i></i><span>COVID-19 __PCT__%</span></div></div>
<div class="vig"></div>
<div style="position:absolute;inset:14px;pointer-events:none">
<div class="cn" style="left:0;top:0;border-left-width:1.5px;border-top-width:1.5px;border-top-left-radius:6px"></div>
<div class="cn" style="right:0;top:0;border-right-width:1.5px;border-top-width:1.5px;border-top-right-radius:6px"></div>
<div class="cn" style="left:0;bottom:0;border-left-width:1.5px;border-bottom-width:1.5px;border-bottom-left-radius:6px"></div>
<div class="cn" style="right:0;bottom:0;border-right-width:1.5px;border-bottom-width:1.5px;border-bottom-right-radius:6px"></div></div>
<div class="tags"><span>Original</span><span>Highlighted</span></div>
<input class="range" id="rng" type="range" min="0" max="100" step="1" value="46" aria-label="Wipe between original and highlighted scan"/>
<div class="handle" id="hd"><div class="line"></div><div class="knob"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#EAF1F7" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9 7l-5 5 5 5"/><path d="M15 7l5 5-5 5"/></svg></div></div>
</div>
<div class="hint">Drag the divider to compare</div>
</section>
<div class="vwrap rise rise2">
<div class="vglow" aria-hidden="true"></div>
<section class="glass verdict" aria-live="polite">
<div class="topbar"></div>
<div class="pred"><span class="dot"></span><span class="lbl">Prediction</span></div>
<div class="vtxt">__VERDICT__</div>
<div class="ringbox">
<svg width="220" height="220" viewBox="0 0 220 220" aria-hidden="true"><defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="__G1__"/><stop offset="1" stop-color="__G2__"/></linearGradient></defs>
<circle cx="110" cy="110" r="100" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="10"/>
<circle id="ring" class="ring" cx="110" cy="110" r="100" fill="none" stroke="url(#rg)" stroke-width="10" stroke-linecap="round" stroke-dasharray="628.32" stroke-dashoffset="628.32" transform="rotate(-90 110 110)"/></svg>
<div class="cnt" role="img" aria-label="Confidence __PCT__ percent"><div class="num"><b id="num">0.0</b><span>%</span></div><div class="lbl">Confidence</div></div>
</div>
<div class="reg">__REGIONS__</div>
</section></div>
</div>
<script>
(function(){
var pct=__PCT__,C=628.32,ring=document.getElementById('ring'),num=document.getElementById('num');
var rng=document.getElementById('rng'),hl=document.getElementById('hl'),hd=document.getElementById('hd');
function split(v){hl.style.clipPath='inset(0 0 0 '+v+'%)';hd.style.left=v+'%';}
split(46);rng.addEventListener('input',function(e){split(e.target.value);});
var reduce=false;try{reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;}catch(e){}
if(reduce){num.textContent=pct.toFixed(1);ring.style.strokeDashoffset=C*(1-pct/100);}
else{setTimeout(function(){ring.style.strokeDashoffset=C*(1-pct/100);},40);
var t0=performance.now();(function tick(t){var p=Math.min(1,(t-t0)/1300),e=1-Math.pow(1-p,3);num.textContent=(pct*e).toFixed(1);if(p<1)requestAnimationFrame(tick);})(t0);}
function fit(){try{var r=document.querySelector('.res').getBoundingClientRect();window.frameElement.style.height=Math.ceil(r.bottom+16)+'px';}catch(e){}}
window.addEventListener('load',fit);window.addEventListener('resize',fit);
try{new ResizeObserver(fit).observe(document.body);}catch(e){}
})();
</script></body></html>"""


def result_html(orig_uri, hl_uri, fname, covid, pct, n_regions):
    """Self-contained result block: before/after slider + verdict card with animated confidence ring."""
    g1, g2 = ("#FF5C7A", "#FF8A5C") if covid else ("#34E3A5", "#2EC4B6")
    regions = (f"{n_regions} opacity region{'s' if n_regions != 1 else ''} highlighted" if covid and n_regions
               else "No opacity regions highlighted")
    values = {
        "__ORIG__": orig_uri, "__HL__": hl_uri, "__FNAME__": fname, "__PCT__": f"{pct:.1f}",
        "__VERDICT__": "COVID-19" if covid else "No COVID-19", "__REGIONS__": regions,
        "__CMP__": "" if covid else "nocmp", "__G1__": g1, "__G2__": g2,
        "__GRAD__": f"linear-gradient(90deg,{g1} 0%,{g2} 100%)", "__DOT__": g1,
        "__GLOW__": "rgba(255,92,122,0.38)" if covid else "rgba(52,227,165,0.30)",
    }
    html = RESULT_TEMPLATE
    for k, v in values.items():
        html = html.replace(k, v)
    return html
