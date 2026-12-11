"""12-11 (Ethan): lites in one frame row are drawn the same width / symmetric.
Per (frame, row): spread < 2" -> all equal (mean, total kept); else mirror pairs averaged.
Rewrites w / glass_pt in kb_cw.json and s167_t.json (P = pt per inch)."""
import json, sys, collections
def eq(fn, P):
    G=json.load(open(fn)); rows=collections.defaultdict(list)
    for g in G: rows[(g['id'].rsplit('-',1)[0], round(g['glass_pt'][1]/2))].append(g)
    for L in rows.values():
        L.sort(key=lambda g:g['glass_pt'][0]); n=len(L)
        if n<2: continue
        w=[g['w'] for g in L]
        if max(w)-min(w)<2.0: nw=[sum(w)/n]*n
        else: nw=[(w[i]+w[n-1-i])/2 for i in range(n)]
        x=L[0]['glass_pt'][0]
        for i,g in enumerate(L):
            gap=(L[i+1]['glass_pt'][0]-g['glass_pt'][2]) if i<n-1 else 0
            g['w']=round(nw[i],4); g['glass_pt'][0]=round(x,2); g['glass_pt'][2]=round(x+nw[i]*P,2); x=g['glass_pt'][2]+gap
    # front side lites left / right of the door (separate frames) mirror each other
    by={g['id']:g for g in G}
    for a,b in (('533N-2-G1','533N-3-G1'),('534N-2-G1','534N-3-G1')):
        if a in by and b in by:
            m=(by[a]['w']+by[b]['w'])/2
            for k in (a,b): g=by[k]; c=(g['glass_pt'][0]+g['glass_pt'][2])/2; g['w']=round(m,4); g['glass_pt'][0]=round(c-m*P/2,2); g['glass_pt'][2]=round(c+m*P/2,2)
    json.dump(G,open(fn,'w'),indent=0)
if __name__=='__main__':
    eq('kb_cw.json',1.5); eq('s167_t.json',4.5); print('equalized')
