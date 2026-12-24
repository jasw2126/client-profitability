"""Slate-blue theme with one 3D office tower per client industry."""
import json
import streamlit as st
import streamlit.components.v1 as components

BG, INK = "#565A7A", "#FFFFFF"
LIME, DEEP, GREY, CORAL = "#F4EAD5", "#BFC3E6", "#9599B8", "#17182A"


def money(v):
    sign, v = "-" if v < 0 else "", abs(v)
    if v >= 1e6:
        return f"{sign}${v/1e6:,.2f}M"
    return f"{sign}${v/1e3:,.1f}K" if v >= 1e3 else f"{sign}${v:,.0f}"


def apply():
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&display=swap');
.stApp {{background:linear-gradient(#4A4E6E,{BG} 40%,#4A4E6E);color:{INK}}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label {{font-family:Manrope,sans-serif}}
header[data-testid="stHeader"] {{background:transparent}}
section[data-testid="stSidebar"] {{background:#3E415E}}
.kpis {{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:8px 0 24px}}
.kpi {{padding:18px;border-radius:12px;background:#ffffff17;border:1px solid #ffffff30}}
.kpi span {{display:block;opacity:.8;font-size:14px}}
.kpi b {{font:700 30px Manrope,sans-serif}}
</style>""", unsafe_allow_html=True)


def kpis(items):
    cards = "".join(f'<div class="kpi"><span>{a}</span><b>{b}</b></div>' for a, b in items)
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)


def hero(view):
    g = view.groupby("industry")[["revenue", "cost", "profit"]].sum().sort_values("revenue", ascending=False)
    data = [{"t": t, "r": float(x.revenue), "c": float(x.cost), "rm": money(x.revenue),
             "cm": money(x.cost), "pm": money(x.profit)} for t, x in g.iterrows()]
    components.html(HERO.replace("__DATA__", json.dumps(data)), height=540)


HERO = """
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Manrope,sans-serif;color:#fff;background:#565A7A;border-radius:18px;overflow:hidden}
#w{display:flex;flex-wrap:wrap;height:540px}
#txt{flex:1 1 260px;padding:40px 32px}
h1{font-weight:300;font-size:46px;line-height:1.05;margin:0 0 14px}
p{line-height:1.6;opacity:.85;margin:0 0 20px}
.c{display:inline-block;width:42%;margin:0 6px 8px 0;padding:10px 12px;border-radius:10px;background:#ffffff1c;font-size:13px}
.c b{display:block;font-size:18px}
#s{flex:2 1 340px;height:540px;cursor:grab}
@media(max-width:640px){#w{height:auto}#txt{padding:20px}h1{font-size:30px}p{display:none}#s{height:260px}}
</style>
<div id="w"><div id="txt"><h1>Client<br>proportion</h1>
<p>Which corporate relationships earn more than they cost to serve. Synthetic data, twelve months to 30 November 2026, in USD.</p>
<div id="info" class="c" style="width:85%"></div><p style="font-size:12px">Each tower is an industry. Height is revenue, dark floors are service cost, ivory floors are profit. Hover for figures, drag to rotate.</p></div><div id="s"></div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const D=__DATA__, el=document.getElementById('s');
const info=document.getElementById('info');
const show=d=>info.innerHTML=d?`${d.t}<b>Profit ${d.pm}</b>Revenue ${d.rm}, cost ${d.cm}`:'';
show(D[0]);
const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(32,1,.1,100),
      R=new THREE.WebGLRenderer({antialias:true,alpha:true});
R.setPixelRatio(devicePixelRatio); R.shadowMap.enabled=true; el.appendChild(R.domElement);
const mat=(c,r=.35)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:.15});
function add(g,m,x,y,z,p=scene){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o}
add(new THREE.PlaneGeometry(40,40),mat(0x3F4370,.3),0,-.6,0).rotation.x=-Math.PI/2;
const set=new THREE.Group();scene.add(set);
const max=Math.max(1,...D.map(d=>Math.max(d.r,d.c))), cols=Math.ceil(D.length/2), towers=[];
const ivory=mat(0xF4EAD5), dark=mat(0x17182A), loss=mat(0xC8664F), gap=mat(0x8C90B4);
D.forEach((d,i)=>{
 const x=(i%cols-(cols-1)/2)*1.05, z=i<cols?-.55:.7;
 const n=Math.max(1,Math.round(Math.max(d.r,d.c)/max*14));
 const paid=Math.round(n*Math.min(d.r,d.c)/Math.max(d.r,d.c,1));
 for(let f=0;f<n;f++){
  const m=f<paid?dark:(d.r>=d.c?ivory:loss);
  const o=add(new THREE.BoxGeometry(.68,.15,.68),m,x,-.52+f*.185,z,set);
  add(new THREE.BoxGeometry(.6,.035,.6),gap,x,-.427+f*.185,z,set);
  o.userData=d;towers.push(o);
 }
});
const ray=new THREE.Raycaster(), pt=new THREE.Vector2();
el.addEventListener('pointermove',e=>{const q=el.getBoundingClientRect();
 pt.set((e.clientX-q.left)/q.width*2-1,1-(e.clientY-q.top)/q.height*2);
 ray.setFromCamera(pt,cam);const hit=ray.intersectObjects(towers)[0];if(hit)show(hit.object.userData)});
scene.add(new THREE.HemisphereLight(0xffffff,0x33355a,.75));
const sun=new THREE.DirectionalLight(0xfff1dd,.8);sun.position.set(-4,6,5);sun.castShadow=true;scene.add(sun);
function size(){const w=el.clientWidth,h=el.clientHeight;R.setSize(w,h);cam.aspect=w/h;
 const k=Math.max(1,1.15/cam.aspect);cam.position.set(4*k,4*k,8*k);cam.lookAt(0,.7,0);cam.updateProjectionMatrix()}
addEventListener('resize',size);size();
let last=null;el.onpointerdown=e=>last=e.clientX;onpointerup=()=>last=null;
el.onpointermove=e=>{if(last!==null){set.rotation.y+=(e.clientX-last)*.008;last=e.clientX}};
(function loop(){R.render(scene,cam);requestAnimationFrame(loop)})();
</script>
"""
