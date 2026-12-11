"""P7 glass additions (Ethan 12-11), applied after the main generator:
  1. Glass canopies: one outline piece per canopy -> 6 lites (faceted arc, EQ widths).
     167th: 167-A-505 canopy plan, 9'-1 1/2" wide, 6 EQ lites, 5'-0" deep at centre,
            ~4'-2" at the ends -> lite depths 56/59/60/60/59/56 in (rect. glass size).
     KB:    KGS-A-426 front elevation, 8'-8" + 2 x 6 9/16" = ~117" wide, 6 lites (5 fins);
            KB depth not dimensioned -> same depths as 167th (ASSUMED). Tag GL-3 per spec 08 81 00 (Ethan 12-11; A-426 says GL-1).
     Keys: the old ...-GC1 stays lite 1 (keeps any progress); GC2..GC6 are new.
  2. GL-05 control-area railing runs at 167th St (not on the elevator elevations):
     167-A-402 elev. 1 (SB unpaid section): run 04 = 4 panels (05 / 07 are existing, grey)
     167-A-403 elev. 2 (NB platform):       runs 04 / 07 = 4 + 3 panels
     Panels 2'-5" o.c. (167-A-511). Glass size ESTIMATED 28" x 53" (A-511: 4'-10" rail,
     4" base). Two new sheets C167S / C167N in group CL167 (zone '167 Control Line').
"""
import fitz

CAN = {
    '167': dict(width=109.5, depths=[56, 59, 60, 60, 59, 56], sub='GL-03',
                src="167-A-505 canopy plan: 9'-1 1/2\" wide, 6 EQ lites, 5'-0\" deep at centre"),
    'KB': dict(width=117.1, depths=[56, 59, 60, 60, 59, 56], sub='GL-3',
               src="KGS-A-426: ~9'-9\" wide (8'-8\" + 2 x 6 9/16\"), 6 lites; depth assumed = 167th; GL-3 per spec 08 81 00 (Ethan 12-11, A-426 says GL-1)"),
}

# control line: (floor key, name, page, clip (pt), sheet, runs)
# runs: (run id, post x positions (pt), y top, y bottom)
CL_FLOORS = [
    ('C167S', {'en': 'Control line · Southbound (A-402)', 'zh': '控制区栏板 · 南行 (A-402)'}, 30,
     (230, 170, 1930, 520), '167-A-402',
     [('S04', [285.0, 350.5, 416.5, 482.0, 548.0], 332.0, 459.0)]),
     # S05 (3) / S07 (4) on A-402 are drawn light grey = existing railing, and 167-A-116 shows
     # them as existing -> not ours (Ethan 12-11). New SB railing = run 04 only (10'-3" by EL534).
    ('C167N', {'en': 'Control line · Northbound (A-403)', 'zh': '控制区栏板 · 北行 (A-403)'}, 31,
     (150, 720, 1950, 1110), '167-A-403',
     [('N04', [591.0, 656.5, 722.0, 788.0, 853.5], 931.0, 1057.0),
      ('N07', [1430.0, 1492.5, 1558.0, 1624.0], 931.0, 1057.0)]),
]
CL_W, CL_H = 28.0, 53.0
CL_SHORT = {'C167S': {'en': 'Southbound', 'zh': '南行'}, 'C167N': {'en': 'Northbound', 'zh': '北行'}}


def split_canopies(PIECES):
    out = []
    for p in PIECES:
        if p['kind'] != 'canopy' or not p['key'].endswith('-GC1'):
            out.append(p); continue
        st = 'KB' if p['zone'] in ('EL-535', 'EL-536') else '167'
        c = CAN[st]; n = len(c['depths']); lw = round(c['width'] / n, 1)
        g0 = p['geo'][0]
        base = p['key'][:-1]                       # '...-GC'
        for j, dpt in enumerate(c['depths'], 1):
            sf = round(lw * dpt / 144, 1)
            g = dict(g0); g['x'] = round(g0['x'] + g0['w'] * (j - 1) / n, 3); g['w'] = round(g0['w'] / n, 3)
            q = dict(p); q['key'] = q['id'] = f'{base}{j}'; q['sub'] = c['sub']; q['w'] = lw; q['h'] = float(dpt); q['sf'] = sf
            q['geo'] = [g]
            q['note'] = f"Glass canopy lite {j}/{n} · {c['sub']} · {lw}\" x {dpt}\" · {sf} sf · {c['src']}"
            out.append(q)
    return out


def control_line(PIECES, add_floor, S7, norm, R):
    for fk, nm, pg, clip, sheet, runs in CL_FLOORS:
        cl = R(*clip)
        add_floor(fk, nm, S7, pg, cl, sheet, dpi=150)
        for rid, xs, yt, yb in runs:
            for i in range(len(xs) - 1):
                key = f'CL{rid}-{i + 1}'
                sf = round(CL_W * CL_H / 144, 1)
                PIECES.append(dict(key=key, id=key, type='Glass', kind='glass', zone='167 Control Line', level=fk,
                                   status='pending', date='', louver='na', sub='GL-05', w=CL_W, h=CL_H, sf=sf,
                                   frame=f'CL{rid}', geo=[dict(f=fk, **norm(cl, R(xs[i] + 2, yt, xs[i + 1] - 2, yb)))],
                                   note=f'GL-05 · control-line railing run {rid} panel {i + 1} · est. {CL_W}" x {CL_H}" · {sf} sf · {sheet}, panels 2\'-5" o.c. (167-A-511)'))
    return PIECES


# ---- 12-11 (Ethan): "那两块不用算" -> the GL-05 lites beside the elevators on the platform
# (167-A-415 / A-416, 534P-3-G1 / 533P-3-G1) are not ours. Their frame outline goes too.
DROP = {'533P-3-G1', '534P-3-G1', '533P-3', '534P-3'}
def drop_side_lites(PIECES):
    PIECES[:] = [u for u in PIECES if u['key'] not in DROP]


# ---- 12-11 (Ethan): glass size = frame drawn on the A-drawing + system bite (for pricing,
# before shop drawings). Sizes come from glass_cw.py (KB, Kawneer Clearwall SBI) -> kb_cw.json
# and glass_t167.py (167th, 1/2" SSTL T-mullion) -> s167_t.json; markup.py draws both on the
# sheets (P7_Glass_Size_Markup_121126.pdf). w / h / sf of each elevator lite = GLASS size.
import json as _json, os as _os
from fractions import Fraction as _F
def _fr(x):
    n = round(x * 16); w, r = divmod(n, 16)
    if r == 0: return f'{w}"'
    f = _F(r, 16); return f'{w}-{f.numerator}/{f.denominator}"'
def apply_glass_sizes(PIECES):
    here = _os.path.dirname(_os.path.abspath(__file__)); G = {}
    for fn, sysn in (('kb_cw.json', 'Clearwall SBI'), ('s167_t.json', 'SSTL T-mullion')):
        p = _os.path.join(here, fn)
        if _os.path.exists(p):
            for g in _json.load(open(p)): G[g['id']] = (g, sysn)
    n = 0
    for u in PIECES:
        if u['kind'] != 'glass' or u['key'] not in G: continue
        g, sysn = G[u['key']]
        W = round(g['w'] * 16) / 16; H = round(g['h'] * 16) / 16
        u['w'] = round(W, 2); u['h'] = round(H, 2); u['sf'] = round(W * H / 144, 1)
        u['note'] = f"{u.get('sub') or 'Glass'} · glass {_fr(W)} x {_fr(H)} ({sysn}, calc. from frame) · {u['sf']} sf"
        n += 1
    print('glass sizes applied', n)
