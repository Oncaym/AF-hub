"""Clearwall SBI glass sizes from the A-drawing frame grid (KGS-A-421 / A-424).
Kawneer ADMD100EN p.10 (EC 97911-311), measured from the vector details at 1"=18pt:
  perimeter (head/sill/jamb): frame 2-1/2" ; glass edge 1-9/16" in from frame outside face
  intermediate vertical/horizontal: 5/8" joint on the c/l ; glass edge 5/16" from c/l
"""
import pymupdf, os, sys, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cwcells import rects
S=18.0; PT=S/12          # pt per inch at 1/4"=1'-0"
PER=1.5625; INT=0.3125   # inches
def smallest(cands,pt):
    c=[r for r in cands if r.contains(pt)]
    return min(c,key=lambda r:r.width*r.height) if c else None
def calc(page, pieces):
    RS=rects(page)
    cells=[r for r,w in RS if w<=0.6]; frames=[r for r,w in RS if abs(w-1.08)<0.05]
    out=[]
    for p in pieces:
        if p['kind']!='glass': continue
        r=p['r']; c=pymupdf.Point((r.x0+r.x1)/2,(r.y0+r.y1)/2)
        cell=smallest([q for q in cells if q.width<400],c) or r
        fr=smallest([q for q in frames if q.contains(cell) or q.intersects(cell)],c)
        edges={}; kinds={}
        for side in ('x0','x1','y0','y1'):
            v=getattr(cell,side); fv=getattr(fr,side) if fr else None
            sgn=1 if side in('x0','y0') else -1   # inward direction
            if fv is not None and abs(v-fv)<2.6:
                edges[side]=fv+sgn*PER*PT; kinds[side]='P'
                continue
            # neighbour cell across the joint
            nb=None
            for q in cells:
                if q is cell: continue
                if side=='x0' and 0<cell.x0-q.x1<3.5 and min(q.y1,cell.y1)-max(q.y0,cell.y0)>3: nb=q.x1
                if side=='x1' and 0<q.x0-cell.x1<3.5 and min(q.y1,cell.y1)-max(q.y0,cell.y0)>3: nb=q.x0
                if side=='y0' and 0<cell.y0-q.y1<3.5 and min(q.x1,cell.x1)-max(q.x0,cell.x0)>3: nb=q.y1
                if side=='y1' and 0<q.y0-cell.y1<3.5 and min(q.x1,cell.x1)-max(q.x0,cell.x0)>3: nb=q.y0
                if nb is not None: break
            cl=(v+nb)/2 if nb is not None else v-sgn*0.45
            edges[side]=cl+sgn*INT*PT; kinds[side]='I' if nb is not None else 'I?'
        W=(edges['x1']-edges['x0'])/PT; H=(edges['y1']-edges['y0'])/PT
        out.append(dict(id=p['id'],sub=p.get('sub'),cell=[round(v,2) for v in cell],frame=[round(v,2) for v in fr] if fr else None,
                        glass_pt=[round(edges[k],2) for k in ('x0','y0','x1','y1')],kinds=''.join(kinds[k][0] for k in('x0','x1','y0','y1')),
                        flags=[k for k in kinds if kinds[k]=='I?'],
                        dlo_w=round(cell.width/PT,2),dlo_h=round(cell.height/PT,2),w=round(W,3),h=round(H,3)))
    return out
if __name__=='__main__':
    from gen_kb import pieces_for
    d=pymupdf.open(os.environ.get('P7_KB_PDF','KB.pdf')); ALL=[]
    for el,pg in (('535',56),('536',59)):
        page=d[pg-1]
        for side in 'ESWN':
            for g in calc(page,pieces_for(page,el,side)): g['el']=el; g['side']=side; g['page']=pg; ALL.append(g)
    json.dump(ALL,open('kb_cw.json','w'),indent=0)
    for g in ALL: print(g['id'],g['sub'],g['kinds'],g['flags'] or '', g['dlo_w'],g['dlo_h'],'->',g['w'],g['h'])
