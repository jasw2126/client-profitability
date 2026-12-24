"""Emerald and gold theme. Hero: one glass sphere per client industry, in two spaced rows, with 3D banking objects."""
import json
import streamlit as st
import streamlit.components.v1 as components

BG, INK = "#0F3D33", "#FFFFFF"
# Names kept because dashboard.py imports them.
LIME, DEEP, GREY, CORAL = "#F5C451", "#3FBF93", "#A8BDB2", "#FF7A66"


def money(v):
    sign, v = "-" if v < 0 else "", abs(v)
    if v >= 1e6:
        return f"{sign}${v/1e6:,.2f}M"
    return f"{sign}${v/1e3:,.1f}K" if v >= 1e3 else f"{sign}${v:,.0f}"


def apply():
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&display=swap');
.stApp {{background:linear-gradient(#07221C,{BG} 45%,#07221C);color:{INK}}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label {{font-family:Manrope,sans-serif}}
header[data-testid="stHeader"] {{background:transparent}}
section[data-testid="stSidebar"] {{background:#07221C}}
.kpis {{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:8px 0 24px}}
.kpi {{padding:18px;border-radius:12px;background:#ffffff12;border:1px solid #F5C45133}}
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
    components.html(HERO.replace("__DATA__", json.dumps(data)), height=760)


HERO = """
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&family=Unbounded:wght@800&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Manrope,sans-serif;color:#fff;overflow:hidden}
#w{border-radius:18px;overflow:hidden;background:linear-gradient(#051A15,#14584A 70%,#051A15)}
#head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:24px;padding:28px 32px 8px}
#s{position:relative;height:560px;cursor:grab}
canvas{display:block}
h1{font:800 46px/1.15 Unbounded,sans-serif;margin:0 0 18px;color:#fff;
 text-shadow:1px 1px 0 #FFEFC2,2px 2px 0 #8CF0C4,3px 3px 0 #E3AE3A,4px 4px 0 #C9952B,
 5px 5px 0 #A87A1F,6px 6px 0 #855F17,7px 7px 0 #0E4A3B,8px 8px 0 #0F3D33,12px 14px 18px #000a}
#head p{margin:0;font-size:13px;line-height:1.6;opacity:.85;max-width:420px}
#info{padding:14px 18px;border-radius:14px;background:#051A15cc;font-size:13px;min-width:240px}
#info b{display:block;font-size:24px}
.l{position:absolute;transform:translate(-50%,-100%);font-size:12px;text-align:center;line-height:1.3;
 pointer-events:none;text-shadow:0 1px 6px #051A15;white-space:nowrap}
@media(max-width:700px){.l,#head p{display:none}h1{font-size:26px}}
</style>
<div id="w"><div id="head"><div><h1>Client<br>profitability</h1>
<p>Each sphere is an industry. Size is revenue, the liquid is the profit margin.<br>
Synthetic data, twelve months to 30 November 2026, USD. Hover for figures, drag to turn.</p></div>
<div id="info"></div></div><div id="s"></div></div>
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
[[0,'#051A15'],[.35,'#2E8B6E'],[.5,'#FFF1CF'],[.55,'#D9B25F'],[1,'#051A15']].forEach(s=>sky.addColorStop(...s));
g.fillStyle=sky;g.fillRect(0,0,512,256);g.fillStyle='#fff';
g.fillRect(70,40,60,45);g.fillRect(330,60,24,70);
const tex=new THREE.CanvasTexture(c);tex.mapping=THREE.EquirectangularReflectionMapping;
const env=new THREE.PMREMGenerator(R).fromEquirectangular(tex).texture;

const glass=new THREE.MeshPhysicalMaterial({color:0xDDF5EA,roughness:.03,metalness:.3,
 clearcoat:1,transparent:true,opacity:.28,envMap:env,envMapIntensity:2.2,depthWrite:false});
const liquid=col=>new THREE.MeshStandardMaterial({color:col,roughness:.15,metalness:.35,
 envMap:env,emissive:col,emissiveIntensity:.25,side:THREE.DoubleSide});

const set=new THREE.Group();scene.add(set);
const max=Math.max(1,...D.map(d=>d.r)), balls=[], top_n=Math.ceil(D.length/2), GAP=2.4,
      side=(top_n-1)/2*GAP+2.2;
D.forEach((d,i)=>{
 const back=i<top_n, count=back?top_n:D.length-top_n, col=back?i:i-top_n;
 const r=.4+.45*Math.sqrt(d.r/max), b=new THREE.Group();
 const loss=d.m<0, fill=Math.min(.95,Math.max(.05,Math.abs(d.m)));
 const t=Math.acos(2*fill-1), m=liquid(loss?0xff6b6e:0x1FAE7E), q=r*.93;
 b.add(new THREE.Mesh(new THREE.SphereGeometry(q,48,32,0,Math.PI*2,t,Math.PI-t),m));
 const top=new THREE.Mesh(new THREE.CircleGeometry(q*Math.sin(t),48),liquid(loss?0xffb3b5:0x8CF0C4));
 top.rotation.x=-Math.PI/2;top.position.y=q*Math.cos(t);b.add(top);
 const shell=new THREE.Mesh(new THREE.SphereGeometry(r,64,48),glass);b.add(shell);
 b.position.set((col-(count-1)/2)*GAP,back?3.9:1.3,0);set.add(b);
 const tag=document.createElement('div');tag.className='l';
 tag.innerHTML=`${d.t}<br>${Math.round(d.m*100)}% margin`;el.appendChild(tag);
 shell.userData={d,b};
 balls.push({b,shell,tag,r,y:b.position.y});
});

// Banking objects: bank building, globe, coin stacks, payment card
const metal=(col,o={})=>new THREE.MeshStandardMaterial({color:col,roughness:.25,metalness:.6,envMap:env,...o});
const white=metal(0xF4EFE2,{metalness:.2}), gold=metal(0xf5c451), blue=metal(0x1FAE7E);
function put(parent,geo,m,x=0,y=0,z=0){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);parent.add(o);return o}
const prop=(x,y)=>{const p=new THREE.Group();p.position.set(x,y,0);set.add(p);return p};

const bank=prop(-side,.3);
put(bank,new THREE.BoxGeometry(1.7,.18,.9),white);
[-.62,-.21,.21,.62].forEach(x=>put(bank,new THREE.CylinderGeometry(.1,.1,.9,24),white,x,.54,.2));
put(bank,new THREE.BoxGeometry(1.6,.18,.85),white,0,1.08);
put(bank,new THREE.CylinderGeometry(0,1.05,.55,4),blue,0,1.44).rotation.y=Math.PI/4;
bank.rotation.y=.35;

const globe=prop(-side,3.9);
put(globe,new THREE.SphereGeometry(.7,32,24),metal(0x0E4A3B));
put(globe,new THREE.SphereGeometry(.72,18,12),new THREE.MeshBasicMaterial({color:0x8CF0C4,wireframe:true}));
put(globe,new THREE.TorusGeometry(.98,.025,8,80),gold).rotation.x=1.25;

const coins=prop(side,.3);
[[-.5,4],[.05,7],[.6,10]].forEach(([x,n])=>{
 for(let k=0;k<n;k++)put(coins,new THREE.CylinderGeometry(.26,.26,.1,32),gold,x,k*.125,0)});

const card=prop(side,3.9);
put(card,new THREE.BoxGeometry(1.6,1,.07),blue);
put(card,new THREE.BoxGeometry(.28,.22,.03),gold,-.45,.08,.05);
[-.45,-.1,.25,.6].forEach(x=>put(card,new THREE.BoxGeometry(.24,.07,.02),white,x-.05,-.22,.05));
card.rotation.set(-.1,-.45,.12);

scene.add(new THREE.HemisphereLight(0xffffff,0x0F3D33,.8));
const sun=new THREE.DirectionalLight(0xffd9df,.9);sun.position.set(-4,6,5);scene.add(sun);

function size(){const w=el.clientWidth,h=el.clientHeight;R.setSize(w,h);cam.aspect=w/h;
  const half=side+1.3, tan=Math.tan(Math.PI/12);
 const dist=Math.max(half/(tan*cam.aspect),3.2/tan);
 cam.position.set(0,3.6,dist);cam.lookAt(0,2.6,0);cam.updateProjectionMatrix()}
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
 set.rotation.y=turn*.5;
 if(!still){globe.rotation.y=ms/4000;card.position.y=3.9+Math.sin(ms/1300)*.08}
 balls.forEach((o,i)=>{
  const y=o.y+(still?0:Math.sin(ms/1100+i*1.7)*.08), k=o.shell===hot?1.1:1;
  o.b.position.y=y;o.b.scale.setScalar(k);
 });
 R.render(scene,cam);
 balls.forEach(o=>{o.b.getWorldPosition(v);v.y+=o.r+.08;v.project(cam);
  o.tag.style.left=(v.x+1)/2*el.clientWidth+'px';o.tag.style.top=(1-v.y)/2*el.clientHeight+'px'});
 requestAnimationFrame(loop)}
requestAnimationFrame(loop);
</script>
"""
