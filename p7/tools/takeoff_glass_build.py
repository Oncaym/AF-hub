import json, re
s=open('orig.html').read()
IM=json.load(open('imgs.json')); GL=open('gl.json').read()
R='#d7263d'
def dimh(x0,x1,y,t,fs=4.2,up=True):
    return (f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{R}" stroke-width=".45"/>'
            f'<line x1="{x0}" y1="{y-2}" x2="{x0}" y2="{y+2}" stroke="{R}" stroke-width=".45"/><line x1="{x1}" y1="{y-2}" x2="{x1}" y2="{y+2}" stroke="{R}" stroke-width=".45"/>'
            + lab((x0+x1)/2, y-1.8 if up else y+5, t, fs))
def dimv(x,y0,y1,t,fs=4.2,side=1):
    return (f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{R}" stroke-width=".45"/>'
            f'<line x1="{x-2}" y1="{y0}" x2="{x+2}" y2="{y0}" stroke="{R}" stroke-width=".45"/><line x1="{x-2}" y1="{y1}" x2="{x+2}" y2="{y1}" stroke="{R}" stroke-width=".45"/>'
            + lab(x+side*2.5,(y0+y1)/2+1.5,t,fs,'start' if side>0 else 'end'))
def lab(x,y,t,fs,anchor='middle'):
    w=len(t)*fs*0.5; x0={'middle':x-w/2,'start':x,'end':x-w}[anchor]
    return f'<rect x="{x0-0.8}" y="{y-fs*0.85}" width="{w+1.6}" height="{fs*1.1}" fill="#fff" opacity=".9"/><text x="{x}" y="{y}" font-size="{fs}" fill="{R}" font-weight="650" style="text-anchor:{anchor}">{t}</text>'
def vline(x,y0,y1,dash='1.6 1'): return f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{R}" stroke-width=".5" stroke-dasharray="{dash}"/>'
def hline(y,x0,x1,dash='1.6 1'): return f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{R}" stroke-width=".5" stroke-dasharray="{dash}"/>'
def fig(key,title,sub,ann,w=None):
    x0,y0,x1,y1=IM[key]['clip']
    return (f'<div class="card"><div class="mkh"><b>{title}</b><span>{sub}</span></div>'
            f'<svg viewBox="{x0} {y0} {x1-x0} {y1-y0}" class="mk gdet"><image href="{IM[key]["img"]}" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"/>{ann}</svg></div>')
A=(vline(42.86,604,686)+vline(70.96,630,662)+dimh(42.86,70.96,627,'1-9/16"')+dimh(42.86,87.86,606,'2-1/2" frame',3.8,False)
   +vline(164.5,604,686,'4 1 1 1')+vline(158.87,630,662)+vline(170.12,630,662)+dimh(158.87,170.12,627,'5/8" joint')+lab(164.5,670,'c/l · glass 5/16" each side',3.8)
   +lab(56,676,'JAMB (4)',4.2)+lab(205,688,'VERTICAL (5)',4.2))
B=(hline(96.37,342,425)+hline(124.5,350,385)+dimv(350,96.37,124.5,'1-9/16"',4.2,-1)
   +hline(218.12,342,425,'4 1 1 1')+hline(212.5,350,385)+hline(223.75,350,385)+dimv(350,212.5,223.75,'5/8"',4.2,-1)+lab(395,228.5,'c/l ± 5/16"',3.8,'start')
   +hline(337.5,350,385)+hline(365.62,342,425)+dimv(350,337.5,365.62,'1-9/16"',4.2,-1)
   +lab(400,110,'HEAD (1)',4.2,'start')+lab(400,205,'HORIZ. (2)',4.2,'start')+lab(400,355,'SILL (3)',4.2,'start'))
C=(hline(650.7,486,530)+hline(668.7,486,530)+hline(659.7,483,560,'4 1 1 1')+dimv(489,650.7,668.7,'1"',3.6,-1)
   +lab(560,646,'½" T stem in the joint',3.4,'start')+lab(560,676,'glass edge 0.50" from c/l',3.4,'start')
   +lab(548,624,'3-1/2" flange (2 × 1-1/2" + ½")',3.2,'start'))
KGSFIG=fig('sbiPlan','Clearwall SBI — plan (jamb 4 · vertical 5)','Kawneer ADMD100EN p.10 · EC 97911-311',A)+fig('sbiSec','Clearwall SBI — section (head 1 · horizontal 2 · sill 3)','glass 13/16" monolithic lami (not by Kawneer)',B)

DX=json.load(open('/home/claude/p7/dxf/dxfimgs.json'))
def dfig(key,title,ann,cap=''):
    x0,x1,y0,y1=DX[key]['ext']
    return (f'<div class="card"><div class="mkh"><b>{title}</b><span>Kawneer Clearwall SBI 7-1/2" DXF</span></div>'
            f'<svg viewBox="{x0} {-y1} {x1-x0} {y1-y0}" class="mk gdet"><image href="{DX[key]["img"]}" x="{x0}" y="{-y1}" width="{x1-x0}" height="{y1-y0}"/>{ann}</svg><div class="mkf">{cap}</div></div>')
