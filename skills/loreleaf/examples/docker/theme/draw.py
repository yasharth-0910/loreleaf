import math, random, json, sys
from pathlib import Path
R=random.Random(4); OUT=Path(__file__).resolve().parent  # run me again when the plan gets more lessons or phases
f=lambda v:f"{v:.1f}".rstrip('0').rstrip('.')
PH=[1,1,2,2,2,3,3,3]; COL={1:'#0e6fa3',2:'#c2451a',3:'#1c7a5e'}
def box(x,y,w,h,num=None,ph=1,fill=None,live=True,fs=.62):
    ribs=''.join(f'M{f(x+12+k*(w-24)/max(6,int(w/20)))} {f(y+9)}V{f(y+h-9)}' for k in range(1,max(6,int(w/20))))
    g=f'<rect class="bx p{ph}" x="{f(x+1.5)}" y="{f(y+1.5)}" width="{f(w-3)}" height="{f(h-3)}" rx="3"'+(f' fill="{fill}"' if fill else '')+'/>'
    g+=f'<path class="rib" d="{ribs}" stroke="#06202f" stroke-opacity=".24" stroke-width="{f(max(2,w/110))}"/>'
    g+='<g class="cast" fill="#06202f" fill-opacity=".45">'+''.join(f'<rect x="{f(a)}" y="{f(b)}" width="9" height="7"/>' for a in (x+2,x+w-11) for b in (y+2,y+h-9))+'</g>'
    if num:
        fz=h*fs; g+=f'<rect class="plate" x="{f(x+w/2-fz*.62)}" y="{f(y+h/2-fz*.56)}" width="{f(fz*1.24)}" height="{f(fz*1.12)}" rx="2"/><text class="no" x="{f(x+w/2)}" y="{f(y+h/2+fz*.36)}" font-size="{f(fz)}" text-anchor="middle">{num}</text>'
    return g
def lesson(i,*a,**k): return f'<g data-lesson="{i}">'+box(*a,num=i,ph=PH[i-1],**k)+'</g>'
def sea(y,amp,lam,W,H,col,ph=0,op=1):
    d=f'M0 {f(H)}V{f(y)}'; x=-ph*lam; d=f'M{f(x)} {f(H)}V{f(y)}'
    while x<W+lam: d+=f'q{f(lam/4)} {f(-amp)} {f(lam/2)} 0t{f(lam/2)} 0'; x+=lam
    return f'<path d="{d}V{f(H)}Z" fill="{col}" fill-opacity="{op}"/>'
def crane(x,base,h,reach,col,w=10,hook=None,back=70):
    t=base-h; o=f'<g stroke="{col}" stroke-width="{w}" fill="none" stroke-linejoin="round" stroke-linecap="square"><path d="M{x} {base}V{t}M{x+w*7} {base}V{t}M{x} {f(base-h*.45)}H{x+w*7}M{x} {base}L{x+w*7} {f(base-h*.45)}M{x-back} {t}H{x+reach}"/><path stroke-width="{f(w*.55)}" d="M{x+w*3.5} {t-w*9}L{x-back} {t}M{x+w*3.5} {t-w*9}L{x+reach*.85} {t}M{x+w*3.5} {t-w*9}L{x+w} {t}M{x+w*3.5} {t-w*9}L{x+w*6} {t}"/></g>'
    if hook: hx,hy,sp=hook; o+=f'<g stroke="#26404f" stroke-width="{f(w*.32)}" fill="none"><path d="M{hx-sp*.5} {t}V{hy}M{hx+sp*.5} {t}V{hy}"/></g><rect x="{hx-sp}" y="{hy}" width="{sp*2}" height="{f(w*1.1)}" fill="{col}"/><rect x="{f(hx-sp*.7)}" y="{f(t-w*.9)}" width="{f(sp*1.4)}" height="{f(w*1.8)}" fill="#26404f"/>'
    return o
gull=lambda x,y,s,c='#fff':f'<path d="M{x-s} {y}q{s*.5} {-s*.6} {s} 0q{s*.5} {-s*.6} {s} 0" fill="none" stroke="{c}" stroke-width="{f(s*.16)}" stroke-linecap="round"/>'
def yard(x0,x1,base,h,n,cols,op): # far stacks
    s=f'<g opacity="{op}">'; w=(x1-x0)/n
    for k in range(n):
        for r in range(R.randint(1,4)): s+=f'<rect x="{f(x0+k*w)}" y="{f(base-(r+1)*h)}" width="{f(w-3)}" height="{f(h-3)}" fill="{R.choice(cols)}"/>'
    return s+'</g>'

