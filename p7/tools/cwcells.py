import pymupdf
def rects(page):
    """stroked rectangles (re or axis-aligned qu) -> list of (Rect, width)"""
    out=[]
    for dr in page.get_drawings():
        if dr['type'] not in ('s','fs'): continue
        w=round(dr.get('width') or 0,2)
        for it in dr['items']:
            if it[0]=='re': r=pymupdf.Rect(it[1])
            elif it[0]=='qu': r=it[1].rect
            else: continue
            if r.width>3 and r.height>3: out.append((r,w))
    return out