def L(x1,y1,x2,y2,dash='.08 .05',w=.022,c='#d7263d'): return f'<line x1="{x1}" y1="{-y1}" x2="{x2}" y2="{-y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
def T(x,y,t,fs=.17,anchor='middle',c='#d7263d'):
    w=len(t)*fs*.52; xx={'middle':x-w/2,'start':x,'end':x-w}[anchor]
    return f'<rect x="{xx-.03}" y="{-y-fs*.85}" width="{w+.06}" height="{fs*1.1}" fill="#fff" opacity=".9"/><text x="{x}" y="{-y}" font-size="{fs}" fill="{c}" font-weight="650" style="text-anchor:{anchor}">{t}</text>'
B_='#2f6fd6'
def vset(xs,ya,yb,labels,ylab):
    s=''
    for (x,lab,c,dash) in xs: s+=L(x,ya,x,yb,dash,.024,c)
    return s
JAMB=(L(88.9797,4.7,88.9797,9.5,'none',.03,B_)+L(91.4797,4.7,91.4797,9.5,'none',.03,B_)+L(90.5422,4.7,90.5422,9.5)+L(90.2297,4.7,90.2297,9.5,'.25 .06 .05 .06',.018,'#555')
      +T(88.93,9.0,'frame face',.15,'end',B_)+T(91.53,9.0,'DLO',.15,'start',B_)+T(90.6,8.75,'glass edge',.15,'start'))
VERT=(L(99.9505,4.7,99.9505,9.5,'none',.03,B_)+L(102.4505,4.7,102.4505,9.5,'none',.03,B_)+L(100.888,4.7,100.888,9.5)+L(101.513,4.7,101.513,9.5)+L(101.2005,4.7,101.2005,9.5,'.25 .06 .05 .06',.018,'#555')
      +T(99.9,9.0,'DLO',.15,'end',B_)+T(102.5,9.0,'DLO',.15,'start',B_)+T(101.2005,8.75,'c/l',.15))
HEAD=(L(88.0,20.0972,92.7,20.0972,'none',.03,B_)+L(88.0,17.5972,92.7,17.5972,'none',.03,B_)+L(88.0,18.5347,92.7,18.5347)
      +T(92.75,20.13,'frame face',.15,'end',B_)+T(92.75,17.40,'DLO',.15,'end',B_)+T(88.3,18.62,'glass edge',.15,'start'))
HORZ=(L(98.8,17.6649,103.5,17.6649,'none',.03,B_)+L(98.8,20.1649,103.5,20.1649,'none',.03,B_)+L(98.8,18.6024,103.5,18.6024)+L(98.8,19.2274,103.5,19.2274)
      +T(103.55,20.2,'DLO',.15,'end',B_)+T(103.55,17.47,'DLO',.15,'end',B_)+T(99.1,18.95,'glass edges · 5/8" joint',.14,'start'))
SILL=(L(109.1,17.6596,113.8,17.6596,'none',.03,B_)+L(109.1,20.1596,113.8,20.1596,'none',.03,B_)+L(109.1,19.2221,113.8,19.2221)
      +T(113.85,17.46,'frame face',.15,'end',B_)+T(113.85,20.22,'DLO',.15,'end',B_)+T(109.4,19.30,'glass edge',.15,'start'))
KGSFIG=(dfig('jamb','Jamb (plan)',JAMB,'Glass edge = DLO + 15/16" (into the frame) = frame face + 1-9/16"')+dfig('vert','Intermediate vertical (plan)',VERT,'Glass edge = DLO + 15/16" each side (into the mullion); 15/16 + 5/8 + 15/16 = 2-1/2" → glass 5/16" off c/l')+dfig('head','Head (section)',HEAD,'Glass edge = DLO + 15/16" (into the frame) = frame face + 1-9/16"')
        +dfig('horz','Intermediate horizontal (section)',HORZ,'Same as vertical: 15/16" + 5/8" + 15/16"')+dfig('sill','Sill (section)',SILL,'Glass edge = DLO + 15/16" (into the frame) = frame face + 1-9/16"'))

T7FIG=fig('tDet2','½" SSTL T-mullion at the glass joint','167-A-501 EL ENCLOSURE DETAIL 2',C)+fig('tCorner','Corner — glass to 4½" SSTL corner, ¼" sealant','167-A-502 PLAN DETAIL 1 (same 0.50" rule used, ±⅛")','')
LEG_K=('<div class="legend"><span><span class="sw" style="background:#e8870e"></span>Head / sill 2-1/2"</span><span><span class="sw" style="background:#7b4fd6"></span>Jamb</span>'
       '<span><span class="sw" style="background:#2f6fd6"></span>Vertical</span><span><span class="sw" style="background:#13a36e"></span>Horizontal</span><span><span class="sw" style="border:1.5px dashed #d7263d"></span>Glass size (W × H, in)</span></div>')
