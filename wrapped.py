"""WHOOP Wrapped kit: turns one data.json into a single self-contained HTML story.

    python3 wrapped.py data.json > wrapped.html

Standard library only, so it runs in Claude's code sandbox. The logo and band images are
inlined as data URIs because claude.ai artifacts block remote images. A slide whose data is
missing (null) is skipped. See data.example.json for the fields.
"""
import base64
import datetime as dt
import html
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
GREEN, YELLOW, RED, BLUE, PURPLE = "#16EC06", "#FFDE00", "#FF2D55", "#00A3FF", "#8B7CFF"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def asset(name):
    return "data:image/png;base64," + base64.b64encode((HERE / "assets" / name).read_bytes()).decode()


# Each image is embedded once, in a script, and img tags point at it by name to keep the file small.
LOGO, BAND = "logo", "band"
esc = lambda s: html.escape(str(s))


def day_label(iso):
    d = dt.date.fromisoformat(iso)
    return f"{MONTHS[d.month - 1][:3]} {d.day}"


def hrs(h):
    return f"{h:.1f}" if h < 100 else f"{h:.0f}"


def count(v, dec=0, comma=False, suf="", at=0.4):
    attrs = f'data-count="{v}" data-at="{at}" data-dec="{dec}"' + (' data-comma="1"' if comma else "") + (
        f' data-suf="{suf}"' if suf else "")
    shown = f"{v:,.{dec}f}" if comma else f"{v:.{dec}f}"
    return f'<span {attrs}>{shown}{suf}</span>'


def nice(v, at=0.4):
    """Hours and similar: one decimal under 100, whole numbers above."""
    return count(v, dec=1 if v < 100 else 0, comma=v >= 1000, at=at)


def ring(pct, color, size=420, stroke=34, inner="", at=0.5):
    r = (size - stroke) / 2
    c = 2 * 3.14159265 * r
    pct = max(0.0, min(1.0, pct))
    return f"""<div style="position:relative;width:{size}px;height:{size}px">
<svg width="{size}" height="{size}" style="transform:rotate(-90deg)">
<circle cx="{size/2}" cy="{size/2}" r="{r}" stroke="rgba(255,255,255,.1)" stroke-width="{stroke}" fill="none"/>
<circle data-arc="{pct}" data-len="{c:.1f}" data-at="{at}" cx="{size/2}" cy="{size/2}" r="{r}" stroke="{color}" stroke-width="{stroke}" fill="none" stroke-linecap="round"
stroke-dasharray="0 {c:.1f}" style="filter:drop-shadow(0 0 18px {color})"/></svg>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">{inner}</div></div>"""


def band_img(w):
    return (f'<img data-float data-img="{BAND}" style="width:{w}px;filter:drop-shadow(0 30px 50px rgba(0,0,0,.7)) '
            f'drop-shadow(0 0 60px rgba(22,236,6,.35))">')


def days_phrase(hours, what):
    if hours >= 48:
        return f"That's {hours / 24:.1f} full days {what}."
    return f"That's {hours * 60:,.0f} minutes {what}."