# ---- cover: a ship being loaded, seen from the side
W,H=1050,1485
s=[f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><rect width="{W}" height="{H}" fill="#bfe2ee"/><path d="M0 0H{W}V230L0 420Z" fill="#d6eef6"/>']
s.append('<g opacity=".55">'+crane(120,800,430,330,'#8fbfd2',9)+crane(700,800,360,300,'#8fbfd2',8)+'</g>'+yard(-10,1060,800,34,17,['#93c1d3','#a3cddc','#84b5c9'],.8))
s.append(crane(30,1060,960,930,'#e8a50c',17,hook=(700,266,120),back=60))
s+= [gull(300,190,26),gull(372,232,18),gull(250,262,15)]
y0=792; hh=122; x0,x1=132,1010
rowsL=[[1,2],[3,4,5],[6,7,8]]
for r,row in enumerate(rowsL):
    w=(x1-x0)/len(row)
    for k,i in enumerate(row): s.append(lesson(i,x0+k*w,y0-(r+1)*hh,w-4,hh-4))
s.append(f'<path d="M66 {y0}H{W}V1140H176Q120 1010 66 {y0}Z" fill="#0b2b40"/><path d="M66 {y0}H{W}v20H72Z" fill="#17455f"/><path d="M152 1062H{W}V1150H176Q163 1108 152 1062Z" fill="#b23a12"/><path d="M52 {y0-34}h14v34h-14zM52 {y0-34}h70M52 {y0-17}h70" fill="none" stroke="#17455f" stroke-width="6"/>')
s.append('<g fill="#9fd0e3">'+''.join(f'<circle cx="{x}" cy="1040" r="8"/>' for x in range(260,1050,130))+'</g><path d="M205 860v64m-22-16q22 34 44 0m-36-38h28" stroke="#9fd0e3" stroke-width="8" fill="none" stroke-linecap="round"/><circle cx="205" cy="850" r="10" fill="none" stroke="#9fd0e3" stroke-width="7"/>')
for k,(y,a,l,c,p) in enumerate(((1096,16,150,'#2f8fb5',.2),(1124,18,190,'#15719c',.6),(1160,16,170,'#0b5c86',.1),(1215,14,240,'#0a4c70',.5),(1290,12,300,'#093c5a',.3),(1370,10,360,'#072c44',.8))): s.append(sea(y,a,l,W,H,c,p))
s.append('</svg>'); (OUT/'cover.svg').write_text(''.join(s))

# ---- scene
W,H=1600,400; s=[f'<svg viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#bfe2ee"/><path d="M0 0H{W}V60L0 190Z" fill="#d6eef6"/>'+yard(-10,1610,306,20,46,['#93c1d3','#a3cddc','#84b5c9'],.75)]
s.append('<g opacity=".5">'+crane(1290,306,190,200,'#7fb2c7',5)+'</g>'+crane(170,330,278,700,'#e8a50c',10,hook=(760,72,62),back=90))
s+=[gull(1130,70,17),gull(1180,96,12),gull(120,60,12)]
y0=246; hh=54
for r,row in enumerate(rowsL):
    w=660/len(row)
    for k,i in enumerate(row): s.append(lesson(i,560+k*w,y0-(r+1)*hh,w-3,hh-3,fs=.66))
s.append(f'<g fill="#fff"><path d="M1262 {y0}V112h120v{y0-112}z"/><path d="M1242 96h160v22h-160z"/></g><g fill="#0b2b40">'+''.join(f'<rect x="{1274+k*26}" y="128" width="16" height="14"/>' for k in range(4))+''.join(f'<rect x="{1274+k*26}" y="{160+j*28}" width="12" height="10"/>' for k in range(4) for j in range(3))+f'</g><path d="M1326 96V56h40v40" fill="#c2451a"/>')
s.append(f'<path d="M500 {y0}H1450L1436 350H560Q520 300 500 {y0}Z" fill="#0b2b40"/><path d="M500 {y0}H1450l-2 12H506Z" fill="#17455f"/><path d="M536 312H1441l-6 40H560Q546 332 536 312Z" fill="#b23a12"/>')
s.append('<path d="M0 318H430V400H0Z" fill="#5c6f7b"/><path d="M0 318H430v12H0Z" fill="#7c909c"/>'+''.join(f'<rect x="{x}" y="330" width="16" height="44" rx="8" fill="#26404f"/>' for x in range(40,430,95))+box(16,262,132,56,fill='#1c7a5e')+box(284,262,132,56,fill='#0e6fa3'))
for y,a,l,c,p in ((342,8,90,'#2f8fb5',.2),(358,9,110,'#15719c',.6),(378,8,130,'#0b5c86',.1)): s.append(sea(y,a,l,W,H,c,p))
s.append('</svg>'); (OUT/'scene.svg').write_text(''.join(s))

# ---- phase pictures
def ph(k):
    s=['<svg viewBox="0 0 500 320" preserveAspectRatio="xMaxYMid slice">']
    if k==1: s+=[ '<path d="M70 0V40M180 0V40" stroke="#fff" stroke-width="0"/>', '<rect x="150" y="26" width="350" height="16" fill="#f2b632"/><path d="M250 42V118M390 42V118" stroke="#fff" stroke-opacity=".8" stroke-width="5"/><rect x="292" y="18" width="56" height="30" fill="#f2b632"/><rect x="216" y="112" width="208" height="14" fill="#f2b632"/>', box(200,126,240,100,fill='#d9551f'), '<path d="M-900 288H500V480H-900Z" fill="#06283c" fill-opacity=".3"/>']
    if k==2:
        cs=['#f2b632','#0e6fa3','#1f8a6a','#e9edf0','#7a2f12']
        for r,(n,off) in enumerate(((4,60),(3,150),(2,240),(1,350))):
            for c in range(n): s.append(box(off+c*(150),320-(r+1)*76,146,73,fill=cs[(r*2+c*3)%5]))
    if k==3:
        s+=['<path d="M388 70l-150 -34v66zM420 70l110 -30v60z" fill="#ffe59a" fill-opacity=".35"/><path d="M382 230l10 -138h26l10 138z" fill="#f4f7f9"/><path d="M386 186l3 -38h32l3 38zM390 118l2-26h26l2 26z" fill="#d9551f"/><rect x="386" y="54" width="38" height="34" fill="#ffd44f"/><path d="M380 54l25-24 25 24z" fill="#d9551f"/><path d="M340 236q30 -26 65 -14q46 -12 66 18l20 80H320z" fill="#0a2740"/>',sea(232,20,150,500,320,'#2f8fb5',.3),sea(262,18,130,500,320,'#1b6d96',.7),sea(292,14,160,500,320,'#0c4a6c',.1),
           '<path d="M150 236l12 26h86l16 -26z" fill="#fff"/><path d="M176 236v-26h22v26zM202 236v-26h22v26zM189 210v-22h22v22z" fill="#f2b632"/>']
    return ''.join(s)+'</svg>'
for k in (1,2,3): (OUT/f'phase-{k}.svg').write_text(ph(k))
# ---- the waterline along the foot of every page
for k,cs in ((1,('#8fcbe0','#0b5c86')),(2,('#f0b49d','#8f2d0d')),(3,('#8fb0d6','#123a63'))):
    s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 100" preserveAspectRatio="none">'
    def per(y,a,lam,c): return f'<path d="M0 100V{y}'+f'q{lam/4:.2f} {-a} {lam/2:.2f} 0t{lam/2:.2f} 0'*math.ceil(1000/lam)+f'V100Z" fill="{c}"/>'
    (OUT/f'edge-{k}.svg').write_text(s+per(24,20,125,cs[0])+per(40,11,107-.3333333,cs[0]).replace(cs[0],cs[0])[:0]+per(44,20,250,cs[1])+'</svg>')
(OUT/'edge.svg').write_text((OUT/'edge-1.svg').read_text())
(OUT/'mark.svg').write_text('<svg viewBox="0 0 100 100">'+box(24,8,52,24,fill='#0e6fa3')+box(10,34,38,24,fill='#c2451a')+box(52,34,38,24,fill='#1c7a5e')+'<path d="M2 62H98L88 82H14Z" fill="#0b2b40"/>'+sea(80,6,32,100,100,'#2f8fb5')+'</svg>')

h=lambda *a:dict(zip(["paper","card","ink","soft","line","accent","code","hl","on"],a[0].split()))|{k+x:v for k,p in zip(("guess","pic","step","do","warn","say","ask","deep"),a[1].split()) for x,v in zip(("","-t"),p.split('/'))}|dict(zip(("good","good-soft","bad","bad-soft","k1","k2","k3","k4","k5"),a[2].split()))
json.dump({"motif":"a harbour, a crane and a container ship","why":"An image really is a stack of sealed containers, and a docker is someone who loads ships.",
 "story":"Before 1956, ships were loaded by hand: sacks, barrels, crates, each a different shape. Then came the steel box in standard sizes, and any ship, crane or lorry could carry anything. Docker did the same for software. This course loads a ship, box by box.",
 "legend":"Every lesson is a container. An outline is still on order. A painted one is on board and ready to open. When you still remember a lesson days later, its number plate turns gold.",
 "title_font":"saira-stencil-one",
 "words":{"contents":"Cargo list","recap":"Stow this","next":"Next container","glossary":"Harbour talk: every word","howto":"Before you cast off","answers":"Answers"},
 "page":{"edge":"bottom","margin":"15mm 17mm 25mm","size":"21mm","lift":"11mm","paper":"#fbfdfe","text":"#ffffff"},
 "colors":{"light":h("#f1f7fa #ffffff #0b2233 #4c6272 #c9dbe5 #b23a12 #e4eef4 #ffdf7a #ffffff","#7a5300/#fff0b8 #0b5c86/#d9edf8 #3e4fa0/#e4e8fa #17694f/#d8f1e6 #b02a2a/#fde3e0 #0c6773/#d5f0f3 #5a3f96/#ebe5f8 #4b5a66/#e3eaef","#17694f #d8f1e6 #b02a2a #fde3e0 #a3336f #17694f #9a4600 #5a6b77 #0b5c86"),
  "dark":h("#081a27 #0f2738 #e6f1f7 #9bb4c3 #24425a #ff9f75 #0d2231 #5c4a12 #081a27","#f4c653/#38300f #8bcaf0/#12354c #b4bffb/#262e52 #83d6b2/#143a2e #ffa39a/#48232a #7fd5e0/#10383f #cbb6f7/#33294f #b9c8d3/#243540","#83d6b2 #143a2e #ffa39a #48232a #f29bc8 #83d6b2 #f4b46b #8fa5b3 #8bcaf0")},
 "phases":[{"name":"On the quay","line":"Get to know the box, the ship and the crane.","light":["#0b5c86","#d9edf8"],"dark":["#8bcaf0","#12354c"]},
  {"name":"Loading","line":"Your own app goes into the box.","light":["#b23a12","#fde6dc"],"dark":["#ff9f75","#47281b"]},
  {"name":"Open sea","line":"Things break far from land. Learn to fix them there.","light":["#123a63","#dde7f3"],"dark":["#a9c6ec","#1a3350"]}]},open(OUT/'theme.json','w'),indent=1,ensure_ascii=False)
(OUT/'style.css').write_text('''/* containers */
.bx.p1 { fill:#0e6fa3; } .bx.p2 { fill:#c2451a; } .bx.p3 { fill:#1c7a5e; } .plate { fill:#ffffff; } [data-lesson] .no { fill:#0b2233; font-family:QTitle; }
.planned .bx { fill:#ffffff; fill-opacity:.42; stroke:#4f8aa5; stroke-width:2.4; stroke-dasharray:9 7; } .planned .rib { stroke-opacity:.09; } .planned .cast { fill-opacity:.2; } .planned .plate { fill:none; } .planned .no { fill:#3f7690; } .known .plate { fill:#ffd44f; }
.scene { border-radius:0; } h1,h2 { letter-spacing:0; font-weight:400; } h3 { font-family:QBody; } .hd { font-family:QBody; font-weight:800; }
/* every box is steel: square corners and a corrugated top rail */
.b { border-radius:2px; padding-top:1.7rem; background:repeating-linear-gradient(90deg,var(--c) 0 8px,color-mix(in srgb,var(--c) 68%,#001522) 8px 11px) 0 0/100% 10px no-repeat,var(--t); } .hd svg, .opt, .ans, .lv > div, .codebox, .btn, .flow li, .lets li, .num, .layers div, .state, .bars .tr, .bars .tr i, .gr td, .tag, body.sheet h2 { border-radius:2px; }
.opener .art svg { overflow:visible; } .opener { border-radius:2px; background:repeating-linear-gradient(90deg,#00000000 0 26px,#00000026 26px 31px),var(--op); border:solid color-mix(in srgb,var(--op) 62%,#001522); border-width:7px 9px; } .opener > div:not(.art) { padding-right:40%; } .opener .big { font-weight:400; justify-self:start; align-self:start; background:#ffffff; color:#0b2233; padding:.12em .18em .16em; line-height:.8; } .opener h1 { font-weight:400; }
/* contents as a cargo list */
.print .contents .toc a { border-bottom:1.5px solid var(--line); padding:.38rem 0; } .print .toc h3 { font-family:QTitle; font-weight:400; font-size:15pt; }
.cover .ct { padding-top:177mm!important; padding-left:52mm!important; } .cover h1 { color:#ffffff; font-size:66pt!important; font-weight:400; } .cover .sub { color:#eaf6fb; position:absolute; top:249mm; left:20mm; max-width:15cm!important; margin:0!important; font-size:16pt!important; } .cover .ft { color:#a9d3e4; }
@media (max-width:640px) { .opener > div:not(.art) { padding-right:0; } .scene { overflow-x:auto; } .scene svg { width:62rem; margin-left:-14rem; } }
''')
