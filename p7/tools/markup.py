"""Draw the glass-size frame markup on the A-drawings (KB Clearwall SBI + 167th T-mullion) from kb_cw.json / s167_t.json."""
import pymupdf, json, os
from fractions import Fraction
def fr(x):
    n=round(x*16); w,r=divmod(n,16)
    if r==0: return f'{w}'
    f=Fraction(r,16); return f'{w}-{f.numerator}/{f.denominator}'
KB=pymupdf.open(os.environ.get('P7_KB_PDF','KB.pdf')); S7=pymupdf.open(os.environ.get('P7_S167_PDF','S167.pdf'))
kb=json.load(open('kb_cw.json')); s7=json.load(open('s167_t.json'))
drop={'533P-3-G1','534P-3-G1'}
out=pymupdf.open()
BLUE=(0.1,0.45,0.95); RED=(0.85,0,0)
def legend(pg,lines):
    x,y=70,22
    r=pymupdf.Rect(x-4,y-9,x+760,y+len(lines)*11-4)
    pg.draw_rect(r,color=RED,fill=(1,1,1),width=0.8)
    for i,t in enumerate(lines): pg.insert_text((x,y+i*11),t,fontsize=8.5 if i==0 else 7.5,color=RED if i==0 else (0,0,0),fontname='helv')
def label(pg,g,txt,fs):
    r=pymupdf.Rect(*g); c=((r.x0+r.x1)/2,(r.y0+r.y1)/2)
    w=pymupdf.get_text_length(txt,fontname='helv',fontsize=fs)
    rot=0
    if w>r.width-2 and r.height>r.width:  # vertical text for tall narrow lites
        pg.insert_text((c[0]+fs/3,c[1]+w/2),txt,fontsize=fs,color=RED,fontname='helv',rotate=90); return
    yy=r.y0+max(fs*2.2,r.height*0.2)
    pg.draw_rect(pymupdf.Rect(c[0]-w/2-1,yy-fs*0.85,c[0]+w/2+1,yy+fs*0.3),color=None,fill=(1,1,1),fill_opacity=0.85)
    pg.insert_text((c[0]-w/2,yy),txt,fontsize=fs,color=RED,fontname='helv')
# ---------- KB (Clearwall SBI)  1/4"=1'-0"  -> 1.5 pt/in
PT=1.5
for pno,sheet in ((56,'KGS-A-421'),(59,'KGS-A-424')):
    out.insert_pdf(KB,from_page=pno-1,to_page=pno-1); pg=out[-1]
    sh=pg.new_shape(); mem=set()
    for g in [x for x in kb if x['page']==pno]:
        gx0,gy0,gx1,gy1=g['glass_pt']; f=g['frame']; k=g['kinds']  # x0 x1 y0 y1
        # perimeter members: 2-1/2" inside frame face ; intermediate: c/l +/- 1-1/4"
        if k[0]=='P': mem.add((round(f[0],1),round(gy0-2.34,1),round(f[0]+2.5*PT,1),round(gy1+2.34,1)))
        else: cl=gx0-0.3125*PT; mem.add((round(cl-1.25*PT,1),round(gy0-2.34,1),round(cl+1.25*PT,1),round(gy1+2.34,1)))
        if k[1]=='P': mem.add((round(f[2]-2.5*PT,1),round(gy0-2.34,1),round(f[2],1),round(gy1+2.34,1)))
        else: cl=gx1+0.3125*PT; mem.add((round(cl-1.25*PT,1),round(gy0-2.34,1),round(cl+1.25*PT,1),round(gy1+2.34,1)))
        if k[2]=='P': mem.add((round(gx0,1),round(f[1],1),round(gx1,1),round(f[1]+2.5*PT,1)))
        else: cl=gy0-0.3125*PT; mem.add((round(gx0,1),round(cl-1.25*PT,1),round(gx1,1),round(cl+1.25*PT,1)))
        if k[3]=='P': mem.add((round(gx0,1),round(f[3]-2.5*PT,1),round(gx1,1),round(f[3],1)))
        else: cl=gy1+0.3125*PT; mem.add((round(gx0,1),round(cl-1.25*PT,1),round(gx1,1),round(cl+1.25*PT,1)))
    for m in mem: sh.draw_rect(pymupdf.Rect(*m))
    sh.finish(color=None,fill=BLUE,fill_opacity=0.35,width=0); sh.commit()
    sh=pg.new_shape()
    for g in [x for x in kb if x['page']==pno]: sh.draw_rect(pymupdf.Rect(*g['glass_pt']))
    sh.finish(color=RED,width=0.45,dashes='[1.5 0.8] 0'); sh.commit()
    for g in [x for x in kb if x['page']==pno]:
        label(pg,g['glass_pt'],f"{fr(g['w'])} x {fr(g['h'])}",3.6)
        r=pymupdf.Rect(*g['glass_pt']); pg.insert_text((r.x0+1.2,r.y0+3.6),g['id'],fontsize=2.4,color=(0.35,0.35,0.35),fontname='helv')
    legend(pg,[f'AF MARKUP 12/11/26 - {sheet}: Kawneer Clearwall SBI frame drawn on A-drawing (blue = 2-1/2" members), red dashed = GLASS SIZE (W x H, in)',
               'Glass per Kawneer ADMD100EN p.10 (EC 97911-311): head/sill/jamb glass edge 1-9/16" in from frame outside face (2-1/2" frame + 5/16");',
               'intermediate vertical/horizontal: 5/8" joint on member c/l -> glass edge 5/16" from c/l. Frame outside face = A-drawing frame line (no shim deduction).',
               'Pre-shop-drawing estimate for pricing only - verify with shop drawings / field dims.'])