def slides(d):
    out = []
    name = esc(d.get("name") or "My")
    year = int(d.get("year") or 2026)
    yy = str(year)[2:]
    rng = d.get("range") or {}
    span = f"{day_label(rng['start'])} to {day_label(rng['end'])}" if rng.get("start") and rng.get("end") else str(year)

    # 1 cover
    out.append(((GREEN, BLUE), f"""
<div class="eyebrow" data-in=".1" style="margin-top:96px">{name}'s year on the band</div>
<img data-in=".2" data-img="{LOGO}" style="display:block;width:430px;margin-top:40px">
<h1 data-in=".35" style="font-size:128px;margin-top:26px;color:{GREEN};text-shadow:0 0 40px {GREEN}88">WRAPPED '{yy}</h1>
<div data-pop=".6" style="position:absolute;right:-20px;top:660px">{band_img(470)}</div>
<div style="height:330px"></div>
<div data-in=".9" style="display:flex;align-items:flex-end;gap:22px;margin-top:40px">
<div class="huge" style="font-size:210px">{nice(d["total_hours"], at=.9)}</div><div class="unit" style="font-size:52px;padding-bottom:18px;line-height:1">Hours of<br>training</div></div>
<div class="sub" data-in="1.2" style="margin-top:18px">{d.get("workouts", 0):,} workouts. Swipe through my year &rarr;</div>"""))

    # 2 top sports
    sports = (d.get("sports") or [])[:3]
    if sports:
        top = max(s["hours"] for s in sports) or 1
        cols = [GREEN, YELLOW, BLUE]
        rows = "".join(f"""<div data-in="{.4+i*.18}" style="margin-top:44px"><div style="display:flex;justify-content:space-between;align-items:baseline;gap:20px">
<span class="unit" style="font-size:54px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{i+1}. {esc(s["name"])}</span><span class="unit" style="font-size:40px;color:rgba(255,255,255,.7);white-space:nowrap">{nice(s["hours"], at=.5+i*.18)} h &middot; {s["count"]}x</span></div>
<div style="height:30px;border-radius:15px;background:rgba(255,255,255,.08);margin-top:14px">
<div data-grow="{s["hours"]/top*100:.1f}" data-at="{.5+i*.18}" style="height:30px;border-radius:15px;width:0;background:{cols[i]};box-shadow:0 0 30px {cols[i]}88"></div></div></div>"""
                       for i, s in enumerate(sports))
        share = d.get("top_sport", {}).get("share_pct")
        sub = f"{esc(sports[0]['name'])} was {share:.0f}% of everything I did." if share else ""
        out.append(((YELLOW, GREEN), f"""
<div class="eyebrow" data-in=".1">Top sports</div><h1 data-in=".2">Where my<br>hours went</h1>{rows}
<div class="sub" data-in="1.2" style="margin-top:64px">{sub}</div>"""))

    # 3 top sport
    t = d.get("top_sport")
    if t:
        out.append(((GREEN, YELLOW), f"""
<div class="eyebrow" data-in=".1">{esc(t["name"])} &middot; {span}</div><h1 data-in=".2">My top sport</h1>
<div class="huge" data-in=".35" style="font-size:400px;color:{GREEN};text-shadow:0 0 60px {GREEN}66;margin-top:10px">{nice(t["hours"], at=.35)}</div>
<div class="unit" data-in=".5" style="font-size:80px;margin-top:-6px">Hours</div>
<div class="sub" data-in="1.1" style="margin-top:30px">{days_phrase(t["hours"], "of " + esc(t["name"]).lower())}</div>
<div class="stats" data-in="1.3"><div class="stat"><b>{t["count"]}</b><span>sessions</span></div><div class="stat"><b>{t["avg_min"]:.0f} min</b><span>average session</span></div>
<div class="stat"><b>{t["share_pct"]:.0f}%</b><span>of my training</span></div></div>"""))

    # 4 biggest workout
    b = d.get("big_workout")
    if b:
        m = round(b["duration_min"])
        out.append(((YELLOW, RED), f"""
<div class="eyebrow" data-in=".1">Biggest workout &middot; {day_label(b["date"])}</div><h1 data-in=".2">{esc(b["sport"])}</h1>
<div class="huge" data-in=".35" style="font-size:330px;color:{YELLOW};text-shadow:0 0 60px {YELLOW}66;margin-top:24px">{m // 60}:{m % 60:02d}</div>
<div class="unit" data-in=".5" style="font-size:60px;margin-top:4px">Hours on the clock</div>
<div class="stats" data-in="1.0" style="margin-top:70px"><div class="stat"><b>{count(b["strain"], dec=1, at=1.0)}</b><span>strain</span></div>
<div class="stat"><b>{count(b["max_hr"], at=1.0)}</b><span>max heart rate</span></div><div class="stat"><b>{count(b["kcal"], comma=True, at=1.0)}</b><span>calories</span></div></div>"""))

    # 5 peak strain
    p = d.get("peak_strain")
    if p:
        out.append(((BLUE, PURPLE), f"""
<div class="eyebrow" data-in=".1">Peak strain</div><h1 data-in=".2">Maxed<br>out</h1>
<div data-pop=".35" style="display:flex;justify-content:center;margin-top:40px">{ring(p["value"]/21, BLUE, 560, 42,
f'<div class="huge" style="font-size:230px">{count(p["value"], dec=1, at=.5)}</div><div class="unit" style="font-size:40px;color:rgba(255,255,255,.65)">of 21 strain</div>')}</div>
<div class="sub" data-in="1.3" style="margin-top:46px;text-align:center">{day_label(p["date"])}. My hardest day.<br>WHOOP's scale stops at 21.</div>"""))

    # 6 recovery
    r = d.get("recovery")
    if r:
        segs = [(r["green"], GREEN, "Green"), (r["yellow"], YELLOW, "Yellow"), (r["red"], RED, "Red")]
        seg_html = "".join(f'<div style="flex:{n};height:36px;background:{c};box-shadow:0 0 24px {c}77"></div>' for n, c, _ in segs if n)
        legend = "".join(f'<div class="stat"><b style="color:{c}">{n}</b><span>{label} days</span></div>' for n, c, label in segs)
        out.append(((GREEN, BLUE), f"""
<div class="eyebrow" data-in=".1">Recovery</div><h1 data-in=".2">Bounced<br>back</h1>
<div style="display:flex;align-items:center;gap:56px;margin-top:40px"><div data-pop=".35">{ring(r["best"]/100, GREEN, 380, 34,
f'<div class="huge" style="font-size:150px">{count(r["best"], suf="%", at=.5)}</div><div class="unit" style="font-size:30px;color:rgba(255,255,255,.65)">peak recovery</div>')}</div>
<div class="sub" data-in=".8" style="font-size:33px">My best day<br>was {day_label(r["best_date"])}.<br>Average:<br><b style="color:#fff">{r["avg"]:.0f}%</b>.</div></div>
<div style="margin-top:60px;height:36px;border-radius:18px;overflow:hidden"><div data-grow="100" data-at="1.0" style="display:flex;gap:6px;width:0;height:36px">{seg_html}</div></div>
<div class="stats" data-in="1.4" style="margin-top:34px">{legend}</div>"""))

    # 7 HRV
    h = d.get("hrv")
    if h:
        stats = f'<div class="stat"><b>{h["lowest_rhr"]:.0f}</b><span>lowest resting HR (bpm)</span></div>' if h.get("lowest_rhr") else ""
        if r:
            stats += f'<div class="stat"><b>{r["avg"]:.0f}%</b><span>average recovery</span></div>'
        out.append(((GREEN, PURPLE), f"""
<div class="eyebrow" data-in=".1">Heart rate variability</div><h1 data-in=".2">Best<br>night</h1>
<div data-in=".35" style="display:flex;align-items:flex-end;gap:20px;margin-top:40px"><div class="huge" style="font-size:330px;color:{GREEN};text-shadow:0 0 60px {GREEN}66">{count(round(h["best"]), at=.35)}</div>
<div class="unit" style="font-size:70px;padding-bottom:34px">ms</div></div>
<div class="sub" data-in="1.0" style="margin-top:18px">My highest HRV of the year, on {day_label(h["date"])}.</div>
<div class="stats" data-in="1.25">{stats}</div>"""))

    # 8 calendar
    c = d.get("calendar")
    if c and c.get("active_dates"):
        on = {dt.date.fromisoformat(x) for x in c["active_dates"]}
        end = dt.date.fromisoformat(c.get("end") or rng.get("end") or f"{year}-12-31")
        # Start at the first month with WHOOP data, so a member who got the band in the fall
        # doesn't get eight empty rows.
        first = min([dt.date.fromisoformat(rng["start"])] if rng.get("start") else [] + [min(on)])
        grid = ""
        for mth in range(first.month if first.year == year else 1, 13):
            cells = ""
            for dd in range(1, 32):
                try:
                    day = dt.date(year, mth, dd)
                except ValueError:
                    break
                if day > end:
                    cells += '<i class="c" style="background:rgba(255,255,255,.04)"></i>'
                elif day in on:
                    cells += f'<i class="c" style="background:{GREEN};box-shadow:0 0 8px {GREEN}99"></i>'
                else:
                    cells += '<i class="c" style="background:rgba(255,255,255,.10)"></i>'
            grid += (f'<div style="display:flex;align-items:center;gap:10px;margin-top:11px"><span class="unit" '
                     f'style="width:28px;font-size:26px;color:rgba(255,255,255,.6)">{"JFMAMJJASOND"[mth-1]}</span>'
                     f'<div style="display:flex;gap:5px">{cells}</div></div>')
        streak = c.get("longest_streak") or 0
        busiest = esc(c.get("busiest_month") or "")
        sub = f'Longest streak: <b style="color:#fff">{streak} day{"s" if streak != 1 else ""}</b> in a row.'
        if busiest:
            sub += f' Busiest month: <b style="color:#fff">{busiest}</b>.'
        out.append(((GREEN, YELLOW), f"""
<div class="eyebrow" data-in=".1">{span}</div><h1 data-in=".2">{count(len(on), at=.3)} active<br>days</h1><div style="margin-top:34px">{grid}</div>
<div class="sub" data-in="1.9" style="margin-top:34px">{sub}</div>"""))

    # 9 sleep
    s = d.get("sleep")
    if s:
        stats = f'<div class="stat"><b>{s["avg_hours"]:.1f} h</b><span>average night</span></div>'
        if s.get("best_score"):
            stats += f'<div class="stat"><b>{s["best_score"]:.0f}%</b><span>best sleep score</span></div>'
        out.append(((PURPLE, BLUE), f"""
<div class="eyebrow" data-in=".1">Sleep &middot; {s["nights"]} nights tracked</div><h1 data-in=".2">I slept</h1>
<div class="huge" data-in=".35" style="font-size:400px;color:{PURPLE};text-shadow:0 0 60px {PURPLE}88;margin-top:10px">{nice(s["hours"], at=.35)}</div>
<div class="unit" data-in=".5" style="font-size:80px;margin-top:-6px">Hours</div>
<div class="sub" data-in="1.1" style="margin-top:30px">{days_phrase(s["hours"], "asleep")}</div>
<div class="stats" data-in="1.3">{stats}</div>"""))

    # 10 make your own
    out.append(((GREEN, BLUE), f"""
<div class="eyebrow" data-in=".1" style="margin-top:50px">Make your own</div>
<img data-in=".2" data-img="{LOGO}" style="display:block;width:300px;margin-top:24px">
<h1 data-in=".35" style="font-size:120px;margin-top:18px;color:{GREEN};text-shadow:0 0 40px {GREEN}88">WRAPPED</h1>
<div data-pop=".55" style="display:flex;justify-content:center;margin-top:10px">{band_img(330)}</div>
<div class="sub" data-in=".9" style="margin-top:24px;font-size:34px;color:#fff">Connect your WHOOP to Tarin. It pulls your whole history and builds your Wrapped with Claude.</div>
<div class="card" data-in="1.15" style="margin-top:34px;padding:30px 40px;display:flex;justify-content:space-between;align-items:center">
<span class="unit" style="font-size:44px">Free beta</span><span style="display:flex;align-items:center;gap:18px;font-size:30px;font-weight:600"><img data-img="tarin" style="height:72px;border-radius:16px">trainonai.com</span></div>"""))
    return out


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;background:#050506;overflow:hidden}
body{font-family:Inter,sans-serif;color:#fff;-webkit-font-smoothing:antialiased;user-select:none}
#stage{position:absolute;left:50%;top:50%;width:1080px;height:1350px;overflow:hidden;transform-origin:center center;cursor:pointer}
#bg{position:absolute;inset:0;width:1080px;height:1350px}
.slide{position:absolute;inset:0;padding:148px 80px 84px;display:none}.slide.on{display:block}
.top{position:absolute;left:80px;right:80px;top:84px;display:flex;justify-content:space-between;align-items:center;z-index:2}
.brand{font-family:'Barlow Condensed';font-weight:800;font-size:34px;letter-spacing:.22em;color:#16EC06}
.dots{display:flex;gap:9px}.dots i{position:relative;width:22px;height:4px;border-radius:2px;background:rgba(255,255,255,.22);overflow:hidden}
.dots i b{position:absolute;inset:0;width:0;background:#fff}
.eyebrow{font-size:22px;font-weight:600;letter-spacing:.24em;text-transform:uppercase;color:rgba(255,255,255,.62);margin-top:70px}
h1{font-family:'Barlow Condensed';font-weight:800;text-transform:uppercase;font-size:112px;line-height:.9;letter-spacing:.005em;margin-top:16px}
.huge{font-family:'Barlow Condensed';font-weight:800;line-height:.82;letter-spacing:-.01em}
.unit{font-family:'Barlow Condensed';font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.sub{font-size:31px;line-height:1.38;color:rgba(255,255,255,.78);font-weight:500}
.foot{position:absolute;left:80px;right:80px;bottom:62px;display:flex;justify-content:flex-end;align-items:center;gap:16px;font-size:18px;
letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.45);font-weight:600;z-index:2}
.stats{display:flex;margin-top:56px}
.stat{flex:1;padding-left:26px;border-left:2px solid rgba(255,255,255,.16)}
.stat:first-child{padding-left:0;border-left:0}
.stat b{display:block;font-family:'Barlow Condensed';font-weight:800;font-size:76px;line-height:1}
.stat span{font-size:21px;color:rgba(255,255,255,.6);font-weight:500;letter-spacing:.04em}
.stat b span{font:inherit;color:inherit;letter-spacing:inherit}
.card{background:rgba(255,255,255,.06);border:1.5px solid rgba(255,255,255,.12);border-radius:28px}
.c{display:block;width:23px;height:23px;border-radius:6px}
#hint{position:fixed;bottom:10px;left:0;right:0;text-align:center;font:12px Inter,sans-serif;color:rgba(255,255,255,.35);animation:hint 6s forwards}
@keyframes hint{0%,70%{opacity:1}100%{opacity:0}}
"""

JS = r"""
{
const P=4, SPD=0.7, HOLD=5, TAU=Math.PI*2;
const ease=x=>x<=0?0:x>=1?1:1-Math.pow(1-x,3);
const back=x=>{if(x<=0)return 0;if(x>=1)return 1;const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);};
const stage=document.getElementById('stage'), cv=document.getElementById('bg'), g=cv.getContext('2d');
const dpr=Math.min(2,window.devicePixelRatio||1); cv.width=1080*dpr; cv.height=1350*dpr; g.scale(dpr,dpr);
const slides=[...document.querySelectorAll('.slide')], dots=document.querySelector('.dots');
dots.innerHTML=slides.map(()=>'<i><b></b></i>').join('');
const bars=[...dots.querySelectorAll('b')];
function fit(){const s=Math.min(innerWidth/1080,innerHeight/1350);stage.style.transform=`translate(-50%,-50%) scale(${s})`;}
addEventListener('resize',fit);fit();
function rgba(hex,a){const n=parseInt(hex.slice(1),16);return `rgba(${n>>16},${(n>>8)&255},${n&255},${a})`;}
function capsule(x,y,w,h,rot,col){g.save();g.translate(x,y);g.rotate(rot);
  const r=h/2;g.beginPath();g.moveTo(-w/2+r,-r);g.lineTo(w/2-r,-r);g.arc(w/2-r,0,r,-Math.PI/2,Math.PI/2);
  g.lineTo(-w/2+r,r);g.arc(-w/2+r,0,r,Math.PI/2,Math.PI*1.5);g.closePath();
  const lg=g.createLinearGradient(0,-r,0,r);lg.addColorStop(0,'#2a2c30');lg.addColorStop(1,'#0b0c0e');
  g.fillStyle=lg;g.shadowColor=rgba(col,.55);g.shadowBlur=60;g.fill();g.shadowBlur=0;
  g.save();g.clip();g.strokeStyle='rgba(255,255,255,.06)';g.lineWidth=3;
  for(let k=-w/2;k<w/2;k+=14){g.beginPath();for(let j=-r;j<=r;j+=6)g.lineTo(k+3*Math.sin(j/5),j);g.stroke();}g.restore();
  g.strokeStyle='rgba(255,255,255,.12)';g.lineWidth=2;g.stroke();g.restore();}
function bg(t,C){
  const p=TAU*t/P;
  g.fillStyle='#050506';g.fillRect(0,0,1080,1350);
  [[C[0],200+120*Math.sin(p),180+90*Math.cos(p),760,.5],[C[1],900+110*Math.cos(p),1150+100*Math.sin(2*p),850,.42],
   [C[0],560+160*Math.sin(p+2),760+120*Math.cos(p+1),520,.18]].forEach(([c,x,y,r,a])=>{
    const rg=g.createRadialGradient(x,y,0,x,y,r);rg.addColorStop(0,rgba(c,a));rg.addColorStop(.45,rgba(c,a*.35));rg.addColorStop(1,rgba(c,0));
    g.fillStyle=rg;g.fillRect(0,0,1080,1350);});
  [[1110,90,230,20,C[0],1,.35],[1110,90,175,8,C[1],-1,.25],[-20,1370,230,18,C[1],1,.3]].forEach(([x,y,r,w,c,dir,len])=>{
    const a0=dir*p-Math.PI/2;g.lineCap='round';
    g.strokeStyle='rgba(255,255,255,.05)';g.lineWidth=w;g.beginPath();g.arc(x,y,r,0,TAU);g.stroke();
    g.strokeStyle=rgba(c,.55);g.shadowColor=c;g.shadowBlur=30;g.beginPath();g.arc(x,y,r,a0,a0+TAU*len);g.stroke();g.shadowBlur=0;});
  [[1060,760,280,90,C[0],0,5],[960,1250,220,72,C[1],2,3],[-30,980,200,66,C[1],4,8]].forEach(([x,y,w,h,c,ph,bl])=>{
    g.save();g.filter=`blur(${bl}px)`;g.globalAlpha=.8;
    capsule(x+24*Math.sin(p+ph),y+34*Math.sin(p+ph*1.3),w,h,1.1+.3*Math.sin(p+ph),c);g.restore();});
  const lg=g.createLinearGradient(0,0,1080,0);lg.addColorStop(0,'rgba(5,5,6,.55)');lg.addColorStop(.62,'rgba(5,5,6,.25)');lg.addColorStop(1,'rgba(5,5,6,0)');
  g.fillStyle=lg;g.fillRect(0,0,1080,1350);
  for(let i=0;i<26;i++){const sx=(i*97)%1080, sp=((t/P)+(i*0.137))%1, sy=1350-sp*1450;
    g.fillStyle=rgba(i%2?C[0]:C[1],.55*Math.sin(Math.PI*sp));g.beginPath();g.arc(sx+18*Math.sin(p+i),sy,2.4+(i%3),0,TAU);g.fill();}
  g.fillStyle='rgba(255,255,255,.035)';for(let x=13;x<1080;x+=26)for(let y=13;y<1350;y+=26)g.fillRect(x,y,2,2);
}
function fmt(v,el){const d=+(el.dataset.dec||0);let s=v.toFixed(d);if(el.dataset.comma)s=(+s).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});return s+(el.dataset.suf||'');}
function render(el,tb){
  const t=tb/SPD;
  el.querySelectorAll('[data-in]').forEach(e=>{const k=ease((t-(+e.dataset.in))/.55);e.style.opacity=k;e.style.transform=`translateY(${(1-k)*60}px)`;});
  el.querySelectorAll('[data-pop]').forEach(e=>{const k=back((t-(+e.dataset.pop))/.6);e.style.opacity=Math.min(1,k*1.4);e.style.transform=`scale(${.6+.4*k})`;});
  el.querySelectorAll('[data-count]').forEach(e=>{const k=ease((t-(+e.dataset.at||0))/1.1);e.textContent=fmt(+e.dataset.count*k,e);});
  el.querySelectorAll('[data-arc]').forEach(e=>{const k=ease((t-(+e.dataset.at||0))/1.2);const L=+e.dataset.len;e.setAttribute('stroke-dasharray',`${L*(+e.dataset.arc)*k} ${L}`);});
  el.querySelectorAll('[data-grow]').forEach(e=>{const k=ease((t-(+e.dataset.at||0))/1.0);e.style.width=(+e.dataset.grow*k)+'%';});
  el.querySelectorAll('.c').forEach((e,i)=>{const k=ease((t-.4-i*0.004)/.25);e.style.opacity=k;e.style.transform=`scale(${.3+.7*k})`;});
  el.querySelectorAll('[data-float]').forEach(e=>{e.style.transform=`translateY(${14*Math.sin(TAU*tb/P)}px) rotate(${-4+3*Math.sin(TAU*tb/P+1)}deg)`;});
}
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
let cur=0, t0=performance.now(), paused=false, pausedAt=0;
function go(i){cur=(i+slides.length)%slides.length;slides.forEach((s,k)=>s.classList.toggle('on',k===cur));t0=performance.now();}
stage.addEventListener('click',e=>{const r=stage.getBoundingClientRect();go(cur+((e.clientX-r.left)<r.width/3?-1:1));});
addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key===' ')go(cur+1);else if(e.key==='ArrowLeft')go(cur-1);
  else if(e.key==='p'){paused=!paused;if(paused)pausedAt=performance.now();else t0+=performance.now()-pausedAt;}});
