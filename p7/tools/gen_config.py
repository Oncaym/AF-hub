import json, os, shutil
SRC=os.environ.get('P7_OUT','p7v2')          # what gen_all.py wrote
OUT=os.environ.get('P7_REPO','..')           # the p7/ tracker folder
os.makedirs(OUT+'/img',exist_ok=True)
d=json.load(open(SRC+'/p7data.json'))
F={f['key']:f for f in d['floors']}
SIDE={'E':('East','东立面'),'S':('South','南立面'),'W':('West','西立面'),'N':('North','北立面'),'P':('Platform','站台层')}
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ctrl_elev
def short(k):
    if k in ctrl_elev.ELEV: return ctrl_elev.ELEV[k][4]
    if k[:3].isdigit() and k[3:] in SIDE: return {'en':SIDE[k[3:]][0],'zh':SIDE[k[3:]][1]}
    return {'KBRE':{'en':'East roofs (A-151)','zh':'东侧屋面 (A-151)'},'KBRW':{'en':'West roofs (A-150)','zh':'西侧屋面 (A-150)'},
            'R533':{'en':'EL-533 roof','zh':'EL-533 屋面'},'R534':{'en':'EL-534 roof','zh':'EL-534 屋面'},
            'KBKEY':{'en':'Key plan','zh':'总平面'},'167KEY':{'en':'Key plan','zh':'总平面'},
            'P134':{'en':'Plan · Mezzanine','zh':'平面 · 夹层'},'P139':{'en':'Plan · Control Area','zh':'平面 · 控制区'},
            'P135':{'en':'Plan · Mezzanine','zh':'平面 · 夹层'},'P140':{'en':'Plan · Control Area','zh':'平面 · 控制区'},
            'C167S':{'en':'Southbound','zh':'南行'},'C167N':{'en':'Northbound','zh':'北行'}}[k]
ORDER=['KBKEY','535E','535S','535W','535N','P135','P140','E404','E201','E202','536E','536S','536W','536N','P134','P139','E402','E203','E204','KBRE','KBRW',
       '167KEY','533N','533E','533W','533S','533P','534N','534E','534W','534S','534P','C167S','C167N','R533','R534']
assert set(ORDER)==set(F), set(F)^set(ORDER)
for k in F:
    for x in ('img','imgDark'):
        shutil.copy(f"{SRC}/{F[k][x]}", f"{OUT}/img/{F[k][x]}")
floors=[]
for k in ORDER:
    f=F[k]; nm=f['name']
    if k[:3].isdigit() and k[3:] in SIDE: nm={'en':f"EL-{k[:3]} {SIDE[k[3:]][0]}",'zh':f"EL-{k[:3]} {SIDE[k[3:]][1]}"}
    floors.append(dict(key=k,name=nm,short=short(k),img='img/'+f['img'],imgDark='img/'+f['imgDark'],sheet=f['sheet'],size=f['size']))
nav={'stations':[
  {'id':'KB','key':'KBKEY','name':'Kingsbridge Rd','groups':[
     {'id':'EL535','name':{'en':'EL-535','zh':'EL-535'},'zones':['EL-535'],'floors':['535E','535S','535W','535N','P135','P140']+ctrl_elev.GROUP['EL535']},
     {'id':'EL536','name':{'en':'EL-536','zh':'EL-536'},'zones':['EL-536'],'floors':['536E','536S','536W','536N','P134','P139']+ctrl_elev.GROUP['EL536']},
     {'id':'KBR','name':{'en':'Roofs','zh':'屋面'},'zones':['KB Roofs'],'floors':['KBRE','KBRW']}]},
  {'id':'S167','key':'167KEY','name':'167th St','groups':[
     {'id':'EL533','name':{'en':'EL-533','zh':'EL-533'},'zones':['EL-533'],'floors':['533N','533E','533W','533S','533P']},
     {'id':'EL534','name':{'en':'EL-534','zh':'EL-534'},'zones':['EL-534'],'floors':['534N','534E','534W','534S','534P']},
     {'id':'CL167','name':{'en':'Control line (GL-5)','zh':'控制区栏板 (GL-5)'},'zones':['167 Control Line'],'floors':['C167S','C167N']},
     {'id':'R167','name':{'en':'Roofs','zh':'屋面'},'zones':['167 Roofs'],'floors':['R533','R534']}]}]}