LEG_T=('<div class="legend"><span><span class="sw" style="background:#2f6fd6"></span>½" T stem (seen in the joint)</span><span><span class="sw" style="background:#2f6fd6;opacity:.25"></span>3½" flange behind glass</span>'
       '<span><span class="sw" style="border:1.5px dashed #d7263d"></span>Glass size (W × H, in)</span></div>')
BTN='<button class="glxls xls2">⬇ Excel — glass sizes (KB + 167th)</button>'
SEC_K=f'''<section class="ktab" id="k-kgl">
  <div class="note">Glass size for pricing, before shop drawings: the Clearwall SBI frame is drawn on KGS-A-421 / A-424 and the Kawneer infill formula is applied. Kawneer Clearwall SBI 7-1/2" DXF: <b>INFILL SIZE = DLO + 1-7/8"</b> (15/16" past the DLO on every edge, 5/8" joint at mullions). DLO = between the 2-1/2" member faces, so the glass edge is <b>1-9/16"</b> in from the frame outside face at head / sill / jamb, and <b>5/16"</b> off the c/l at intermediate mullions. Frame outside face = the A-drawing frame line (≈1" inside the opening each side, no shim taken off). Lites in one frame row are made equal width (same as we draw them). Old list used DLO + 1".</div>
  <div class="grid gd2">{KGSFIG}</div>
  <div class="card"><div class="mkh"><b>KB elevator glass — totals</b>{BTN}</div><div id="kgltb"></div></div>
  {LEG_K}<div class="glinfo" id="kglinfo"></div>
  <div class="grid" id="kglv"></div>
</section>
'''
SEC_T=f'''<section class="tab" id="t-gl">
  <div class="note">Glass size for pricing, before shop drawings: the ½" SSTL T-mullions are drawn on 167-A-201 / A-202 / A-415 / A-416 (the elevations show the stem as a ½" double line) and the joint from 167-A-501 det 2 / A-502 det 7 is applied: ½" stem + ¼" black sealant each side → <b>glass edge 0.50" from the stem c/l</b> (1" joint), same at head, sill and the 4½" corner. Lites in a row equal width, or mirror-symmetric where the design differs (front: narrow / wide / wide / narrow). GL-05 side lites beside the platform elevators are not ours (12-11). Old list used DLO + 1".</div>
  <div class="grid gd2">{T7FIG}</div>
  <div class="card"><div class="mkh"><b>167th elevator glass — totals</b>{BTN}</div><div id="s7gltb"></div></div>
  {LEG_T}<div class="glinfo" id="s7glinfo"></div>
  <div class="grid" id="s7glv"></div>
</section>
'''
CSS='''<style>
  svg.glv { max-height:none; } #kglv { grid-template-columns:repeat(auto-fill,minmax(420px,1fr)); } #s7glv { grid-template-columns:repeat(auto-fill,minmax(560px,1fr)); }
  .gd2 { grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); margin-bottom:14px; } svg.gdet { max-height:520px; cursor:grab; } svg.glv { cursor:grab; }
  svg .gt { fill:#b3132b; font-weight:650; text-anchor:middle; font-family:system-ui,sans-serif; } svg .gg { cursor:pointer; }
  svg .gg:hover rect:first-child, svg .gg.on rect:first-child { fill-opacity:.22; stroke-width:1.4; }
  .glinfo { position:sticky; top:var(--hh,150px); z-index:5; background:#fff7f8; border:1px solid #f1c6cd; border-radius:8px; padding:7px 11px; font-size:12px; margin:0 0 12px; }
  .xls2 { border:1px solid var(--line); border-radius:7px; padding:4px 10px; background:#fff; font:inherit; cursor:pointer; }
</style>
'''
# --- insert tab buttons
b_old='<button data-k="kcut">Cutting (FFD)</button></nav>'; assert s.count(b_old)==1
s=s.replace(b_old,'<button data-k="kcut">Cutting (FFD)</button><button data-k="kgl">Glass sizes</button></nav>')
t_old='<button data-t="j3">3D joints</button></nav>'; assert s.count(t_old)==1
s=s.replace(t_old,'<button data-t="j3">3D joints</button><button data-t="gl">Glass sizes</button></nav>')
# --- sections
k_end='<div id="cutbox"></div></section>'; assert s.count(k_end)==1
s=s.replace(k_end,k_end+'\n'+SEC_K)
j_end='<section class="tab" id="t-j3">'; i=s.index(j_end); j=s.index('</section>',i)+len('</section>')
s=s[:j]+'\n'+SEC_T+s[j:]
# --- css + script
s=s.replace('</head>',CSS+'</head>',1)
JS=open('src/gl.js').read()
IMJ=json.dumps({'front534':IM['front534']})
s=s.replace('</body>',f'<script>window.GL={GL};window.GLIMG={IMJ};</script>\n<script>\n{JS}</script>\n</body>',1)
open('takeoff.html','w').write(s)
print(len(s))
