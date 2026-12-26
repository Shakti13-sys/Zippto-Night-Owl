"""Opening sequence and environment backdrop. Real media in assets/ replaces the drawn fallbacks."""
import base64
import json
from pathlib import Path
from urllib.parse import quote

import streamlit as st
from theme import script

ASSETS = Path(__file__).parent / "assets"
MIME = {".mp4": "video/mp4", ".webm": "video/webm", ".png": "image/png", ".jpg": "image/jpeg"}


def asset(*names):
    for name in names:
        path = ASSETS / name
        if path.exists():
            return f"data:{MIME[path.suffix]};base64,{base64.b64encode(path.read_bytes()).decode()}"
    return None


def skyline(colour, opacity, seed):
    blocks = "".join(f"<rect x='{i * 60}' y='{200 - (h := 50 + (i * seed) % 120)}' width='52' height='{h}'/>"
                     + "".join(f"<rect x='{i * 60 + 9 + (k % 3) * 14}' y='{212 - h + k * 11}' width='5' height='5' fill='%23f2b85b'/>"
                               for k in range(h // 14) if (i + k * seed) % 4 == 0) for i in range(24))
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='1440' height='200' fill='{colour}' opacity='{opacity}'>{blocks}</svg>"
    return 'url("data:image/svg+xml,' + quote(svg, safe="=':/ %") + '")'


def backdrop(dark):
    photo = asset("city-dark.jpg" if dark else "city-light.jpg")
    if photo:
        base = "#070b11" if dark else "#f7f1e6"
        layers = (f"linear-gradient(180deg,{'rgba(7,11,17,.45)' if dark else 'rgba(247,241,230,.6)'},{base} 430px,transparent 430px),"
                  f"url({photo}) top center/max(100%,1300px) auto no-repeat,{base}")
    else:
        glow = ("radial-gradient(circle at 86% 9%,rgba(226,232,255,.55) 0 26px,rgba(160,180,255,.10) 60px,transparent 190px)" if dark
                else "radial-gradient(circle at 82% 96%,rgba(255,176,92,.55),rgba(255,214,150,.25) 25%,transparent 55%)")
        near = skyline("%23050a14" if dark else "%236b5a48", .75 if dark else .16, 37)
        far = skyline("%231c2c4a" if dark else "%23a58f74", .45 if dark else .14, 53)
        sky = "linear-gradient(#070c18,#0e1a30)" if dark else "linear-gradient(#f7f2e8,#f6e7d2)"
        layers = f"{glow},{near} left bottom repeat-x fixed,{far} 30px bottom repeat-x fixed,{sky} fixed"
    st.markdown(f"<style>.stApp{{background:{layers}!important}}</style>", unsafe_allow_html=True)


JS = r"""
(()=>{const M=__MEDIA__;
if(window.__owl||sessionStorage.getItem('owlIntro')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
window.__owl=1;sessionStorage.setItem('owlIntro','1');
const el=(t,css,p)=>{const e=document.createElement(t);e.style.cssText=css;p&&p.appendChild(e);return e};
const box=el('div','position:fixed;inset:0;z-index:1000000;background:#04070f;overflow:hidden;transition:opacity .6s',document.body);box.id='owl-intro';
const cv=el('canvas','width:100%;height:100%;display:block',box),x=cv.getContext('2d');
let media=null;
if(M.video){media=el('video','position:absolute;inset:0;width:100%;height:100%;object-fit:cover;mix-blend-mode:screen',box);
Object.assign(media,{src:M.video,muted:true,playsInline:true,autoplay:true});media.play().catch(()=>{})}
const img=M.image&&!M.video?Object.assign(new Image(),{src:M.image}):null;
const title=el('div','position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0;text-align:center;padding:20px',box);
title.innerHTML='\x3cdiv style="font:800 clamp(40px,9vw,96px) sans-serif;letter-spacing:.02em;color:#f4f6f8">NIGHT \x3cspan style="color:#52c97e">OWL\x3c/span>\x3c/div>\x3cdiv style="font:400 clamp(14px,2.2vw,22px) sans-serif;color:#dfe6ee;margin-top:8px">Intelligence Beyond Business Hours\x3c/div>\x3cdiv style="margin-top:28px;padding:10px 22px;border:1px solid #ffffff33;border-radius:30px;background:#ffffff10;color:#fff;font:14px sans-serif">Entering dashboard…\x3c/div>';
const skip=el('button','position:absolute;top:18px;right:18px;padding:9px 18px;border:1px solid #ffffff55;border-radius:30px;background:#0008;color:#fff;cursor:pointer;font:14px sans-serif',box);
skip.textContent='Skip intro';
let done=false;const end=()=>{if(done)return;done=true;box.style.opacity=0;box.style.pointerEvents='none';setTimeout(()=>box.remove(),650)};
skip.onclick=end;addEventListener('keydown',e=>e.key==='Escape'&&end(),{once:true});setTimeout(end,4700);
const rnd=i=>Math.abs(Math.sin(i*91.7)*43758)%1;
function wing(s,f){for(const d of[-1,1]){x.save();x.scale(d,1);x.rotate(-f*.55);
const g=x.createLinearGradient(0,0,s*2,0);g.addColorStop(0,'#141a26');g.addColorStop(1,'#05070c');x.fillStyle=g;
x.beginPath();x.moveTo(s*.2,-s*.25);x.quadraticCurveTo(s,-s*(.85+f*.3),s*2.2,-s*.35-f*s*.4);
for(let k=0;k<8;k++){const px=s*(2.15-k*.25);x.quadraticCurveTo(px,s*(.12+k*.03),px-s*.2,s*(.02+k*.05))}
x.lineTo(s*.2,s*.45);x.fill();x.strokeStyle='#8fa3c655';x.lineWidth=1.2;x.stroke();x.restore()}}
function owl(cx,cy,s,t){const f=Math.sin(t*9);x.save();x.translate(cx,cy-f*s*.08);wing(s,f);
x.fillStyle='#090c13';x.beginPath();x.ellipse(0,s*.2,s*.38,s*.62,0,0,7);x.fill();
x.fillStyle='#0d111a';x.beginPath();x.arc(0,-s*.28,s*.38,0,7);x.fill();
for(const d of[-1,1]){x.fillStyle='#1b212d';x.beginPath();x.arc(d*s*.15,-s*.28,s*.11,0,7);x.fill();
x.shadowColor='#ffb52e';x.shadowBlur=s*.2;x.fillStyle='#ffb52e';x.beginPath();x.arc(d*s*.15,-s*.28,s*.045,0,7);x.fill();x.shadowBlur=0;
x.fillStyle='#000';x.beginPath();x.arc(d*s*.15,-s*.28,s*.02,0,7);x.fill()}
x.fillStyle='#3b3325';x.beginPath();x.moveTo(-s*.05,-s*.2);x.lineTo(s*.05,-s*.2);x.lineTo(0,-s*.07);x.fill();x.restore()}
function scene(W,H,t){const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#03060e');g.addColorStop(1,'#16253f');x.fillStyle=g;x.fillRect(0,0,W,H);
x.fillStyle='#e8edff';x.shadowColor='#aebfff';x.shadowBlur=60;x.beginPath();x.arc(W*.76,H*.2,Math.min(W,H)*.07,0,7);x.fill();x.shadowBlur=0;
for(let i=0;i<9;i++){const cx=((rnd(i)*W+t*14*(1+rnd(i+5)))%(W*1.4))-W*.2,cy=H*(.1+rnd(i+9)*.25);
const c=x.createRadialGradient(cx,cy,0,cx,cy,W*.13);c.addColorStop(0,'#8795b51c');c.addColorStop(1,'#0000');x.fillStyle=c;x.fillRect(0,0,W,H)}
for(let l=0;l<2;l++)for(let i=0;i<26;i++){const bw=W/22,bx=i*bw-l*bw/2,bh=H*(.1+rnd(i+l*40)*(.3-l*.08));
x.fillStyle=l?'#070b14':'#111b30';x.fillRect(bx,H*.9-bh,bw*.86,bh);
for(let r=0;r<bh/16;r++)for(let c=0;c<3;c++)if(rnd(i*31+r*7+c+l)>.78){x.fillStyle='#ffcf7a99';x.fillRect(bx+5+c*bw*.25,H*.9-bh+8+r*16,3,5)}}
x.fillStyle='#05080f';x.fillRect(0,H*.9,W,H*.1);
const sx=W*.08,sw=Math.max(W*.16,120);x.fillStyle='#ffc56b';x.shadowColor='#ffb04a';x.shadowBlur=35;x.fillRect(sx,H*.9-52,sw,52);x.shadowBlur=0;
x.fillStyle='#14100a';for(let i=1;i<5;i++)x.fillRect(sx+sw*i/5,H*.9-40,2,40);x.fillRect(sx,H*.9-66,sw,16);
x.fillStyle='#ffd58f';x.font='bold 11px sans-serif';x.fillText('ZIPPTO · 24×7',sx+8,H*.9-54);
const rx=W*.3+(t*W*.09),ry=H*.93;x.fillStyle='#000';x.strokeStyle='#9fb0cc';x.lineWidth=2;
for(const d of[0,34]){x.beginPath();x.arc(rx+d,ry,8,0,7);x.fill();x.stroke()}
x.beginPath();x.moveTo(rx,ry-6);x.lineTo(rx+22,ry-8);x.lineTo(rx+34,ry);x.moveTo(rx+14,ry-10);x.lineTo(rx+22,ry-30);x.lineTo(rx+33,ry-20);x.stroke();
x.beginPath();x.arc(rx+24,ry-37,5,0,7);x.stroke();x.fillStyle='#2f9c74';x.fillRect(rx-4,ry-32,18,19);x.fillStyle='#fff';x.fillText('Z',rx+2,ry-19)}
const city=M.city?Object.assign(new Image(),{src:M.city}):null;
function place(W,H){const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#05080f');g.addColorStop(.6,'#101b2b');g.addColorStop(1,'#03050a');x.fillStyle=g;x.fillRect(0,0,W,H);
if(!city.width)return;const w=Math.max(W,H*2.4)*1.04,h=w*city.height/city.width,px=W-w,py=H-h*1.25;x.drawImage(city,px,py,w,h);
for(const[a,b]of[[py,py+h*.3],[py+h,py+h*.7]]){const f=x.createLinearGradient(0,a,0,b);f.addColorStop(0,a<b?'#0b1220':'#060a12');f.addColorStop(1,'#0000');x.fillStyle=f;x.fillRect(0,Math.min(a,b),W,Math.abs(b-a))}}
function flier(cx,cy,w,t){const k=w/img.width,f=Math.sin(t*10);x.save();x.translate(cx,cy-f*w*.012);x.scale(k,k);x.translate(-362,-105);
for(const[sx,sw,px,d]of[[0,305,300,1],[420,280,425,-1]]){x.save();x.translate(px,100);x.rotate(d*f*.2);x.scale(1,1-.16*Math.max(-f,0));x.translate(-px,-100);x.drawImage(img,sx,0,sw,img.height,sx,0,sw,img.height);x.restore()}
x.drawImage(img,285,0,155,img.height,285,0,155,img.height);x.restore()}
const t0=performance.now();
(function frame(now){if(done&&!box.isConnected)return;const t=((now||t0)-t0)/1000,W=cv.width=innerWidth,H=cv.height=innerHeight;city?place(W,H):scene(W,H,t);
const k=Math.min(Math.max((t-.35)/2.75,0),1),z=k*k*k;
if(!media&&k<1){const s=6+z*Math.max(W,H)*.75,cx=W*(.62-.12*k),cy=H*(.34+.14*k);
if(img&&img.width)flier(cx,cy,40+z*W*1.7,t);else if(!img)owl(cx,cy,s,t)}
const v=Math.min(Math.max((t-2.75)/.5,0),1);if(v){x.fillStyle=`rgba(3,6,13,${v*.96})`;x.fillRect(0,0,W,H);if(media)media.style.opacity=1-v}
title.style.opacity=Math.min(Math.max((t-3.1)/.6,0),1);requestAnimationFrame(frame)})();
})();
"""


def intro():
    """At most once per session: guarded in Python (reruns) and in sessionStorage (page refresh)."""
    if st.session_state.get("intro_shown"):
        return
    st.session_state["intro_shown"] = True
    media = {"video": asset("owl.mp4", "owl.webm"), "image": asset("owl.png"), "city": asset("city-dark.jpg")}
    st.html(script(JS.replace("__MEDIA__", json.dumps(media))), unsafe_allow_javascript=True)
