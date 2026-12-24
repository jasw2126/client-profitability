"""Warm editorial look: taupe light, heavy serif headlines, a rotatable-feeling 3D hero."""
import base64
import json
import math
from pathlib import Path

import streamlit as st

# LIME is the main accent (kept as a name so dashboard.py needs no change)
LIME, CORAL, GREY, DEEP = "#D9B99B", "#C8664F", "#7D6F64", "#8C6A50"
FONTS = Path(__file__).parent / "fonts"

def face(name, file, style="normal"):
    data = base64.b64encode((FONTS / file).read_bytes()).decode()
    return (f"@font-face{{font-family:'{name}';font-style:{style};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")

def faces():
    return (face("Abril", "abril-fatface-latin-400-normal.woff2")
            + face("Instrument", "instrument-serif-latin-400-italic.woff2", "italic")
            + face("Figtree", "figtree-latin-wght-normal.woff2"))

CSS = """
.stApp {background: linear-gradient(115deg, transparent 38%, rgba(255,226,196,.09) 48%, transparent 60%),
        radial-gradient(900px 600px at 85% 0%, #5A483B, transparent 70%), #1C1714;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1280px; padding-top: 3.5rem;}
.stApp p, .stApp label, [role="tab"] {font-family: 'Figtree', sans-serif;}
.stApp h1, .stApp h2, .stApp h3, .kpi b {font-family: 'Abril', serif !important; font-weight: 400 !important;}
.hero h1 {font-size: clamp(2.8rem, 5.4vw, 4.8rem); line-height: 1.02; padding: 3rem 0 0;}
.hero em {display: block; font: italic 400 1.1em 'Instrument', serif; color: #E6CDB5;}
.hero p {color: #CBBBAD; max-width: 27rem; margin-top: 1.2rem; font-size: 1.08rem;}
.kpis {display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: .8rem;
       margin: 1rem 0 1.8rem; perspective: 900px;}
.kpi {background: linear-gradient(160deg, rgba(255,240,225,.10), rgba(255,240,225,.03));
      border: 1px solid rgba(255,230,205,.18); border-radius: 6px; padding: 1.1rem 1rem;
      box-shadow: 0 18px 30px -16px rgba(0,0,0,.7); transition: transform .25s;}
.kpi:hover {transform: rotateX(8deg) rotateY(-8deg) translateY(-6px);}
.kpi span {color: #CBBBAD; font-size: .9rem;}
.kpi b {display: block; font-size: 1.75rem; white-space: nowrap;}
.kpi:nth-child(3) {background: #F3EDE6;}
.kpi:nth-child(3) span, .kpi:nth-child(3) b {color: #1C1714;}
[role="tablist"] {gap: .4rem; margin: 0 auto; width: fit-content; max-width: 100%;
                  background: rgba(0,0,0,.25); border-radius: 999px; padding: .35rem;}
[role="tab"] {border-radius: 999px; padding: .35rem 1.2rem !important;}
[role="tab"][aria-selected="true"] {background: #F3EDE6;}
[role="tab"][aria-selected="true"] p {color: #1C1714 !important; font-weight: 600;}
.react-aria-SelectionIndicator, [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {display: none;}
section[data-testid="stSidebar"] {background: #221C18;}
.stDownloadButton button {background: #F3EDE6; color: #1C1714; border-radius: 999px;}
@media (prefers-reduced-motion: reduce) {.kpi {transition: none;}}
"""

def apply():
    st.markdown(f"<style>{faces()}{CSS}</style>", unsafe_allow_html=True)

SCENE = """<style>__FACES__ body{margin:0;background:transparent;font-family:Figtree,sans-serif}
canvas{width:100%;height:430px;cursor:grab;touch-action:pan-y}
div{position:absolute;left:8px;bottom:8px;background:#F3EDE6;color:#1C1714;padding:8px 12px;font-size:12px}</style>
<canvas></canvas><div>400 clients, mostly the largest. Drag to rotate.<br>Sand makes profit, terracotta loses it.</div>
<script>
const pts=__POINTS__, c=document.querySelector('canvas'), g=c.getContext('2d');
let a=0, drag=null, still=matchMedia('(prefers-reduced-motion: reduce)').matches;
c.onpointerdown=e=>{drag=e.clientX;c.setPointerCapture(e.pointerId)}; c.onpointerup=()=>drag=null;
c.onpointermove=e=>{if(drag!==null){a+=(e.clientX-drag)/150;drag=e.clientX}};
function draw(){
  const w=c.clientWidth,h=430,d=devicePixelRatio||1; c.width=w*d;c.height=h*d;g.scale(d,d);
  const R=Math.min(w,h)*.4;
  pts.map(([x,y,z,size,loss])=>{const X=x*Math.cos(a)-z*Math.sin(a), Z=x*Math.sin(a)+z*Math.cos(a), k=3/(3+Z);
    return [w/2+X*R*k, h/2+y*R*k, Z, size*k, loss]}).sort((p,q)=>q[2]-p[2]).forEach(([X,Y,Z,r,loss])=>{
    const s=g.createRadialGradient(X-r*.4,Y-r*.4,r*.1,X,Y,r);
    s.addColorStop(0,loss?'#FFB49F':'#FFF4E6'); s.addColorStop(.55,loss?'#C8664F':'#D9B99B');
    s.addColorStop(1,loss?'#4A1D14':'#4A3527'); g.fillStyle=s; g.globalAlpha=.55+.45*(1-Z)/2;
    g.beginPath();g.arc(X,Y,r,0,7);g.fill()});
  if(drag===null&&!still)a+=.003; requestAnimationFrame(draw)}
draw();
</script>"""

def hero(clients):
    """Headline beside a 3D globe of the 260 highest-revenue and 140 random clients."""
    top = clients.nlargest(260, "revenue")
    s = clients.drop(top.index).sample(min(140, len(clients) - len(top)), random_state=1)
    shown = clients.loc[top.index.append(s.index)]
    biggest, n, pts = shown.revenue.max(), len(shown), []
    for i, row in enumerate(shown.sample(frac=1, random_state=2).itertuples()):
        y = 1 - 2 * (i + .5) / n                       # even spread over a sphere
        ring, turn = (1 - y * y) ** .5, i * 2.39996
        pts.append([round(ring * math.cos(turn), 3), round(y, 3),
                    round(ring * math.sin(turn), 3),
                    round(4 + 15 * (row.revenue / biggest) ** .5, 1), int(row.profit < 0)])
    left, right = st.columns([1.1, 1])
    left.markdown('<div class="hero"><h1>Client<em>Proportion</em></h1><p>Which corporate relationships earn '
                  'more than they cost to serve. Synthetic data, twelve months to 30 November 2026, in USD.</p></div>',
                  unsafe_allow_html=True)
    with right:
        st.iframe(SCENE.replace("__FACES__", faces()).replace("__POINTS__", json.dumps(pts)), height=440)

def money(v):
    sign, v = "-" if v < 0 else "", abs(v)
    if v >= 1e6: return f"{sign}${v/1e6:,.2f}M"
    if v >= 1e3: return f"{sign}${v/1e3:,.1f}K"
    return f"{sign}${v:,.0f}"

def kpis(items):
    cards = "".join(f'<div class="kpi"><span>{label}</span><b>{value}</b></div>' for label, value in items)
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)
