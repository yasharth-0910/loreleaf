import math, random, json
from pathlib import Path
R=random.Random(11); OUT=Path(__file__).resolve().parent  # run me again when the plan gets more lessons or phases
f=lambda v:f"{v:.1f}".rstrip('0').rstrip('.')
CORD=['#d8a531','#d7e3da','#c9503f']; PH=[0,0,1,1,2]
def jack(x,y,r,lamp='#3b2a22',tag=None,ring='#d8a531'):
    s=f'<circle cx="{f(x)}" cy="{f(y-r*2.15)}" r="{f(r*.52)}" fill="{lamp}"/><circle cx="{f(x-r*.16)}" cy="{f(y-r*2.32)}" r="{f(r*.15)}" fill="#fff" fill-opacity=".35"/>'
    return s+f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{ring}"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.72)}" fill="#8f6716"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.5)}" fill="#140d0a"/>'
def plug(x,y,r,c):  # a plug standing in its jack, seen from the front and a little above
    return f'<rect x="{f(x-r*.42)}" y="{f(y-r*.5)}" width="{f(r*.84)}" height="{f(r*1.9)}" rx="{f(r*.3)}" fill="{c}"/><rect x="{f(x-r*.56)}" y="{f(y+r*.1)}" width="{f(r*1.12)}" height="{f(r*.34)}" rx="{f(r*.1)}" fill="#140d0a" fill-opacity=".45"/>'
def cord(x0,y0,x1,y1,c,w,sag):
    d=f'M{f(x0)} {f(y0)}C{f(x0)} {f(y0+sag)} {f(x1)} {f(y1-sag*.4)} {f(x1)} {f(y1)}'
    return f'<path d="{d}" fill="none" stroke="#0c0705" stroke-opacity=".35" stroke-width="{f(w*1.5)}" transform="translate({f(w*.7)} {f(w*.7)})"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{f(w)}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="{f(w*.25)}" stroke-dasharray="{f(w*.6)} {f(w*.7)}"/>'
def wood(w,h,base,n,op=.12):
    return f'<rect width="{w}" height="{h}" fill="{base}"/><g stroke="#140d0a" stroke-opacity="{op}" fill="none" stroke-width="3">'+''.join(f'<path d="M0 {f(y)}'+''.join(f'q{f(w/8)} {f(R.uniform(-12,12))} {f(w/4)} 0' for _ in range(4))+'"/>' for y in [h/n*(i+R.random()) for i in range(n)])+'</g>'
def line(i,x,y,r,tx,ty,w,sag,fs):  # one lesson: jack, lamp, name plate, and the cord that gets plugged in
    c=CORD[PH[i-1]]
    return f'<g data-lesson="{i}"><g class="glow"><circle cx="{f(x)}" cy="{f(y-r*2.15)}" r="{f(r*1.5)}" fill="#ffd564" fill-opacity=".35"/></g>'+jack(x,y,r).replace('fill="#3b2a22"','class="lamp"',1)+f'<rect class="plate" x="{f(x-r*1.5)}" y="{f(y-r*4.9)}" width="{f(r*3)}" height="{f(r*1.75)}" rx="{f(r*.14)}"/><text class="no" x="{f(x)}" y="{f(y-r*3.5)}" font-size="{f(fs)}" text-anchor="middle">{i}</text><g class="cord">'+cord(x,y+r,tx,ty,c,w,sag)+plug(x,y,r,c)+'</g></g>'
def panel(x0,y0,cols,rows,dx,dy,r,skip=()):
    s=''
    for j in range(rows):
        for i in range(cols):
            x,y=x0+i*dx,y0+j*dy
            if any(abs(x-a)<b and abs(y-c)<d for a,b,c,d in skip): continue
            s+=jack(x,y,r,lamp='#4a352a')
    return s