go(0);
// render.py drives this: show slide i frozen at time t, with the auto-advance loop off.
let manual=false;
window.__wrap={n:slides.length,hold:HOLD,frame(i,t){manual=true;document.getElementById('hint').style.display='none';
  stage.style.transform='none';stage.style.left='0';stage.style.top='0';
  go(i);const s=slides[cur];bg(t,JSON.parse(s.dataset.col));render(s,t);bars.forEach((b,k)=>b.style.width=k<cur?'100%':k>cur?'0':Math.min(100,t/HOLD*100)+'%');}};
(function loop(now){
  if(manual)return;
  const t=paused?(pausedAt-t0)/1000:(now-t0)/1000;
  if(!paused&&t>HOLD){go(cur+1);}
  const s=slides[cur];bg(still?4:t,JSON.parse(s.dataset.col));render(s,still?99:t);
  bars.forEach((b,k)=>b.style.width=k<cur?'100%':k>cur?'0':Math.min(100,t/HOLD*100)+'%');
  requestAnimationFrame(loop);
})(performance.now());
}
"""


def build(data):
    body = "".join(f'<section class="slide" data-col=\'{json.dumps(list(cols))}\'>{inner}</section>'
                   for cols, inner in slides(data))
    title = f"{esc(data.get('name') or 'My')} WHOOP Wrapped '{str(data.get('year') or 2026)[2:]}"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=block">
<style>{CSS}</style></head><body>
<div id="stage"><canvas id="bg"></canvas>
<div class="top"><div style="display:flex;align-items:center;gap:18px"><img data-img="{LOGO}" style="height:64px"><span class="brand">WRAPPED</span></div><div class="dots"></div></div>
{body}
<div class="foot"><span>Made with Tarin</span><img data-img="tarin" style="height:46px;border-radius:11px"></div></div>
<div id="hint">Tap right for next, left for back. Arrow keys work too. P pauses.</div>
<script>const IMG={{logo:"{asset('whoop-logo-white.png')}",band:"{asset('whoop-band.png')}",tarin:"{asset('tarin-icon.png')}"}};
document.querySelectorAll('img[data-img]').forEach(e=>e.src=IMG[e.dataset.img]);</script>
<script>{JS}</script></body></html>"""


if __name__ == "__main__":
    sys.stdout.write(build(json.loads(pathlib.Path(sys.argv[1]).read_text())))
