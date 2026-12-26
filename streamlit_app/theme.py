"""Night Owl design system: theme tokens, CSS and reusable HTML components."""
import re
from html import escape
from urllib.parse import quote

import streamlit as st

THEMES = {
    "dark": dict(bg="#070b11", panel="rgba(16,24,34,.84)", solid="#0f1721", ink="#eef2f7", mute="#9aa8bd",
                 line="rgba(160,180,210,.16)", good="#52c97e", bad="#ff7f6e", warn="#f2b85b", alt="#7fa8e8"),
    "light": dict(bg="#f5f0e6", panel="rgba(255,252,245,.86)", solid="#fffbf2", ink="#22252a", mute="#5d625f",
                  line="rgba(40,50,40,.14)", good="#2b7a48", bad="#b8402f", warn="#8a5a0a", alt="#35608f"),
}
ICONS = {
    "orders": "M6 8h12l-1 12H7L6 8Zm3 0V6a3 3 0 0 1 6 0v2",
    "moon": "M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z",
    "money": "M7 5h10M7 9h10M15 5c0 7-8 7-8 7l7 7",
    "sun": "M12 8a4 4 0 1 0 .1 0M12 2v3M12 19v3M2 12h3M19 12h3",
    "people": "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7ZM3 20c0-7 12-7 12 0M16 5a3 3 0 0 1 0 6M18 14c3 1 3 4 3 6",
    "return": "M9 7 4 12l5 5M4 12h10a6 6 0 0 1 6 6",
    "rider": "M6 19a3 3 0 1 0 .1 0M18 19a3 3 0 1 0 .1 0M6 16l4-6h5l3 6M13 6h3l2 10",
    "store": "M4 10v10h16V10M3 10l2-6h14l2 6ZM10 20v-6h4v6",
}
OWL = ('<svg viewBox="0 0 48 48" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.4">'
       '<path d="M8 8l9 6h14l9-6v20c0 9-7 14-16 14S8 37 8 28Z"/><circle cx="17" cy="23" r="5"/>'
       '<circle cx="31" cy="23" r="5"/><path d="M21 31l3 4 3-4"/></svg>')

