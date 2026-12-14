"""KB control-area elevations (Leo 12-14): R290B (EL-536 side, KGS-A-402 / A-203 / A-204) and
R290A (EL-535 side, KGS-A-404 / A-201 / A-202) shown under the EL-536 / EL-535 groups, coloured by
material like the plans (p7plan, no pieces), plus an sf table per control area (p7el).

  python ctrl_elev.py            (P7_KB_PDF = the Final-2 DU2C Arch set, 117 pp)
      -> ../img/e402.png ... + patches ../project-config.js (floors, p7nav, p7plan, p7el)
  gen_all.py / gen_config.py call hook() / the tables below, so a full regeneration keeps them.

Shapes are PDF points on the Final-2 sheets (2448 x 1584 pt), read off the vector drawing
(raster profiles at 4 px/pt). Scales: A-402 / A-404 1/4" = 18 pt/ft; A-201..A-204 3/16" = 13.5 pt/ft.
Kinds: wsf windscreen framing (Kawneer 1600) · wm wire mesh panel (top strip) · wp porcelain enamel
windscreen infill (A-402 note 9 / A-404 note 9) · pe porcelain enamel wall panels (A-402 note 13 /
A-404 note 14, 09 78 10) · emp exterior metal panel (keynote 10 'metal panel enclosure', wall type 1/1A)
· lv louver · rf standing-seam roof · fg fascia / gutter · co platform windscreen (existing / platform
change order) = NOT in contract, grey.
"""
import os, json, re, sys
PT_A4, PT_A2 = 18.0, 13.5
def R(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

ELEV = {  # fk: (page, clip, sheet, name, short, dpi, [(kind, pts), ...])
 'E402': (46, (280, 130, 1880, 1000), 'KGS-A-402',
   {'en': 'EL-536 Control Area R290B elevations (A-402)', 'zh': 'EL-536 控制区 R290B 立面 (A-402)'},
   {'en': 'Elev · Control Area', 'zh': '立面 · 控制区'}, 120, [
   # 1 South elevation (3'-4" + 3 x 10'-3 1/2")
   ('fg', R(477, 227, 1086, 237)),
   ('wsf', R(458, 306.5, 1076, 468.5)),
   ('wm', R(538.75, 310, 700, 332.5)), ('wm', R(723.75, 310, 884.75, 332.5)), ('wm', R(909, 310, 1070.25, 332.5)),
   ('wp', R(538.75, 336.25, 700, 464.5)), ('wp', R(723.75, 336.25, 884.75, 464.5)), ('wp', R(909, 336.25, 1070.25, 464.5)),
   ('wp', R(474, 336.25, 521, 464.5)),                      # 3'-4" end bay (2'-5 7/8" DLO), no mesh drawn
   # 3 North elevation (3 x 10'-3 1/2") + room wall beyond grid 5 (note 13)
   ('fg', R(438, 640, 1020, 654)),
   ('rf', [(1022, 644.2), (1088.5, 644.2), (1199.3, 702.9), (1132.8, 708.4)]),
   ('wsf', R(426, 732, 977, 894.5)),
   ('wm', R(429.75, 735.75, 591.5, 758.75)), ('wm', R(615.25, 735.75, 777, 758.75)), ('wm', R(800, 735.75, 967.25, 758.75)),
   ('wp', R(429.75, 762.25, 591.5, 890.25)), ('wp', R(615.25, 762.25, 777, 890.25)), ('wp', R(800, 762.25, 967.25, 890.25)),
   ('pe', R(980, 727, 1115, 898)),                          # approx. extent, grey background on the sheet
   # 2 West elevation (gable) and 4 East elevation (gable)
   ('rf', [(1420, 274), (1586, 220.8), (1752, 274), (1752, 280.5), (1586, 227.2), (1420, 280.5)]),
   ('fg', R(1408, 274, 1430, 298)), ('fg', R(1744, 276, 1764, 298)),
   ('rf', [(1400, 702.8), (1568, 648), (1734, 702.8), (1734, 707.5), (1568, 652.8), (1400, 707.5)]),
   ('fg', R(1386, 702, 1410, 724)), ('fg', R(1726, 704, 1746, 724)),
   ('lv', R(1727, 759, 1747, 787)),                         # LV-8 (Cleaner's 025 east wall) probable
 ]),
 'E203': (39, (1060, 360, 1960, 900), 'KGS-A-203',
   {'en': 'EL-536 Longitudinal west elevation (A-203)', 'zh': 'EL-536 西纵向立面 (A-203)'},
   {'en': 'Elev · West long. (A-203)', 'zh': '立面 · 西纵向 (A-203)'}, 150, [
   ('rf', [(1099, 551), (1276, 507.6), (1724, 507.6), (1866, 551)]),
   ('fg', R(1099, 547, 1866, 562)),
   ('wsf', R(1265, 562.75, 1745, 697)),
   ('wm', R(1283.5, 574, 1403.75, 594.75)), ('wm', R(1422.5, 574, 1542.75, 594.75)), ('wm', R(1561, 574, 1681.5, 594.75)),
   ('wp', R(1283.5, 594.75, 1403.75, 690.25)), ('wp', R(1422.5, 594.75, 1542.75, 690.25)), ('wp', R(1561, 594.75, 1681.5, 690.25)),
   ('wp', R(1699.5, 574, 1721, 690.25)),
 ]),
 'E204': (40, (330, 370, 1780, 800), 'KGS-A-204',
   {'en': 'EL-536 Transverse west elevation (A-204)', 'zh': 'EL-536 西横向立面 (A-204)'},
   {'en': 'Elev · West trans. (A-204)', 'zh': '立面 · 西横向 (A-204)'}, 150, [
   ('co', R(348, 582, 699, 697)), ('co', R(1352, 582, 1761, 697)),
   ('rf', [(703.5, 550), (827, 508.6), (1065, 507), (1065, 550)]),
   ('fg', R(703.5, 549.5, 1075, 561)),
   ('emp', R(701, 563.5, 937.5, 696)),
   ('lv', R(775.5, 574.8, 794.4, 589)), ('lv', R(844.4, 574.8, 862.8, 589)),
   ('wsf', R(942, 561, 1072.5, 696)),
   ('wm', R(952.4, 573.4, 983.4, 591.4)), ('wm', R(990.6, 573.4, 1027.5, 591.4)), ('wm', R(1040, 573.4, 1071.6, 591.4)),
   ('wp', R(952.4, 594, 1071.6, 692)),
 ]),
 'E404': (48, (270, 160, 1760, 1130), 'KGS-A-404',
   {'en': 'EL-535 Control Area R290A elevations (A-404)', 'zh': 'EL-535 控制区 R290A 立面 (A-404)'},
   {'en': 'Elev · Control Area', 'zh': '立面 · 控制区'}, 120, [
   # 2 North elevation: windscreen grid 23-26, rooms grid 20-23 (Refuse 023 W / EPR 022 W, door D06)
   ('fg', R(964, 347, 1428, 351.5)),
   ('wsf', R(1154, 349, 1425, 518)),
   ('wm', R(1164.75, 359.5, 1288.5, 380)), ('wm', R(1291.25, 359.5, 1415, 380)),
   ('wp', R(1164.75, 383.75, 1415, 514)),
   ('pe', R(946, 352, 1070.6, 518)), ('pe', R(1070.6, 352, 1128, 393.4)),
   # 4 South elevation: windscreen grid 26-23, rooms grid 23-20 (Cleaner's 021 E, door D05)
   ('fg', R(301, 812, 842, 821)),
   ('wsf', R(307.5, 839, 590.5, 1002)),
   ('wm', R(317.9, 843, 440.3, 863.5)), ('wm', R(444.6, 843, 567.3, 863.5)),
   ('wp', R(317.9, 867.5, 567.3, 997.5)),
   ('pe', R(594, 836, 607.6, 1000)), ('pe', R(607.6, 836, 661.6, 874.8)), ('pe', R(661.6, 836, 788, 1000)),
   # 1 East and 3 West elevations (gables)
   ('rf', [(300, 312), (472, 264), (654, 312), (654, 317), (472, 269), (300, 317)]),
   ('rf', [(1220, 826), (1404, 766), (1584, 826), (1584, 830), (1404, 770), (1220, 830)]),
   ('fg', R(1206, 826, 1226, 844)),
 ]),
 'E201': (37, (1100, 340, 1960, 900), 'KGS-A-201',
   {'en': 'EL-535 Longitudinal east elevation (A-201)', 'zh': 'EL-535 东纵向立面 (A-201)'},
   {'en': 'Elev · East long. (A-201)', 'zh': '立面 · 东纵向 (A-201)'}, 150, [
   ('rf', [(1148.7, 551.5), (1368, 509.6), (1628.5, 509.6), (1708, 551.5)]),
   ('fg', R(1148, 547.5, 1708, 561)),
   ('wsf', R(1342, 561, 1548, 691.75)),
   ('wm', R(1350.5, 569.25, 1441.5, 583.75)), ('wm', R(1443.75, 569.25, 1536.5, 583.75)),
   ('wp', R(1350.5, 583.75, 1441.5, 688.25)), ('wp', R(1443.75, 583.75, 1536.5, 688.25)),
   ('emp', R(1550, 561, 1706, 695)),
   ('lv', R(1597, 574.4, 1623, 588.1)), ('lv', R(1680, 574.4, 1698.5, 588.1)),
 ]),
 'E202': (38, (400, 360, 1780, 800), 'KGS-A-202',
   {'en': 'EL-535 Transverse east elevation (A-202)', 'zh': 'EL-535 东横向立面 (A-202)'},
   {'en': 'Elev · East trans. (A-202)', 'zh': '立面 · 东横向 (A-202)'}, 150, [
   ('co', R(438, 585, 836, 697)), ('co', R(1338, 585, 1752, 697)),
   ('rf', [(838, 560), (930, 504.5), (982, 504.5), (982, 556)]),
   ('rf', [(1112.5, 503), (1231.75, 503), (1333, 554), (1112.5, 554)]),
   ('fg', R(833.5, 556, 948, 563)), ('fg', R(1222.75, 554, 1333, 561)),
   ('emp', R(840, 563, 946, 698)), ('emp', R(1225, 562, 1333, 698)),
   ('lv', R(852.4, 575.4, 870.9, 589)), ('lv', R(1232.6, 575.4, 1250.6, 589)),
 ]),
}
GROUP = {'EL536': ['E402', 'E203', 'E204'], 'EL535': ['E404', 'E201', 'E202']}
CA_OF = {'E402': '290B', 'E203': '290B', 'E204': '290B', 'E404': '290A', 'E201': '290A', 'E202': '290A'}

# ------------------------------------------------------------------ sf by material per control area
def ft(pt, s=PT_A4): return pt / s
def r1(x): return round(x + 1e-9, 1)
MESH_B = dict(  # A-402: strip = between the head and the horizontal under the mesh; bays = DLO between mullions
  S=dict(bays=[161.25, 161.0, 161.25], h=310.0 - 332.5),
  N=dict(bays=[161.75, 161.75, 167.25], h=735.75 - 758.75))
MESH_A = dict(  # A-404
  N=dict(bays=[123.75, 123.75], h=359.5 - 380.0),
  S=dict(bays=[122.4, 122.7], h=843.0 - 863.5))
def mesh(d): return sum(ft(b) for b in d['bays']) * ft(-d['h'])
# porcelain infill = (bay DLO - 2 mullions 2-1/2") x (sill .. horizontal under the mesh, less 2 horizontals)
def porc_b(bays, h_pt): return sum((ft(b) - 2 * 2.5 / 12) * ft(h_pt) for b in bays)
WP_B_S = porc_b(MESH_B['S']['bays'], (464.5 - 336.25) - 7.5) + 2.49 * ft((464.5 - 336.25) - 7.5)   # + 3'-4" bay, DLO 2'-5 7/8"
WP_B_N = porc_b(MESH_B['N']['bays'], (890.25 - 762.25) - 8.0)
WP_A_N = ft(250.25 - 2.75 - 15.0) * ft((514 - 383.75) - 11.0)      # 2 bays: centre mullion + 4 verticals
WP_A_S = ft(249.4 - 4.3 - 15.0) * ft((997.5 - 867.5) - 8.5)
MP_B = [('EPR 024 N', (1494.0 - 1425.0) / 9), ("Cleaner's 025 N", (1565.0 - 1494.0) / 9), ("Cleaner's 025 E", (1164.5 - 1086.5) / 9)]
MP_A = [("Cleaner's 021 W", (440.5 - 335.0) / 9), ("Cleaner's 021 S", (791.0 - 715.0) / 9),
        ('Refuse 023 / EPR 022 E', (440.5 - 335.0) / 9), ('EPR 022 S', (1034.5 - 958.0) / 9)]
def row(k, en, zh, sf, ref, sub=()):
    return dict(k=k, en=en, zh=zh, sf=r1(sf), ref=ref, sub=[dict(en=a, zh=b, sf=r1(c), ref=d) for a, b, c, d in sub])
m = {s: mesh(MESH_B[s]) for s in 'SN'}; ma = {s: mesh(MESH_A[s]) for s in 'NS'}
CA = {
 '290B': dict(title={'en': 'Control Area R290B (EL-536)', 'zh': '控制区 R290B（EL-536）'}, rows=[
   row('wsf', 'Windscreen (Kawneer 1600, gross)', 'Windscreen（Kawneer 1600，毛面积）', 325.0 + 293.4 + 84.0,
       "= p7ws · height 9'-6\" (A-402 elev. 3)", [
       ('South wall', '南墙', 325.0, "A-402 elev. 1 · 3'-4\" + 3 × 10'-3½\" × 9'-6\" · dimension strings"),
       ('North wall', '北墙', 293.4, "A-402 elev. 3 · 3 × 10'-3½\" × 9'-6\" · dimension strings"),
       ('2 tie-ins to existing', '接现有 2 段', 84.0, "A-139 scaled 1/8\" (8.84') · not on an elevation")]),
   row('wm', 'Wire mesh (top strip only)', '钢丝网（只有顶部一条）', m['S'] + m['N'],
       'scaled 1/4" off the vector drawing: strip between head and horizontal × bay DLO', [
       ('South · 3 bays', '南 · 3 跨', m['S'], "A-402 elev. 1 · (8.96'+8.94'+8.96') × 1.25' · scaled (3'-4\" bay: no mesh drawn)"),
       ('North · 3 bays', '北 · 3 跨', m['N'], "A-402 elev. 3 · (8.99'+8.99'+9.29') × 1.28' · scaled"),
       ('(tie-ins, if meshed)', '（接现有段如有网）', 8.84 * 1.25, "not on A-402; A-204 shows a meshed strip · NOT in total")]),
   row('wp', 'Porcelain enamel infill (windscreen, note 9)', '搪瓷板（windscreen 内，note 9）', WP_B_S + WP_B_N,
       'scaled: (bay DLO − 2 mullions) × (sill to mesh horizontal − 2 horizontals)', [
       ('South · 3 bays + 3\'-4" bay', '南 · 3 跨 + 3\'-4" 跨', WP_B_S, "A-402 elev. 1 · 6.71' high · scaled"),
       ('North · 3 bays', '北 · 3 跨', WP_B_N, "A-402 elev. 3 · 6.67' high · scaled")]),
   row('pe', 'Porcelain enamel wall panels (09 78 10)', '搪瓷墙板（09 78 10）', 93.1 + 38.3 + 44.1,
       "= pieces PE-02..04 · A-407/410 lengths × 9'-6\"", []),
   row('emp', 'Exterior metal panel (wall type 1/1A)', '外墙金属板（1/1A 墙）', sum(l for _, l in MP_B) * 9.5,
       "A-139 lengths scaled 1/8\" × 9'-6\" assumed", [(a, a, l * 9.5, "%.1f' × 9'-6\"" % l) for a, l in MP_B]),
   row('lv', 'Louvers LV-6..9 (16" × 12")', '百叶 LV-6..9（16" × 12"）', 4 * 16 * 12 / 144, '= pieces · KGS-A-604 schedule', []),
   row('rf', 'Standing-seam roof', '直立锁边屋面', 964, '= roof piece R-KBW-CA (A-150 plan area)', []),
 ]),
 '290A': dict(title={'en': 'Control Area R290A (EL-535)', 'zh': '控制区 R290A（EL-535）'}, rows=[
   row('wsf', 'Windscreen (Kawneer 1600, gross)', 'Windscreen（Kawneer 1600，毛面积）', 147.6 * 2,
       "= p7ws · height 9'-6\" (A-404 elev. 4)", [
       ('North wall', '北墙', 147.6, "A-404 elev. 2 · grid 23–26 15.54' × 9'-6\" · scaled (no dimension string)"),
       ('South wall', '南墙', 147.6, "A-404 elev. 4 · grid 26–23 15.54' × 9'-6\" · scaled")]),
   row('wm', 'Wire mesh (top strip only)', '钢丝网（只有顶部一条）', ma['N'] + ma['S'],
       'scaled 1/4": strip × bay DLO (no mesh callout on A-404; strip drawn like A-402 "stainless steel mesh")', [
       ('North · 2 bays', '北 · 2 跨', ma['N'], "A-404 elev. 2 · 2 × 6.88' × 1.14' · scaled"),
       ('South · 2 bays', '南 · 2 跨', ma['S'], "A-404 elev. 4 · 2 × 6.81' × 1.14' · scaled")]),
   row('wp', 'Porcelain enamel infill (windscreen, note 9)', '搪瓷板（windscreen 内，note 9）', WP_A_N + WP_A_S,
       'scaled: (DLO − mullions) × (sill to mesh horizontal − 2 horizontals)', [
       ('North', '北', WP_A_N, "A-404 elev. 2 · 12.92' × 6.63' · scaled"),
       ('South', '南', WP_A_S, "A-404 elev. 4 · 12.78' × 6.75' · scaled")]),
   row('pe', 'Porcelain enamel wall panels (09 78 10)', '搪瓷墙板（09 78 10）', 83.9 + 82.4 + 27.9 + 54.3 + 15.6,
       "= pieces PE-05..09 · A-408/409 lengths × 9'-6\"", []),
   row('emp', 'Exterior metal panel (wall type 1/1A)', '外墙金属板（1/1A 墙）', sum(l for _, l in MP_A) * 9.5,
       "A-140 lengths scaled 1/8\" × 9'-6\" assumed", [(a, a, l * 9.5, "%.1f' × 9'-6\"" % l) for a, l in MP_A]),
   row('lv', 'Louvers LV-10..14 (16" × 12")', '百叶 LV-10..14（16" × 12"）', 5 * 16 * 12 / 144, '= pieces · KGS-A-604 schedule', []),
   row('rf', 'Standing-seam roof', '直立锁边屋面', 760, '= roof piece R-KBE-HH (A-151 plan area)', []),
 ]),
}
MESH_TOTAL = r1(sum(m.values()) + sum(ma.values()))
NOTE = {'en': "Mesh both areas ≈ %s sf (proposal 125 sf). A-545 det. 3/4 draw the strip ≈1'-8\" → ≈139 sf. Grey = platform windscreen (existing / CO), not in contract." % MESH_TOTAL,
        'zh': "两个控制区钢丝网合计 ≈ %s sf（proposal 125 sf）。A-545 详图 3/4 网条约 1'-8\" 高 → ≈139 sf。灰色 = 站台 windscreen（现有 / CO），不在合同内。" % MESH_TOTAL}

def el_table():
    return {fk: dict(ca=CA_OF[fk], src=v[2], **CA[CA_OF[fk]], note=NOTE) for fk, v in ELEV.items()}

def norm_shapes(fk):
    pg, clip, sheet, nm, sh, dpi, shapes = ELEV[fk]
    x0, y0, x1, y1 = clip; W, H = x1 - x0, y1 - y0
    return [dict(k=k, pts=[[round((x - x0) / W * 100, 3), round((y - y0) / H * 100, 3)] for x, y in pts], open=False) for k, pts in shapes]

def hook(KB, add_floor, PLAN, R_):
    """gen_all.py: render the sheets through its add_floor and add the shapes to PLAN."""
    for fk, (pg, clip, sheet, nm, sh, dpi, shapes) in ELEV.items():
        add_floor(fk, nm, KB, pg, R_(*clip), sheet, dpi=dpi)
        PLAN[fk] = norm_shapes(fk)
    return el_table()

# ------------------------------------------------------------------ standalone: images + patch project-config.js
if __name__ == '__main__':
    import pymupdf
    from PIL import Image, ImageOps
    pymupdf.TOOLS.mupdf_display_errors(False)
    here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(here)
    KB = pymupdf.open(os.environ.get('P7_KB_PDF', 'KB.pdf'))
    floors = {}
    for fk, (pg, clip, sheet, nm, sh, dpi, shapes) in ELEV.items():
        pix = KB[pg - 1].get_pixmap(dpi=dpi, clip=pymupdf.Rect(*clip))
        fn = fk.lower()
        pix.save(f'{repo}/img/{fn}.png')
        im = Image.open(f'{repo}/img/{fn}.png').convert('RGB')
        im.save(f'{repo}/img/{fn}.png', optimize=True)
        ImageOps.invert(im).save(f'{repo}/img/{fn}-white.png', optimize=True)
        floors[fk] = dict(key=fk, name=nm, short=sh, img=f'img/{fn}.png', imgDark=f'img/{fn}-white.png', sheet=sheet, size=[pix.width, pix.height])
        print(fk, pix.width, pix.height)
    cfg = f'{repo}/project-config.js'
    L = open(cfg, encoding='utf-8').read().split('\n')
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    L = [l for l in L if not any(l.startswith('    {"key":"%s"' % k) for k in ELEV)]
    for grp_last, keys in (('P140', GROUP['EL535']), ('P139', GROUP['EL536'])):
        i = next(i for i, l in enumerate(L) if l.startswith('    {"key":"%s"' % grp_last))
        for j, k in enumerate(keys): L.insert(i + 1 + j, '    ' + J(floors[k]) + ',')
    def patch(prefix, fn):
        i = next(i for i, l in enumerate(L) if l.startswith(prefix))
        body = L[i][len(prefix):].rstrip()
        assert body.endswith(','); L[i] = prefix + J(fn(json.loads(body[:-1]))) + ','
    def nav(n):
        for st in n['stations']:
            for g in st['groups']:
                if g['id'] in GROUP: g['floors'] = [f for f in g['floors'] if f not in ELEV] + GROUP[g['id']]
        return n
    patch('  p7nav: ', nav)
    patch('  p7plan: ', lambda p: {**{k: v for k, v in p.items() if k not in ELEV}, **{k: norm_shapes(k) for k in ELEV}})
    L = [l for l in L if not l.startswith('  p7el: ') and not l.startswith('  /* control-area elevations: sf by material')]
    i = next(i for i, l in enumerate(L) if l.startswith('  p7ws: '))
    L[i + 1:i + 1] = ['  /* control-area elevations: sf by material per control area (tools/ctrl_elev.py) */',
                      '  p7el: ' + J(el_table()) + ',']
    open(cfg, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print('mesh total', MESH_TOTAL)
    for c, v in CA.items():
        print(c, [(r['k'], r['sf']) for r in v['rows']])
