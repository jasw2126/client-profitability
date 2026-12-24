"""Midnight theme. Hero: every client is a light in 3D, regrouping to show where profit comes from."""
import json
import streamlit as st
import streamlit.components.v1 as components

BG, INK = "#0A1024", "#EEF0FA"
# Names kept because dashboard.py imports them.
LIME, DEEP, GREY, CORAL = "#7C9CFF", "#5BC0EB", "#8C86B8", "#FF5D73"


def money(v):
    sign, v = "-" if v < 0 else "", abs(v)
    if v >= 1e6:
        return f"{sign}${v/1e6:,.2f}M"
    return f"{sign}${v/1e3:,.1f}K" if v >= 1e3 else f"{sign}${v:,.0f}"


def apply():
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Abril+Fatface&family=Satisfy&family=Sora:wght@300;500;700&display=swap');
.stApp {{background:{BG};color:{INK}}}
.stApp p,.stApp label {{font-family:Sora,sans-serif;color:{INK}}}
.stApp h1,.stApp h2,.stApp h3 {{font-family:'Abril Fatface',serif;font-weight:400;color:{INK}}}
header[data-testid="stHeader"] {{background:transparent}}
section[data-testid="stSidebar"] {{background:#111935}}
.block-container {{max-width:1320px}}
.kpis {{display:flex;flex-wrap:wrap;margin:14px 0 26px;border-block:1px solid #8C86B855}}
.kpi {{flex:1;min-width:150px;padding:18px 8px}}
.kpi span {{display:block;font-size:13px;opacity:.7}}
.kpi b {{font:400 34px 'Abril Fatface',serif}}
</style>""", unsafe_allow_html=True)


def kpis(items):
    cards = "".join(f'<div class="kpi"><span>{a}</span><b>{b}</b></div>' for a, b in items)
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)


def hero(view):
    rows = [{"id": str(r.client_id), "ind": str(r.industry), "tier": str(r.value_tier),
             "r": float(r.revenue), "p": float(r.profit), "pm": money(r.profit), "rm": money(r.revenue)}
            for r in view.itertuples()]
    components.html(HERO.replace("__DATA__", json.dumps(rows)), height=720)


HERO = """
<link href="https://fonts.googleapis.com/css2?family=Abril+Fatface&family=Satisfy&family=Sora:wght@300;500;700&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Sora,sans-serif;color:#EEF0FA;overflow:hidden}
#s{position:relative;height:720px;cursor:grab;touch-action:pan-y;border-radius:8px;overflow:hidden;
 background:radial-gradient(900px 500px at 55% 45%,#202B5C,#0A1024 75%)}
canvas{display:block}
h1{position:absolute;left:32px;top:24px;margin:0;font:400 52px/1.1 'Abril Fatface',serif;pointer-events:none}
h1 span{display:block;font:400 1.1em/1.2 Satisfy,cursive;color:#7C9CFF}
#note{position:absolute;left:32px;top:168px;max-width:300px;font-size:13px;line-height:1.7;opacity:.75;pointer-events:none}
#tip{position:absolute;right:32px;top:28px;text-align:right;font-size:13px;line-height:1.7;pointer-events:none}
#tip b{display:block;font:400 32px 'Abril Fatface',serif}
nav{position:absolute;left:0;right:0;bottom:20px;display:flex;justify-content:center;gap:8px;flex-wrap:wrap}
button{font:500 13px Sora,sans-serif;color:#EEF0FA;background:#ffffff10;border:1px solid #ffffff30;border-radius:99px;padding:10px 18px;cursor:pointer}
button[aria-pressed=true]{background:#EEF0FA;color:#0A1024}
.l{position:absolute;transform:translateX(-50%);font-size:12px;white-space:nowrap;pointer-events:none;text-shadow:0 1px 8px #000}
@media(max-width:700px){h1{font-size:28px}#note{display:none}#tip{top:96px;left:32px;right:auto;text-align:left}}
</style>
<div id="s"><h1>Who really<span>pays off?</span></h1><div id="note"></div><div id="tip"></div><nav></nav></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const D=__DATA__,el=document.getElementById('s'),N=D.length;
const tip=document.getElementById('tip'),note=document.getElementById('note'),nav=el.querySelector('nav');
const COL={'High Value':'#7C9CFF','Mid Value':'#5BC0EB','Low Value':'#8C86B8','Unprofitable':'#FF5D73'};
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,1,.1,100),R=new THREE.WebGLRenderer({antialias:true,alpha:true});
R.setPixelRatio(Math.min(devicePixelRatio,2));el.prepend(R.domElement);
const world=new THREE.Group();scene.add(world);
const maxR=Math.max(1,...D.map(d=>d.r)),maxP=Math.max(1,...D.map(d=>Math.abs(d.p)));
const inds=[...new Set(D.map(d=>d.ind))],tiers=Object.keys(COL);
const rnd=i=>{const x=Math.sin(i*91.7)*43758.5;return x-Math.floor(x)};
const orb=(i,rad,cx,cy)=>{const y=rnd(i)*2-1,q=rnd(i+N)*6.283,r=rad*Math.cbrt(rnd(i+2*N)),s=Math.sqrt(1-y*y);
 return [cx+r*s*Math.cos(q),cy+r*y,r*s*Math.sin(q)]};

// Profit curve: most profitable client first, height is running total
const order=D.map((d,i)=>i).sort((a,b)=>D[b].p-D[a].p),rank=[],cum=[];
let sum=0;order.forEach((i,k)=>{rank[i]=k;sum+=D[i].p;cum[i]=sum});
const peak=Math.max(1,...cum.map(Math.abs));

const VIEWS=[
 ['Galaxy','Each light is one client. Brighter colours earn more. Coral ones lose money.',
  (d,i)=>{const t=tiers.indexOf(d.tier),q=rnd(i)*6.283,r=1+t*1.05+rnd(i+N)*.8;
   return [r*Math.cos(q),(rnd(i+2*N)-.5)*.5,r*Math.sin(q)]},[]],
 ['Profit curve','Clients lined up from most to least profitable. The line climbs, then falls as losses add up.',
  (d,i)=>[rank[i]/N*10-5,cum[i]/peak*4.6-2.3,(rnd(i)-.5)*.35],[['Most profitable',-4.6,-2.7],['Least profitable',4.6,-2.7]]],
 ['Industries','Clients gathered by industry. Look for clusters with many coral lights.',
  (d,i)=>{const k=inds.indexOf(d.ind),c=Math.ceil(inds.length/2);
   return orb(i,.85,(k%c-(c-1)/2)*2.2,k<c?1.2:-1.5)},
  inds.map((n,k)=>{const c=Math.ceil(inds.length/2);return [n,(k%c-(c-1)/2)*2.2,(k<c?1.2:-1.5)-.95]})],
 ['Revenue and profit','Right means more revenue, higher means more profit.',
  (d,i)=>[Math.sqrt(Math.max(0,d.r)/maxR)*9-4.5,d.p/maxP*2.8-.6,(rnd(i)-.5)*2],[['Low revenue',-4.5,-3],['High revenue',4.5,-3]]]];

const pos=new Float32Array(N*3),col=new Float32Array(N*3);
D.forEach((d,i)=>{new THREE.Color(COL[d.tier]||'#8C86B8').toArray(col,i*3);pos.set(orb(i,7,0,0),i*3)});
const cv=document.createElement('canvas');cv.width=cv.height=64;
const g=cv.getContext('2d'),gr=g.createRadialGradient(32,32,0,32,32,32);
[[0,'#fff'],[.3,'#fff'],[.45,'#fff6'],[1,'#fff0']].forEach(s=>gr.addColorStop(...s));g.fillStyle=gr;g.fillRect(0,0,64,64);
const geo=new THREE.BufferGeometry();
geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('color',new THREE.BufferAttribute(col,3));
const sprite=new THREE.CanvasTexture(cv);
world.add(new THREE.Points(geo,new THREE.PointsMaterial({size:.17,map:sprite,vertexColors:true,transparent:true,depthWrite:false})));
const mark=new THREE.Sprite(new THREE.SpriteMaterial({map:sprite,transparent:true,depthTest:false}));
mark.scale.setScalar(.45);world.add(mark);

let view=0,target=[],tags=[],auto=true,clock=0,drag=null,ry=0,rx=.3,hot=order[0];
function show(i){hot=i;const d=D[i];tip.innerHTML=`${d.id}, ${d.ind}<b>${d.pm} profit</b>${d.rm} revenue, ${d.tier}`}
function go(k){view=k;clock=0;target=D.map(VIEWS[k][2]);note.textContent=VIEWS[k][1];ry=0;rx=k?0:.45;
 tags.forEach(t=>t.e.remove());
 tags=VIEWS[k][3].map(([n,x,y])=>{const e=document.createElement('div');e.className='l';e.textContent=n;el.appendChild(e);return {e,x,y}});
 [...nav.children].forEach((b,j)=>b.setAttribute('aria-pressed',j===k))}
VIEWS.forEach((v,k)=>{const b=document.createElement('button');b.textContent=v[0];b.onclick=()=>{auto=false;go(k)};nav.appendChild(b)});

const ray=new THREE.Raycaster();ray.params.Points.threshold=.13;
el.onpointerdown=e=>{if(e.target.tagName!=='BUTTON'){drag=[e.clientX,e.clientY];auto=false}};
addEventListener('pointerup',()=>drag=null);
el.onpointermove=e=>{if(drag){ry+=(e.clientX-drag[0])*.006;rx=Math.max(-1,Math.min(1.2,rx+(e.clientY-drag[1])*.004));drag=[e.clientX,e.clientY];return}
 const q=el.getBoundingClientRect();
 ray.setFromCamera({x:(e.clientX-q.left)/q.width*2-1,y:1-(e.clientY-q.top)/q.height*2},cam);
 geo.boundingSphere=null;const h=ray.intersectObject(world.children[0])[0];if(h)show(h.index)};

function size(){const w=el.clientWidth;R.setSize(w,720);cam.aspect=w/720;
 cam.position.set(0,0,Math.max(12,6/(Math.tan(Math.PI/9)*cam.aspect)));cam.updateProjectionMatrix()}
addEventListener('resize',size);size();go(0);show(hot);

const still=matchMedia('(prefers-reduced-motion: reduce)').matches,v=new THREE.Vector3();
let prev=0,spin=0;
function loop(ms){
 const dt=Math.min(.05,(ms-prev)/1000);prev=ms;clock+=dt;
 if(auto&&!still&&clock>7)go((view+1)%VIEWS.length);
 if(!still&&view===0&&!drag)spin+=dt*.12;
 world.rotation.set(rx,ry+(view===0?spin:still?0:Math.sin(ms/3000)*.12),0);
 for(let i=0;i<N;i++)for(let a=0;a<3;a++)pos[i*3+a]+=(target[i][a]-pos[i*3+a])*(still?1:.045);
 geo.attributes.position.needsUpdate=true;
 mark.position.fromArray(pos,hot*3);
 world.updateMatrixWorld();
 tags.forEach(t=>{v.set(t.x,t.y,0).applyMatrix4(world.matrixWorld).project(cam);
  t.e.style.left=(v.x+1)/2*el.clientWidth+'px';t.e.style.top=(1-v.y)*360+'px'});
 R.render(scene,cam);requestAnimationFrame(loop)}
requestAnimationFrame(loop);
</script>
"""