CSS = """
.stApp{background:var(--bg);color:var(--ink);transition:background .35s,color .35s}
header[data-testid=stHeader]{background:transparent}
.block-container{padding-top:2.2rem;max-width:1280px}
.stApp p,.stApp li,.stApp label,.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp summary,.katex{color:var(--ink)!important}
.stApp h1,.stApp h2,.stApp h3,.num,.brand b{font-family:Georgia,'Iowan Old Style',serif;letter-spacing:-.01em}
section[data-testid=stSidebar]{background:var(--solid);border-right:1px solid var(--line)}
section[data-testid=stSidebar] [role=radiogroup]{gap:2px}
section[data-testid=stSidebar] [role=radiogroup] label{width:100%;padding:9px 12px;border-left:3px solid transparent;transition:.2s}
section[data-testid=stSidebar] [role=radiogroup] label>div>div:not([data-testid=stMarkdownContainer]){display:none}
section[data-testid=stSidebar] [role=radiogroup] label:hover{background:var(--line);transform:translateX(3px)}
section[data-testid=stSidebar] [role=radiogroup] label:has(input:checked){border-color:var(--good);background:var(--line);font-weight:700}
.brand{display:flex;gap:10px;align-items:center;color:var(--good)}.brand b{font-size:1.45rem;color:var(--ink);display:block}
.brand small,.eyebrow{font-size:.68rem;letter-spacing:.16em;text-transform:uppercase;color:var(--mute)}
[data-baseweb=select]>div,[data-baseweb=popover] ul,[data-testid=stExpander] details,.stDownloadButton button,[data-testid=stCode] pre
{background:var(--solid)!important;color:var(--ink)!important;border-color:var(--line)!important}
[data-baseweb=popover] li,[data-baseweb=select] *,.stDownloadButton button *,[data-testid=stCode] code,[data-testid=stCode] span{color:var(--ink)!important;background:transparent}
[data-baseweb=popover] li:hover{background:var(--line)!important}
[data-testid=stSelectbox] [role=group]{background:var(--solid)!important;border-color:var(--line)!important}
[data-testid=stSelectbox] input,[data-testid=stSelectbox] button{color:var(--ink)!important;-webkit-text-fill-color:var(--ink);background:transparent!important}
div:has(>[role=listbox]),[role=listbox]{background:var(--solid)!important}[role=option]{color:var(--ink)!important}[role=option][data-focused]{background:var(--line)!important}
[data-testid=stRadio],[data-testid=stRadio] [role=radiogroup]{width:100%}
.card.full{grid-column:1/-1}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:.4rem 0 1rem}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px;backdrop-filter:blur(8px);
transition:transform .25s,box-shadow .25s;animation:rise .5s both}
.card.bad i{background:var(--bad)}.card.warn i{background:var(--warn)}
.card{background-repeat:no-repeat;background-position:bottom;background-size:100% 26%;padding-bottom:40px}
.banner{position:relative;height:250px;border-radius:18px;overflow:hidden;background:#0b1220 right center/cover;margin-bottom:14px;border:1px solid var(--line)}
.banner .logo{position:absolute;left:30px;top:52px;color:#52c97e}.banner .logo b{display:block;font:800 clamp(26px,3.4vw,46px) sans-serif;color:#f4f6f8}
.banner .logo b em{font-style:normal;color:#52c97e}.banner .logo small{color:#dfe6ee;font-size:clamp(12px,1.2vw,16px)}
.banner img{position:absolute;left:31%;top:14px;width:42%;animation:glide 6s ease-in-out infinite;filter:drop-shadow(0 12px 18px #000a)}
@keyframes glide{50%{transform:translateY(10px) scale(1.02)}}
@media(max-width:700px){.banner{height:220px;background-position:78% center}.banner img{left:30%;top:118px;width:66%}.banner .logo{left:16px;top:14px}}
.side{font-style:italic;color:var(--mute);margin-top:18px}
[data-testid=stMain] [data-testid=stRadio] [role=radiogroup]{justify-content:flex-end;gap:4px}
[data-testid=stMain] [data-testid=stRadio] label{margin:0;padding:6px 16px;border:1px solid var(--line);border-radius:30px;background:var(--solid)}
[data-testid=stMain] [data-testid=stRadio] label>div>div:not([data-testid=stMarkdownContainer]){display:none}
[data-testid=stMain] [data-testid=stRadio] label:has(input:checked){border-color:var(--good);background:var(--line);font-weight:700}
.card:hover{transform:translateY(-4px);box-shadow:0 14px 30px rgba(0,0,0,.18)}
.card.wide{grid-column:span 2}.card i{float:right;width:30px;height:30px;background:var(--good);mask:var(--i) center/contain no-repeat;-webkit-mask:var(--i) center/contain no-repeat}
.card .num{font-size:2.1rem;line-height:1.15;margin:8px 0 2px;font-variant-numeric:tabular-nums}.card.wide .num{font-size:3rem}
.card small{color:var(--mute);display:block}.unit{font-size:.8rem;color:var(--mute);margin-left:6px;font-family:sans-serif}
.good .num{color:var(--good)}.bad .num{color:var(--bad)}.warn .num{color:var(--warn)}.bad{border-top:3px solid var(--bad)}
.hero{position:relative;overflow:hidden;border:1px solid var(--line);border-left:5px solid var(--warn);background:var(--panel);padding:26px 30px 62px;margin-bottom:14px}
.hero h2{font-size:1.65rem;max-width:850px;padding:6px 0 0}
.city{position:absolute;left:0;right:0;bottom:0;height:44px;color:var(--mute);opacity:.35}
.city rect.w{fill:var(--warn);animation:lamp 6s ease-in-out infinite}
.sect{display:flex;align-items:center;gap:12px;margin:22px 0 8px}.sect:after{content:'';flex:1;border-top:1px dashed var(--line)}
.sect span{font:700 1.15rem Georgia,serif}
.scroll{overflow-x:auto;border:1px solid var(--line);background:var(--panel);margin-bottom:8px}
.scroll table{width:100%;border-collapse:collapse;font-size:.84rem}.scroll th{cursor:pointer;text-align:left;color:var(--mute);font-size:.68rem;text-transform:uppercase;letter-spacing:.08em}
.scroll th,.scroll td{padding:9px 12px;border:0;border-bottom:1px solid var(--line);color:var(--ink)}.scroll tr:hover td{background:var(--line)}
.note{border-left:3px solid var(--good);background:var(--panel);padding:12px 16px;margin:8px 0}.note.warn{border-color:var(--warn)}
.paper{background:var(--solid);border:1px solid var(--line);border-top:8px solid var(--good);max-width:840px;margin:auto;padding:38px 46px;box-shadow:0 20px 50px rgba(0,0,0,.14)}
.paper h4{text-transform:uppercase;font-size:.75rem;letter-spacing:.14em;border-bottom:1px solid var(--line);padding:18px 0 4px}
[data-testid=stPlotlyChart]{background:var(--panel);border:1px solid var(--line);animation:rise .6s both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}@keyframes lamp{50%{opacity:.25}}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.paper{padding:22px 18px}}
@media(max-width:520px){.grid{grid-template-columns:1fr}.card.wide,.card.full{grid-column:auto}.card.wide .num{font-size:2.3rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

# Counts up to the printed value, then restores the exact original text. Also click-to-sort tables.
JS = """
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-count]:not([data-done])').forEach(el=>{el.dataset.done=1;const full=el.textContent,
m=full.match(/[\\d,]+(\\.\\d+)?/);if(!m||calm)return;const end=+m[0].replace(/,/g,''),dp=m[1]?m[1].length-1:0,t0=performance.now();
const step=t=>{const k=Math.min((t-t0)/700,1);el.textContent=k<1?full.replace(m[0],(end*k*(2-k)).toLocaleString('en-US',
{minimumFractionDigits:dp,maximumFractionDigits:dp})):full;if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)});
document.querySelectorAll('.scroll th:not([data-done])').forEach(th=>{th.dataset.done=1;th.onclick=()=>{const t=th.closest('table'),
i=th.cellIndex,d=th.d=-(th.d||-1);[...t.rows].slice(1).sort((a,b)=>d*a.cells[i].textContent.replace(/,/g,'').localeCompare(b.cells[i].textContent.replace(/,/g,''),'en',{numeric:true}))
.forEach(r=>t.tBodies[0].appendChild(r))}});
"""


def script(code):
    """st.html drops a script whose text contains "<" followed by a letter or digit, so space it out."""
    return "<script>(()=>{" + re.sub(r"<(?=[\w/!])", "< ", code) + "})();</script>"


def apply(mode):
    tokens = ";".join(f"--{k}:{v}" for k, v in THEMES[mode].items())
    st.markdown(f"<style>:root{{{tokens}}}{CSS}</style>", unsafe_allow_html=True)
    return THEMES[mode]


def html(body):
    st.html(body + script(JS), unsafe_allow_javascript=True)


def spark(series, colour):
    """A card background drawn from a real weekly series."""
    lo, hi = min(series), max(series)
    pts = " ".join(f"{i * 100 / max(len(series) - 1, 1):.1f},{36 - 28 * (v - lo) / ((hi - lo) or 1):.1f}" for i, v in enumerate(series))
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 40' preserveAspectRatio='none'><polygon points='0,40 {pts} 100,40' "
           f"fill='{colour}' opacity='.14'/><polyline points='{pts}' fill='none' stroke='{colour}' stroke-width='.7'/></svg>")
    return f"url(&quot;data:image/svg+xml,{quote(svg)}&quot;)"


def card(label, value, unit, context, icon, tone="", wide=False, trend=""):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
           f"stroke-width='1.6'><path d='{ICONS[icon]}'/></svg>")
    return (f'<div class="card {tone} {"wide" if wide else ""}" style="background-image:{trend}"><i style="--i:url(&quot;data:image/svg+xml,{quote(svg)}&quot;)"></i>'
            f'<div class="eyebrow">{escape(label)}</div>'
            f'<div class="num"><span data-count>{escape(value)}</span><span class="unit">{escape(unit)}</span></div>'
            f'<small>{escape(context)}</small></div>')


def cards(*items):
    html(f'<div class="grid">{"".join(items)}</div>')


def section(title):
    st.markdown(f'<div class="sect"><span>{escape(title)}</span></div>', unsafe_allow_html=True)


def note(text, tone=""):
    st.markdown(f'<div class="note {tone}">{escape(text)}</div>', unsafe_allow_html=True)


def skyline():
    blocks = "".join(f'<rect x="{i * 40}" y="{44 - h}" width="34" height="{h}" fill="currentColor"/>'
                     f'<rect class="w" style="animation-delay:{i % 7}s" x="{i * 40 + 9}" y="{50 - h}" width="4" height="5"/>'
                     for i, h in enumerate([18, 32, 24, 40, 16, 28, 36, 22] * 4))
    return f'<svg class="city" viewBox="0 0 1280 44" preserveAspectRatio="none">{blocks}</svg>'