# ---- cover
W,H=1050,1485
s=[f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">'+wood(W,H,'#4a2a1c',46),'<rect x="58" y="430" width="934" height="640" rx="14" fill="#143d33"/><rect x="58" y="430" width="934" height="640" rx="14" fill="none" stroke="#d8a531" stroke-width="7"/><rect x="76" y="448" width="898" height="604" rx="8" fill="none" stroke="#d8a531" stroke-opacity=".5" stroke-width="2"/>']
P=[(210,640),(420,640),(630,640),(840,640),(525,900)]
s.append(panel(136,540,14,1,60,60,11)+panel(136,1010,14,1,60,60,11)+panel(136,800,14,1,60,60,11,skip=[(525,70,800,60)]))
s.append('<path d="M0 1130H1050V1485H0Z" fill="#6a3d27"/><path d="M0 1130H1050v16H0Z" fill="#a4683f"/><path d="M0 1146H1050v10H0Z" fill="#140d0a" fill-opacity=".35"/>')
T=[150,337,525,713,900]
for t in T: s.append(f'<ellipse cx="{t}" cy="1212" rx="30" ry="11" fill="#140d0a"/><ellipse cx="{t}" cy="1210" rx="30" ry="11" fill="none" stroke="#d8a531" stroke-width="5"/>')
order=[1,2,3,4,5]
for i,(x,y) in zip(order,P): s.append(line(i,x,y+60,25,T[i-1],1210,15,300,44))
s.append('</svg>'); (OUT/'cover.svg').write_text(''.join(s))

# ---- scene
W,H=1600,400; R.seed(5)
s=[f'<svg viewBox="0 0 {W} {H}">'+wood(W,H,'#4a2a1c',14),'<rect x="40" y="22" width="1520" height="258" rx="10" fill="#143d33" stroke="#d8a531" stroke-width="5"/>']
X=[240,520,800,1080,1360]; s.append(''.join(jack(x,y,8,lamp='#4a352a') for y in (74,140,206,262) for x in range(80,1560,40) if all(abs(x-a)>75 for a in X)))
s.append('<path d="M0 314H1600V400H0Z" fill="#6a3d27"/><path d="M0 314H1600v9H0Z" fill="#a4683f"/>')
T=[330,600,800,1010,1270]
for t in T: s.append(f'<ellipse cx="{t}" cy="358" rx="21" ry="8" fill="#140d0a"/><ellipse cx="{t}" cy="357" rx="21" ry="8" fill="none" stroke="#d8a531" stroke-width="4"/>')
for i,x in enumerate(X,1): s.append(line(i,x,176,22,T[i-1],357,12,120,40))
s.append('</svg>'); (OUT/'scene.svg').write_text(''.join(s))

# ---- phases
def ph(k):
    s=['<svg viewBox="0 0 500 320" preserveAspectRatio="xMaxYMid slice">']
    if k==1:
        s.append(jack(330,180,44,lamp='#ffd564').replace('fill="#fff" fill-opacity=".35"','fill="#fff" fill-opacity=".8"')+'<circle cx="330" cy="85" r="70" fill="#ffd564" fill-opacity=".25"/>')
        s.append(cord(330,224,120,330,CORD[0],24,130)+plug(330,180,44,CORD[0]))
    if k==2:
        pts=[(150+i*95,80+j*105) for j in range(2) for i in range(4)]
        for n,(x,y) in enumerate(pts): s.append(jack(x,y+22,18,lamp='#ffd564' if n in (0,2,5,7) else '#4a352a'))
        for (a,b),c in zip(((0,7),(5,2)),(CORD[0],CORD[1])):
            (x0,y0),(x1,y1)=pts[a],pts[b]; s.append(cord(x0,y0+40,x1,y1+40,c,13,170)+plug(x0,y0+22,18,c)+plug(x1,y1+22,18,c))
    if k==3: # the operator's headset
        s.append('<path d="M190 210V170a130 130 0 0 1 260 0v40" fill="none" stroke="#d8a531" stroke-width="16"/><rect x="164" y="170" width="54" height="100" rx="24" fill="#140d0a"/><rect x="422" y="170" width="54" height="100" rx="24" fill="#140d0a"/><path d="M190 268q10 40 96 34" fill="none" stroke="#d8a531" stroke-width="8"/><path d="M284 284l44 6v24l-44 4z" fill="#140d0a"/><circle cx="191" cy="220" r="13" fill="#d8a531"/><circle cx="449" cy="220" r="13" fill="#d8a531"/>'+cord(449,268,480,340,CORD[2],10,20))
    return ''.join(s)+'</svg>'
for k in (1,2,3): (OUT/f'phase-{k}.svg').write_text(ph(k))
# ---- a strip of jacks along the top of every page, with one more lamp lit in each phase
def edge(k):
    s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 60" preserveAspectRatio="none"><rect width="1050" height="54" fill="#143d33"/><rect y="50" width="1050" height="5" fill="#d8a531"/>'
    for i in range(25): s+=jack(45+i*40,38,8,lamp='#ffd564' if (k and i%(9-2*k)==2) else '#4a352a')
    return s+'</svg>'
for k in (1,2,3): (OUT/f'edge-{k}.svg').write_text(edge(k))
(OUT/'edge.svg').write_text(edge(0))
(OUT/'mark.svg').write_text('<svg viewBox="0 0 100 100"><rect x="4" y="4" width="92" height="92" rx="10" fill="#143d33"/>'+jack(50,58,17,lamp='#ffd564')+cord(50,74,82,98,CORD[2],9,14)+plug(50,58,17,CORD[2])+'</svg>')

h=lambda *a:dict(zip(["paper","card","ink","soft","line","accent","code","hl","on"],a[0].split()))|{k+x:v for k,p in zip(("guess","pic","step","do","warn","say","ask","deep"),a[1].split()) for x,v in zip(("","-t"),p.split('/'))}|dict(zip(("good","good-soft","bad","bad-soft","k1","k2","k3","k4","k5"),a[2].split()))
json.dump({"motif":"an old telephone switchboard","why":"Handlers really are plugged into named lines, and one call reaches everyone on that line.",
 "story":"Before phones could dial, a person sat at a wall of sockets and connected every call by hand. Callers only had to know a name. This library does the same job in 123 lines: it knows who is plugged in where, and passes each call on. You start as a caller and finish as the operator.",
 "legend":"Every lesson is a line on the panel. A cord goes in when the lesson is written. Its lamp lights up when you still remember the lesson days later.",
 "title_font":"special-elite",
 "words":{"contents":"The exchange","recap":"Note for the next shift: what to keep","next":"Next line","glossary":"Every word","howto":"Your first day at the panel"},
 "page":{"edge":"top","size":"12mm","margin":"23mm 18mm 18mm","paper":"#fbfcfa","text":"#4d5a53"},
 "colors":{"light":h("#f2f6f1 #ffffff #1d1a16 #55605a #cfdad1 #14604d #e6ede5 #ffe08a #ffffff","#7a5200/#fdeebf #2a5d86/#e0edf5 #6d3f86/#f1e6f6 #14604d/#d9efe6 #a8322a/#fce3de #0f6470/#d8eef1 #4b4a93/#e8e8f7 #5f4636/#efe5dc","#14604d #d9efe6 #a8322a #fce3de #8a2f6a #14604d #8f4a00 #636e67 #2a5d86"),
  "dark":h("#111a17 #1a2622 #eaf1ec #a5b5ac #2f423a #7ed0b2 #16211d #57480f #111a17","#f0c75e/#38300f #94c8ec/#17303f #d5aeea/#37264a #7ed0b2/#143a2e #f5a196/#47241f #7fd0db/#12363c #b9b9f5/#2a2a4e #d6bca6/#372a20","#7ed0b2 #143a2e #f5a196 #47241f #eb9ccb #7ed0b2 #f0b36c #95a69d #94c8ec")},
 "phases":[{"name":"The caller","line":"You learn the names and make your first calls.","light":["#14604d","#d9efe6"],"dark":["#7ed0b2","#143a2e"]},
  {"name":"The panel","line":"You open the back and follow the wires.","light":["#6a3d27","#f3e6dc"],"dark":["#e0b08e","#3b2718"]},
  {"name":"The operator","line":"Now you run the exchange yourself.","light":["#8f2f28","#fae2de"],"dark":["#f2a59c","#432220"]}]},open(OUT/'theme.json','w'),indent=1,ensure_ascii=False)
(OUT/'style.css').write_text('''/* the panel */
.lamp { fill:#5a4436; } .plate { fill:#f5efdf; } .no { fill:#1d1a16; font-family:QTitle; } .planned .cord, .glow { display:none; } .planned .plate { fill:#f5efdf; fill-opacity:.38; } .planned .no { fill:#f5efdf; } .known .lamp { fill:#ffd564; } .known .glow { display:inline; }
.scene { border-radius:8px; } h1,h2,h3 { font-weight:400; letter-spacing:-.01em; } .hd { font-weight:400; font-size:1.08rem; }
/* boxes are brass-edged name plates with two screws */
.b { border-radius:7px; border:1.5px solid color-mix(in srgb,var(--c) 45%,transparent); background:radial-gradient(circle at 11px 11px,color-mix(in srgb,var(--c) 55%,transparent) 0 2.600px,transparent 3px),radial-gradient(circle at calc(100% - 11px) 11px,color-mix(in srgb,var(--c) 55%,transparent) 0 2.600px,transparent 3px),var(--t); padding-top:1.350rem; } .look { box-shadow:none; }
.hd svg { border-radius:50%; } .num { border-radius:50%; } .opt, .ans, .codebox, .btn, .flow li, .lets li, .lv > div { border-radius:5px; }
.opener { border-radius:8px; box-shadow:inset 0 0 0 4px #d8a531, inset 0 0 0 7px var(--op); } .opener .big { font-weight:400; }
.cover .ct { text-align:center; padding-top:27mm!important; } .cover h1 { color:#f5efdf; font-weight:400; font-size:78pt!important; } .cover .sub { color:#f0dcc0; margin:.6rem auto 0!important; } .cover .ft { color:#f0dcc0; text-align:center; }
@media (max-width:640px) { .scene { overflow-x:auto; } .scene svg { width:58rem; } }
'''.replace('.600px','.6px').replace('.350rem','.35rem'))