geo={}; seeds=[]
KEEP=['key','id','type','kind','zone','level','status','date','louver','sub','sf','lf','w','h','panelsTotal','frame','note']
for p in d['pieces']:
    geo[p['key']]=p['geo']
    u={k:p[k] for k in KEEP if k in p and p[k] not in (None,)}
    u['stage']=''; u['issue']=False
    if p['kind']=='louver': u['louver']='yes'
    if p['kind']=='roof': u['panelsDone']=0
    seeds.append(u)
V1=["EL535-E","EL535-S","EL535-W","EL535-N","EL535-RF","EL535-CN","EL536-E","EL536-S","EL536-W","EL536-N","EL536-RF","EL536-CN",
    "KBE-HH-RF","KBE-EMR-RF","KBE-ST-P9","KBE-ST-M5","KBE-WS","KBE-EMR","KBW-HH-RF","KBW-ST-P10","KBW-ST-M6","KBW-WS","KBW-EMR",
    "EL534-F","EL534-L","EL534-R","EL534-B","EL534-P","EL534-RF","EL534-CN","EL533-F","EL533-L","EL533-R","EL533-B","EL533-P","EL533-RF","EL533-CN"]
from collections import Counter
cnt=Counter(p['kind'] for p in d['pieces'])
J=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':'))
hdr=f'''/* ============================================================
   PROJECT CONFIG — MTA A-37811 ADA Package 7 (Forte)
   ------------------------------------------------------------
   All project-specific data lives HERE. app.js / app-log.js /
   cloud-sync.js live in /core and are shared by every tracker;
   never overwrite this file from another project.
   Load order: firebase-config → this file → cloud-sync →
   app-log → app → p7.js (project module).
   ------------------------------------------------------------
   v2 (2026-11-12, Leo): the map is the ELEVATION. Every piece on the
   Final Design-2 A-drawings (A37811_DU2C Kingsbridge / DU1C 167th St,
   submitted for permit 10/12/2026) is its own unit, cut automatically
   from the PDF vectors:
     {len(seeds)} pieces = {', '.join(f'{v} {k}' for k,v in cnt.most_common())}.
   Naming: frame 535S-1 (numbered top-down) · inside it -G1 glass /
   -L1 louver / -M1 metal panel (left→right, then top→bottom) ·
   bands 535S-H1 · control panel 535S-CP1 · stud-wall composite
   535E-COM1 · glass canopy 535E-GC1 · corners 535-NE-V1 (8' each, top
   down, shown on both faces, counted once) · steel corner angle
   535-NE-SA (granite / stone base to grade, 3'-6", one per corner, lf)
   · roofs R-… (one each; panels booked per day, total ≈ 12" panel width).
   Geometry is in p7geo (percent of each sheet), NOT on the units, so
   it never goes to the cloud and a corrected extraction applies on
   the next load. Pieces are generated by p7/tools/gen_all.py +
   gen_config.py (see tools/README.md) — regenerate, don't hand-edit.
   Sources: KGS-A-103/150/151/421/423/424 (DU2C) · 167-A-111/201/202/
   412/413/415/416 (DU1C).
   key is IMMUTABLE once cloud data exists — rename via id only.
   ============================================================ */
'''
# 2026-11-13: 535W / 536E got their top hatched panel as H1, so the old H1..H5 moved down one.
RENUM=[]
for el in ('535W','536E'):
    for n in range(5,0,-1): RENUM.append([f'{el}-H{n}',f'{el}-H{n+1}'])
