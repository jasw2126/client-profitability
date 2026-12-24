"""Navy dusk theme. Hero: one glass sphere per client industry, floating on still water."""
import json
import streamlit as st
import streamlit.components.v1 as components

BG, INK = "#0A2A5E", "#FFFFFF"
# Names kept because dashboard.py imports them.
LIME, DEEP, GREY, CORAL = "#7FE0FF", "#3D8BFF", "#A9B7D6", "#FF6B6E"


def money(v):
    sign, v = "-" if v < 0 else "", abs(v)
    if v >= 1e6:
        return f"{sign}${v/1e6:,.2f}M"
    return f"{sign}${v/1e3:,.1f}K" if v >= 1e3 else f"{sign}${v:,.0f}"


def apply():
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&display=swap');
.stApp {{background:linear-gradient(#071B40,{BG} 45%,#071B40);color:{INK}}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label {{font-family:Manrope,sans-serif}}
header[data-testid="stHeader"] {{background:transparent}}
section[data-testid="stSidebar"] {{background:#071B40}}
.kpis {{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:8px 0 24px}}
.kpi {{padding:18px;border-radius:12px;background:#ffffff12;border:1px solid #7FE0FF33}}
.kpi span {{display:block;opacity:.8;font-size:14px}}
.kpi b {{font:700 30px Manrope,sans-serif}}
</style>""", unsafe_allow_html=True)


def kpis(items):
    cards = "".join(f'<div class="kpi"><span>{a}</span><b>{b}</b></div>' for a, b in items)
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)


def hero(view):
    g = view.groupby("industry")[["revenue", "cost", "profit"]].sum().sort_values("revenue", ascending=False)
    data = [{"t": str(t), "r": float(x.revenue),
             "m": float(x.profit / x.revenue) if x.revenue else 0,
             "rm": money(x.revenue), "cm": money(x.cost), "pm": money(x.profit)}
            for t, x in g.iterrows()]
    components.html(HERO.replace("__DATA__", json.dumps(data)), height=600)


HERO = """
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Manrope,sans-serif;color:#fff;overflow:hidden}
#s{position:relative;height:600px;border-radius:18px;overflow:hidden;cursor:grab;
 background:linear-gradient(#06163A 0%,#1B4F9C 38%,#8FB8F0 58%,#F2B8C6 66%,#123A78 66.5%,#06163A 100%)}
canvas{display:block}
#title{position:absolute;left:32px;bottom:24px;pointer-events:none}
h1{font-weight:300;font-size:44px;line-height:1.05;margin:0 0 8px}
#title p{margin:0;font-size:13px;line-height:1.6;opacity:.85;max-width:420px}
#info{position:absolute;right:20px;top:20px;padding:14px 18px;border-radius:14px;background:#06163Acc;font-size:13px}
#info b{display:block;font-size:24px}
.l{position:absolute;transform:translate(-50%,-100%);font-size:12px;text-align:center;line-height:1.3;
 pointer-events:none;text-shadow:0 1px 6px #06163A;white-space:nowrap}
@media(max-width:700px){.l,#title p{display:none}h1{font-size:28px}}
</style>
<div id="s"><div id="title"><h1>Client<br>profitability</h1>
<p>Each sphere is an industry. Size is revenue, the liquid is the share kept as profit.
Synthetic data, twelve months to 30 November 2026, USD. Hover for figures, drag to turn.</p></div>
<div id="info"></div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const D=__DATA__, el=document.getElementById('s'), info=document.getElementById('info');
const show=d=>info.innerHTML=`${d.t}<b>${d.pm} profit</b>Revenue ${d.rm}, cost ${d.cm}`;
show(D[0]);
const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(30,1,.1,200),
      R=new THREE.WebGLRenderer({antialias:true,alpha:true});
R.setPixelRatio(Math.min(devicePixelRatio,2)); el.prepend(R.domElement);

// Painted sky, used for the reflections on the glass
const c=document.createElement('canvas');c.width=512;c.height=256;
const g=c.getContext('2d'), sky=g.createLinearGradient(0,0,0,256);
[[0,'#06163A'],[.35,'#2D6CCB'],[.5,'#FFE3E8'],[.55,'#F2A9BC'],[1,'#06163A']].forEach(s=>sky.addColorStop(...s));
g.fillStyle=sky;g.fillRect(0,0,512,256);g.fillStyle='#fff';
g.fillRect(70,40,60,45);g.fillRect(330,60,24,70);
const tex=new THREE.CanvasTexture(c);tex.mapping=THREE.EquirectangularReflectionMapping;
const env=new THREE.PMREMGenerator(R).fromEquirectangular(tex).texture;

const glass=new THREE.MeshPhysicalMaterial({color:0xcfe6ff,roughness:.03,metalness:.3,
 clearcoat:1,transparent:true,opacity:.28,envMap:env,envMapIntensity:2.2,depthWrite:false});
const liquid=col=>new THREE.MeshStandardMaterial({color:col,roughness:.15,metalness:.35,
 envMap:env,emissive:col,emissiveIntensity:.25,side:THREE.DoubleSide});

const set=new THREE.Group();scene.add(set);
const max=Math.max(1,...D.map(d=>d.r)), balls=[];
D.forEach((d,i)=>{
 // largest in the middle, the rest alternate left and right
 const slot=i?(i%2?1:-1)*Math.ceil(i/2):0;
 const r=.32+.58*Math.sqrt(d.r/max), b=new THREE.Group();
 const loss=d.m<0, fill=Math.min(.95,Math.max(.05,Math.abs(d.m)));
 const t=Math.acos(2*fill-1), m=liquid(loss?0xff6b6e:0x1f8fff), q=r*.93;
 b.add(new THREE.Mesh(new THREE.SphereGeometry(q,48,32,0,Math.PI*2,t,Math.PI-t),m));
 const top=new THREE.Mesh(new THREE.CircleGeometry(q*Math.sin(t),48),liquid(loss?0xffb3b5:0x7fe0ff));
 top.rotation.x=-Math.PI/2;top.position.y=q*Math.cos(t);b.add(top);
 const shell=new THREE.Mesh(new THREE.SphereGeometry(r,64,48),glass);b.add(shell);
 b.position.set(slot*1.45,r+.35+(i%3)*.3,i%2?-1:.4);
 const mirror=b.clone();mirror.scale.y=-1;set.add(b,mirror);
 const tag=document.createElement('div');tag.className='l';
 tag.innerHTML=`${d.t}<br>${Math.round(d.m*100)}% margin`;el.appendChild(tag);
 shell.userData={d,b};
 balls.push({b,mirror,shell,tag,r,y:b.position.y});
});

const water=new THREE.Mesh(new THREE.PlaneGeometry(80,30),
 new THREE.MeshBasicMaterial({color:0x123a78,transparent:true,opacity:.55,depthWrite:false}));
water.rotation.x=-Math.PI/2;water.renderOrder=1;scene.add(water);
balls.forEach(o=>o.b.traverse(x=>x.renderOrder=2));
scene.add(new THREE.HemisphereLight(0xffffff,0x0a2a5e,.8));
const sun=new THREE.DirectionalLight(0xffd9df,.9);sun.position.set(-4,6,5);scene.add(sun);

function size(){const w=el.clientWidth,h=el.clientHeight;R.setSize(w,h);cam.aspect=w/h;
 const half=Math.ceil((D.length-1)/2)*1.45+1.1;
 const dist=Math.max(9,half/(Math.tan(Math.PI/12)*cam.aspect));
 cam.position.set(0,dist*.2,dist);cam.lookAt(0,.45,0);cam.updateProjectionMatrix()}
addEventListener('resize',size);size();

const ray=new THREE.Raycaster(), pt=new THREE.Vector2();
let last=null, turn=0, hot=null;
el.onpointerdown=e=>last=e.clientX; onpointerup=()=>last=null;
el.onpointermove=e=>{
 if(last!==null){turn=Math.max(-.6,Math.min(.6,turn+(e.clientX-last)*.004));last=e.clientX}
 const q=el.getBoundingClientRect();
 pt.set((e.clientX-q.left)/q.width*2-1,1-(e.clientY-q.top)/q.height*2);
 ray.setFromCamera(pt,cam);const hit=ray.intersectObjects(balls.map(o=>o.shell))[0];
 hot=hit?hit.object:null;if(hot)show(hot.userData.d)};

const still=matchMedia('(prefers-reduced-motion: reduce)').matches, v=new THREE.Vector3();
function loop(ms){
 set.rotation.y=turn;
 balls.forEach((o,i)=>{
  const y=o.y+(still?0:Math.sin(ms/1100+i*1.7)*.08), k=o.shell===hot?1.1:1;
  o.b.position.y=y;o.mirror.position.y=-y;o.b.scale.setScalar(k);o.mirror.scale.set(k,-k,k);
 });
 R.render(scene,cam);
 balls.forEach(o=>{o.b.getWorldPosition(v);v.y+=o.r+.08;v.project(cam);
  o.tag.style.left=(v.x+1)/2*el.clientWidth+'px';o.tag.style.top=(1-v.y)/2*el.clientHeight+'px'});
 requestAnimationFrame(loop)}
requestAnimationFrame(loop);
</script>
"""