# ---------- 167th (SSTL T-mullion)  3/4"=1'-0" -> 4.5 pt/in
P=4.5
show={24:['533N','534N'],25:['533E','533S'],43:['534P'],44:['533P']}
names={24:'167-A-201',25:'167-A-202 (typ. E/W/S, EL-533 & EL-534)',43:'167-A-415',44:'167-A-416'}
for pno in (24,25,43,44):
    # 167 sheets share ~49 MB of unused resources per page -> place the sheet as a 250 dpi grey image
    src=S7[pno-1]; pix=src.get_pixmap(dpi=250,colorspace=pymupdf.csGRAY)
    pg=out.new_page(width=src.rect.width,height=src.rect.height); pg.insert_image(pg.rect,stream=pix.tobytes('png'))
    G=[g for g in s7 if g['page']==pno and g['floor'] in show[pno] and g['id'] not in drop]
    sh=pg.new_shape(); mem=set()
    for g in G:
        x0,y0,x1,y1=g['glass_pt']
        for side,v,sg in (('x0',x0,-1),('x1',x1,1),('y0',y0,-1),('y1',y1,1)):
            cl=v+sg*0.6*P
            if side in('x0','x1'): mem.add((round(cl-1.75*P,1),round(y0,1),round(cl+1.75*P,1),round(y1,1),'v',round(cl,1)))
            else: mem.add((round(x0,1),round(cl-1.75*P,1),round(x1,1),round(cl+1.75*P,1),'h',round(cl,1)))
    for m in mem: sh.draw_rect(pymupdf.Rect(*m[:4]))
    sh.finish(color=None,fill=BLUE,fill_opacity=0.22,width=0); sh.commit()
    sh=pg.new_shape()
    for m in mem:
        r=pymupdf.Rect(*m[:4])
        if m[4]=='v': sh.draw_rect(pymupdf.Rect(m[5]-0.25*P,r.y0,m[5]+0.25*P,r.y1))
        else: sh.draw_rect(pymupdf.Rect(r.x0,m[5]-0.25*P,r.x1,m[5]+0.25*P))
    sh.finish(color=None,fill=BLUE,fill_opacity=0.8,width=0); sh.commit()
    sh=pg.new_shape()
    for g in G: sh.draw_rect(pymupdf.Rect(*g['glass_pt']))
    sh.finish(color=RED,width=0.6,dashes='[3 1.5] 0'); sh.commit()
    for g in G:
        label(pg,g['glass_pt'],f"{fr(g['w'])} x {fr(g['h'])}",6.5)
        r=pymupdf.Rect(*g['glass_pt']); pg.insert_text((r.x0+2,r.y0+6),g['id'],fontsize=4.2,color=(0.35,0.35,0.35),fontname='helv')
    legend(pg,[f'AF MARKUP 12/11/26 - {names[pno]}: 1/2" SSTL T-mullion drawn on A-drawing, red dashed = GLASS SIZE (W x H, in)',
               '167-A-501 det 2 / 167-A-502 det 7: 1/2" T stem through the glass joint + 1/4" black sealant each side -> glass edge 0.60" from stem c/l (1-3/16" joint).',
               'Light blue = 3-1/2" T flange behind glass (structural silicone), dark blue = 1/2" stem. Same rule at corners (4-1/2" SSTL corner, 1/4" sealant), head and sill.',
               'Pre-shop-drawing estimate for pricing only - verify with shop drawings / field dims.'])
out.save(os.environ.get('P7_MARKUP','P7_Glass_Size_Markup.pdf'),garbage=3,deflate=True)
print(len(out))