FLOOR_SEP='},'+chr(10)+'    {'   # (no backslash inside the f-string: Python 3.10)
SUBMITTALS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'submittals.json')))
body=f'''window.PROJECT = (() => {{
const V1_KEYS = {J(V1)};
/* old key -> new key, highest first so nothing is overwritten (see migration p7-v2.1-top-bands) */
const RENUM = {J(RENUM)};
const SEED = [
{(','+chr(10)).join('  '+J(u) for u in seeds)}
];
const SEED_FIELDS = ['key','id','type','kind','zone','level','sub','sf','w','h','panelsTotal','frame','note','louver'];
/* AF submittals as of 11-13, from Y:\\Forte _A-37811 Package #7\\3. Submittal\\OUT\\2. PD & Sample (see migration p7-submittals-1-4) */
const SUBMITTALS = {J(SUBMITTALS)};
return {{
  name: 'MTA ADA Package 7',
  code: 'P7',
  // AF Hub reporting (hub-report.js)
  hubId:    'p7',
  hubUnit:  'pieces',
  hubScope: 'Elevator enclosures (glass · frames · metal panels · louvers · corners) + roofs — Kingsbridge Rd & 167th St',

  // localStorage identity — v2 on purpose: v1 (37 placeholder markers, never used) must not
  // be resurrected from a browser cache. Do NOT change again once the team is using it.
  storageKey:  'p7_install_v2',
  baselineKey: 'p7_install_v2_baseline',
  langKey:     'p7_lang',
  fileSlug:    'p7',

  doorPatterns: [],
  interiorPatterns: [],
  submittalReviewers: [],
  scopeKpis: [],
  ringScopes: [],
  requirePlacedMarkers: true,      // no core markers — p7.js draws the pieces

  /* Floors = every sheet the module can show. The FIRST one takes its image from the
     <img id="planImg"> markup in index.html; the others read img/imgDark here.
     `short`, `sheet`, `size` are read by p7.js only. */
  floors: {J(floors).replace('},{',FLOOR_SEP)},

  migrations: [
    {{ id: 'p7-v2-drop-v1-markers', note: 'v1 placeholder markers replaced by the v2 elevation pieces',
      apply(s) {{
        const before = (s.units || []).length;
        s.units = (s.units || []).filter(u => V1_KEYS.indexOf(u.key) === -1);
        if (s.positions) V1_KEYS.forEach(k => {{ delete s.positions[k]; }});
        return 'removed ' + (before - s.units.length) + ' v1 markers';
      }} }},
    /* 11-13: the hatched top panel of 535W / 536E (KGS-A-421 / A-424) was missed. It is H1 now,
       so whatever was recorded on the old H1..H5 moves to H2..H6 with the piece it belongs to. */
    {{ id: 'p7-v2.1-top-bands', note: '535W / 536E top panel added as H1; old H1-H5 -> H2-H6',
      apply(s) {{
        const units = s.units || (s.units = []);
        const by = k => units.find(u => u.key === k);
        const seed = k => SEED.find(x => x.key === k);
        const progress = u => {{ const o = {{}}; Object.keys(u).forEach(f => {{ if (SEED_FIELDS.indexOf(f) === -1) o[f] = u[f]; }}); return o; }};
        let moved = 0;
        RENUM.forEach(([from, to]) => {{
          const src = by(from); if (!src) return;
          let dst = by(to);
          if (!dst) {{ const sd = seed(to); if (!sd) return; dst = JSON.parse(JSON.stringify(sd)); units.push(dst); }}
          const p = progress(src);
          if (p.stage || p.issue || (p.status && p.status !== 'pending')) moved++;
          Object.assign(dst, JSON.parse(JSON.stringify(p)));
          Object.keys(p).forEach(f => {{ delete src[f]; }});
          const sd = seed(from) || {{}};
          Object.keys(sd).forEach(f => {{ if (SEED_FIELDS.indexOf(f) === -1) src[f] = JSON.parse(JSON.stringify(sd[f])); }});
        }});
        return moved ? moved + ' bands carried their progress to the new number' : 'no progress on those bands yet';
      }} }},
    /* 11-13 (Leo): the log starts from the transmittals in the submittal folder — #1-#3 sent,
       #4 PD package still a draft. A number already in the log is left alone. */
    {{ id: 'p7-submittals-1-4', note: 'Submittal log: #1-#3 submitted, #4 PD package draft',
      apply(s) {{
        if (!Array.isArray(s.submittals)) s.submittals = Object.values(s.submittals || {{}});
        const num = v => String(v || '').replace(/^#/, '').trim();
        const have = new Set(s.submittals.map(x => num(x && x.number)));
        let added = 0;
        SUBMITTALS.forEach(x => {{ if (have.has(num(x.number))) return; s.submittals.push(JSON.parse(JSON.stringify(x))); added++; }});
        return added + ' submittals added';
      }} }},
    /* 12-11 (Ethan): GL-05 lites beside the elevators on the 167th platform are not ours.
       Dropped from SEED; this removes them from saved state unless someone already recorded progress. */
    {{ id: 'p7-drop-gl5-side-lites', note: '533P-3 / 534P-3 (GL-05 side lite + frame) removed',
      apply(s) {{
        const KEYS = ['533P-3-G1', '534P-3-G1', '533P-3', '534P-3'];
        const units = s.units || [];
        const busy = u => u.stage || u.issue || (u.status && u.status !== 'pending');
        const keep = units.filter(u => KEYS.indexOf(u.key) !== -1 && busy(u)).map(u => u.key);
        const before = units.length;
        s.units = units.filter(u => KEYS.indexOf(u.key) === -1 || keep.indexOf(u.key) !== -1);
        if (s.positions) KEYS.forEach(k => {{ if (keep.indexOf(k) === -1) delete s.positions[k]; }});
        return 'removed ' + (before - s.units.length) + (keep.length ? ', kept (has progress): ' + keep.join(', ') : '');
      }} }}
  ],

  i18n: {{
    en: {{ header_sub: "Forte · MTA A-37811 · Kingsbridge Rd & 167th St", img_alt_gf: "Kingsbridge key plan (KGS-A-103)",
          sec_plan_title: "Elevations · click a piece to update its status" }},
    zh: {{ header_sub: "Forte · MTA A-37811 · Kingsbridge Rd 与 167th St", img_alt_gf: "Kingsbridge 总平面 (KGS-A-103)",
          sec_plan_title: "立面 · 点一件更新状态" }},
    ko: {{ header_sub: "Forte · MTA A-37811 · Kingsbridge Rd & 167th St", img_alt_gf: "Kingsbridge key plan (KGS-A-103)",
          sec_plan_title: "Elevations · click a piece to update its status" }}
  }},

  /* p7.js navigation: station → key plan → group → elevations */
  p7nav: {J(nav)},
  /* key-plan hot spots (percent of the key-plan sheet) → group id */
  p7hot: {J(d['hot'])},
  /* KB plans coloured by scope (no pieces): enc = elevator enclosure, mp = EMR exterior metal panel,
     ws = control-area windscreen / porcelain wall; pts in percent of the sheet */
  p7plan: {J(d.get('plans',{}))},
  /* control-area windscreen sf off KGS-A-545 (not tracked as pieces) */
  p7ws: {J(d.get('ws',{}))},
  /* control-area elevations: sf by material per control area (tools/ctrl_elev.py) */
  p7el: {J(d.get('el',{}))},
  /* piece geometry, percent of the sheet: [{{f: floorKey, x, y, w, h, poly?}}] */
  p7geo: {{
{(','+chr(10)).join('    '+J(k)+':'+J(v) for k,v in geo.items())}
  }},

  seedUnits: SEED,

  seedLog: [],
  defaultPositions: {{}}
}};
}})();
'''
open(OUT+'/project-config.js','w').write(hdr+body)
print(len(seeds), os.path.getsize(OUT+'/project-config.js'))
