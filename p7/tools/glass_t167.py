"""167th St T-mullion glass sizes from the A-drawing member lines (167-A-201/202, A-415/416; 3/4"=1'-0").
167-A-501 det 2 / A-502 det 7 (vector, 3"=1'-0"): 1/2" SSTL T stem runs through the glass joint flush with the
glass face; 1/4" black sealant each side -> glass edge = stem c/l +/- 0.50" (joint 1").
Elevations draw the stem as a double line 2.25 pt (=1/2") apart -> c/l = mid of the pair."""
import pymupdf, json, os
P=54.0/12   # pt per inch
E=0.50      # glass edge from stem c/l (in): 1/2" stem + 1/4" sealant (Ethan 12-11)
PAGE={'533N':24,'534N':24,'533E':25,'533W':25,'533S':25,'534E':25,'534W':25,'534S':25,'533P':44,'534P':43}
def lines(page):
    H=[];V=[]
    for dr in page.get_drawings():
        if dr['type'] not in('s','fs'): continue
        for it in dr['items']:
            pts=[]
            if it[0]=='l': pts=[(it[1],it[2])]
            elif it[0] in('re','qu'):
                r=pymupdf.Rect(it[1]) if it[0]=='re' else it[1].rect
                pts=[(r.tl,r.tr),(r.bl,r.br),(r.tl,r.bl),(r.tr,r.br)]
            for a,b in pts:
                if abs(a.y-b.y)<.1 and abs(a.x-b.x)>8: H.append((min(a.x,b.x),max(a.x,b.x),(a.y+b.y)/2))
                if abs(a.x-b.x)<.1 and abs(a.y-b.y)>8: V.append((min(a.y,b.y),max(a.y,b.y),(a.x+b.x)/2))
    return H,V
def edge(v,lo,hi,L,sgn):
    """v: drawn DLO edge; L: parallel lines (lo,hi,pos); sgn +1 for x0/y0 (member is before v)."""
    span=hi-lo
    near=sorted({round(pos,2) for a,b,pos in L if min(b,hi)-max(a,lo)>0.5*span and -4.0<=(v-pos)*sgn<=5.0})
    pair=[(p,q) for p in near for q in near if 2.0<q-p<2.6]
    if pair:
        # the pair closest to v
        p,q=min(pair,key=lambda t:abs((t[0]+t[1])/2-v)); return (p+q)/2+sgn*E*P,'T'
    # member hidden locally (e.g. behind the canopy): take the same member from the adjacent bay
    near2=sorted({round(pos,2) for a,b,pos in L if min(b,hi+150)-max(a,lo-150)>0 and -4.0<=(v-pos)*sgn<=5.0})
    pair=[(p,q) for p in near2 for q in near2 if 2.0<q-p<2.6]
    if pair:
        p,q=min(pair,key=lambda t:abs((t[0]+t[1])/2-v)); return (p+q)/2+sgn*E*P,'t'
    if near:
        p=min(near,key=lambda x:abs(x-v)); return p+sgn*0.5*P,'?'
    return v,'?'
def calc(doc,data):
    fl={f['key']:f for f in data['floors']}; cache={}; out=[]
    for u in data['pieces']:
        if u['kind']!='glass' or u['zone'] not in('EL-533','EL-534'): continue
        g=u['geo'][0]; f=fl[g['f']]; c=f['clip']
        x0=c[0]+g['x']/100*(c[2]-c[0]); y0=c[1]+g['y']/100*(c[3]-c[1])
        x1=x0+g['w']/100*(c[2]-c[0]); y1=y0+g['h']/100*(c[3]-c[1])
        pg=PAGE[g['f']]
        if pg not in cache: cache[pg]=lines(doc[pg-1])
        H,V=cache[pg]
        ex0,k0=edge(x0,y0,y1,V,+1); ex1,k1=edge(x1,y0,y1,V,-1)
        ey0,k2=edge(y0,x0,x1,H,+1); ey1,k3=edge(y1,x0,x1,H,-1)
        out.append(dict(id=u['key'],sub=u['sub'],floor=g['f'],page=pg,dlo=[round(v,2) for v in (x0,y0,x1,y1)],
             glass_pt=[round(v,2) for v in (ex0,ey0,ex1,ey1)],kinds=k0+k1+k2+k3,
             dlo_w=round((x1-x0)/P,1),dlo_h=round((y1-y0)/P,1),w=round((ex1-ex0)/P,3),h=round((ey1-ey0)/P,3)))
    return out
if __name__=='__main__':
    doc=pymupdf.open(os.environ.get('P7_S167_PDF','S167.pdf'))
    data=json.load(open(os.environ.get('P7_DATA','p7v2/p7data.json')))
    R=calc(doc,data); json.dump(R,open('s167_t.json','w'),indent=0)
    for r in R: print(r['id'],r['sub'],r['kinds'],r['dlo_w'],r['dlo_h'],'->',r['w'],r['h'])
