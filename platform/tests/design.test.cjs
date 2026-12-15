#!/usr/bin/env node
/* The design database (Design Boards, /design/): its registry entry, the page's
   config, and platform/design-database.rules.json checked with targaryen.

     cd platform/tests && npm install && node design.test.cjs
*/
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const targaryen = require('targaryen');

const ROOT = path.join(__dirname, '..', '..');
const REG = JSON.parse(fs.readFileSync(path.join(ROOT, 'platform', 'projects.json'), 'utf8'));
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
let pass = 0, fail = 0;
const ok = (cond, msg) => { if (cond) pass++; else { fail++; console.log('FAIL  ' + msg); } };

// ───────────────────────────────────────────── registry and page config ──
const D = REG.design;
ok(D && D.id === 'design' && D.folder === 'design', 'platform/projects.json has the design database');
ok(!REG.projects.some(p => p.id === 'design' || p.databaseURL === D.databaseURL), 'the design database is not a tracker project');
ok(!REG.projects.some(p => p.databaseURL === D.databaseURL), 'no tracker shares the design database');
{
  const g = { console }; vm.createContext(g); g.window = g;
  vm.runInContext(read('design/firebase-config.js'), g);
  const fc = g.FIREBASE_CONFIG || {};
  ok(fc.databaseURL === D.databaseURL, `design/firebase-config.js points at ${D.databaseURL} (got ${fc.databaseURL})`);
  ok(fc.projectId === REG.firebaseProject, 'design/firebase-config.js is the af-hub Firebase project');
  ok(!fc.authEmulatorUrl, 'design/firebase-config.js has no emulator setting');
  const html = read('design/changes.html');
  ok(/src="firebase-config\.js/.test(html), 'design/changes.html loads its own firebase-config.js');
  ok(!/src="\.\.\/ac3\/|src="\.\.\/lex\//.test(html), 'design/index.html loads nothing from a tracker folder');
  ok(!/af-hub-8f188-(ac3|lex)/.test(read('design/design-cloud.js') + read('design/changes.js')), 'design code names no tracker database');
  const ch = read('design/changes.html');
  ok(/src="firebase-config\.js/.test(ch) && /src="design-cloud\.js/.test(ch) && /src="changes\.js/.test(ch), 'design/changes.html signs in through the design database');
    ok(/location\.replace\('changes\.html'/.test(read('design/index.html')), '/design/ opens the changes board (old board pages removed 12-15)');
  ok(!/af-hub-8f188-(ac3|lex)|indexedDB\.open/.test(['engine', 'ops', 'cloud-store'].map(f => read('design/schedules/' + f + '.js')).join('')), 'schedules code (kept for the AF Helper) names no tracker database');
}

{
  // The AF Helper's own copy of the tracker list (platform/ is not deployed).
  const g = { console }; vm.createContext(g); g.window = g;
  vm.runInContext(read('assistant/projects.js'), g);
  const mine = JSON.stringify((g.AF_PROJECTS || []).map(p => [p.id, p.name, p.databaseURL]));
  const reg = JSON.stringify(REG.projects.map(p => [p.id, p.name, p.databaseURL]));
  ok(mine === reg, 'assistant/projects.js lists the same trackers as platform/projects.json');
  ok(/src="projects\.js/.test(read('assistant/index.html')), 'assistant/index.html loads projects.js');
}

// ──────────────────────────────────────────────────────────────── rules ──
const rules = JSON.parse(read('platform/' + D.rules).split('\n').filter(l => !/^\s*\/\//.test(l)).join('\n'));
const key = e => e.replace(/\./g, ',');
const NOW = 1790000000000;
const person = (email, verified = true, claims) => ({ uid: 'u_' + email.replace(/\W/g, '_'), email, verified, claims });
const P = {
  DRAFTER: person('henry.kim@advfacade.com'),  // design team, editor
  LEAD:    person('spark@advfacade.com'),      // design team, editor
  STAFF:   person('pm@advfacade.com'),         // staff on no list: sees the board list, opens none (10-20)
  PM:      person('cdu@advfacade.com'),        // members/ac3 = editor: edits AC3 only
  PMV:     person('owner.pm@advfacade.com'),   // members/ac3 = viewer: reads AC3 only
  BOSS:    person('nan@advfacade.com', true, { boss: true }),   // reads every board, changes nothing
  VIEWER:  person('arch@dattner.com'),         // on viewers
  FOREMAN: person('joe.foreman@gmail.com'),    // a tracker editor, nothing here
  FAKE:    person('fake@advfacade.com', false),
  ANON:    { uid: 'anon1', anonymous: true },
};
function authOf(name) {
  const p = P[name];
  if (!p) return null;
  if (p.anonymous) return { uid: p.uid, provider: 'anonymous', token: { firebase: { sign_in_provider: 'anonymous' } } };
  return { uid: p.uid, provider: 'password', token: Object.assign({ email: p.email, email_verified: p.verified, firebase: { sign_in_provider: 'password' } }, p.claims || {}) };
}
const stamp = (who, o) => Object.assign({ _by: P[who].email, _ts: NOW }, o);
const issue = (who, o) => stamp(who, Object.assign({ n: 1, text: 'Change TOB to T.O.HSS', status: 'open', created: NOW }, o));
const SEED = {
  meta: { project: 'design', name: 'AF Design Boards' },
  allowlist: { [key(P.DRAFTER.email)]: true, [key(P.LEAD.email)]: true },
  viewers: { [key(P.VIEWER.email)]: true },
  members: { ac3: { [key(P.PM.email)]: 'editor', [key(P.PMV.email)]: 'viewer' } },
  boardInfo: { ac3: stamp('LEAD', { name: 'Atlantic-Chestnut Building 3' }), hillview: stamp('LEAD', { name: 'Hillview' }) },
  images: { ac3: { m1: stamp('LEAD', { data: 'data:image/jpeg;base64,AAAA' }) } },
  boards: {
    ac3: {
      drawings: { 'AC3-100': stamp('LEAD', { no: 'AC3-100', title: 'MAISONETTE ENTRY', status: 'drafting' }) },
      issues: {
        i1: issue('LEAD', {}),
        i2: issue('LEAD', { n: 2, status: 'fixed', fixedBy: P.DRAFTER.email, fixedAt: NOW }),
      },
      history: { h1: { ts: NOW, user: P.LEAD.email, desc: 'seed' } },
    },
  },
};
SEED.schedules = { ac3: { chunks: { b: JSON.stringify({ v: 2, name: 'AC3', nextIssue: 2, order: ['f1'] }), f_f1_m: JSON.stringify({ id: 'f1', name: 'Hillview.xlsx' }) }, meta: stamp('LEAD', {}) } };
SEED.scheduleFiles = { ac3: { f1: stamp('LEAD', { data: 'UEsDBA==', name: 'Hillview.xlsx' }) } };
const cases = [];
const c = (name, as, op, p, value, want) => cases.push({ name, as, op, path: p, value, want });

// reading
c('drafter (design team) reads every board', 'DRAFTER', 'read', '/boards/ac3', null, true);
c('nobody lists all boards at once', 'DRAFTER', 'read', '/boards', null, false);
c('staff on no list cannot open a board (10-20)', 'STAFF', 'read', '/boards/ac3/issues', null, false);
c('staff on no list still sees the list of boards', 'STAFF', 'read', '/boardInfo', null, true);
c('a board editor (PM) reads that board', 'PM', 'read', '/boards/ac3', null, true);
c('… but not another board', 'PM', 'read', '/boards/hillview', null, false);
c('a board viewer reads that board', 'PMV', 'read', '/boards/ac3/issues', null, true);
c('a boss reads every board', 'BOSS', 'read', '/boards/hillview', null, true);
c('a boss reads schedules too', 'BOSS', 'read', '/schedules/ac3', null, true);
c('a board editor adds a review comment there', 'PM', 'set', '/boards/ac3/issues/i9', issue('PM', { n: 9 }), true);
c('… not on another board', 'PM', 'set', '/boards/hillview/issues/i9', issue('PM', { n: 9 }), false);
c('a board viewer cannot comment', 'PMV', 'set', '/boards/ac3/issues/i9', issue('PMV', { n: 9 }), false);
c('a boss cannot comment', 'BOSS', 'set', '/boards/ac3/issues/i9', issue('BOSS', { n: 9 }), false);
c('a board editor saves where the Discord pull stopped', 'PM', 'update', '/boardInfo/ac3', { discordLast: '123', _by: P.PM.email, _ts: NOW }, true);
c('a board editor cannot create a board', 'PM', 'set', '/boardInfo/newone', stamp('PM', { name: 'New' }), false);
c('people read only their own board membership', 'PM', 'read', '/members/ac3/' + key(P.PM.email), null, true);
c('… not the list', 'PM', 'read', '/members/ac3', null, false);
c('nobody writes memberships from a page', 'DRAFTER', 'set', '/members/ac3/' + key(P.STAFF.email), 'editor', false);
c('viewer reads boards', 'VIEWER', 'read', '/boards/ac3', null, true);
c('tracker foreman reads nothing', 'FOREMAN', 'read', '/boards', null, false);
c('unverified staff reads nothing', 'FAKE', 'read', '/boards', null, false);
c('anonymous reads nothing', 'ANON', 'read', '/boards', null, false);
c('signed-out reads nothing', null, 'read', '/boards', null, false);
c('nobody reads the allowlist', 'LEAD', 'read', '/allowlist', null, false);
c('a person reads their own allowlist entry', 'DRAFTER', 'read', '/allowlist/' + key(P.DRAFTER.email), null, true);
c('staff reads the board list', 'STAFF', 'read', '/boardInfo', null, true);
c('foreman cannot read screenshots', 'FOREMAN', 'read', '/images/ac3', null, false);
c('staff reads /meta', 'STAFF', 'read', '/meta', null, true);
c('nobody writes /meta', 'LEAD', 'set', '/meta/project', 'ac3', false);

// boards
c('editor creates a board', 'LEAD', 'set', '/boardInfo/hillview', stamp('LEAD', { name: 'Hillview' }), true);
c('bad board id refused', 'LEAD', 'set', '/boardInfo/Hill View', stamp('LEAD', { name: 'x' }), false);
c('staff cannot create a board', 'STAFF', 'set', '/boardInfo/hillview', stamp('STAFF', { name: 'Hillview' }), false);
c('board info signed by someone else refused', 'DRAFTER', 'set', '/boardInfo/ac3', stamp('LEAD', { name: 'x' }), false);

// drawings
c('editor sets a drawing status', 'DRAFTER', 'update', '/boards/ac3/drawings/AC3-100', { status: 'review', _by: P.DRAFTER.email, _ts: NOW }, true);
c('unknown drawing status refused', 'DRAFTER', 'update', '/boards/ac3/drawings/AC3-100', { status: 'done', _by: P.DRAFTER.email, _ts: NOW }, false);
c('viewer cannot change a drawing', 'VIEWER', 'update', '/boards/ac3/drawings/AC3-100', { status: 'review', _by: P.VIEWER.email, _ts: NOW }, false);
c('nobody deletes a drawing', 'LEAD', 'set', '/boards/ac3/drawings/AC3-100', null, false);

// review comments: two closes
c('editor adds a comment', 'LEAD', 'set', '/boards/ac3/issues/i9', issue('LEAD', { n: 9 }), true);
c('staff cannot add a comment', 'STAFF', 'set', '/boards/ac3/issues/i9', issue('STAFF', { n: 9 }), false);
c('drafter marks fixed (first close)', 'DRAFTER', 'update', '/boards/ac3/issues/i1', { status: 'fixed', fixedBy: P.DRAFTER.email, fixedAt: NOW, _by: P.DRAFTER.email, _ts: NOW }, true);
c('fixed without who/when refused', 'DRAFTER', 'update', '/boards/ac3/issues/i1', { status: 'fixed', _by: P.DRAFTER.email, _ts: NOW }, false);
c('open comment cannot jump to closed', 'LEAD', 'update', '/boards/ac3/issues/i1', { status: 'closed', closedBy: P.LEAD.email, _by: P.LEAD.email, _ts: NOW }, false);
c('reviewer closes a fixed comment (second close)', 'LEAD', 'update', '/boards/ac3/issues/i2', { status: 'closed', closedBy: P.LEAD.email, closedAt: NOW, _by: P.LEAD.email, _ts: NOW }, true);
c('reviewer reopens a fixed comment', 'LEAD', 'update', '/boards/ac3/issues/i2', { status: 'open', _by: P.LEAD.email, _ts: NOW }, true);
c('nobody deletes a comment', 'LEAD', 'set', '/boards/ac3/issues/i1', null, false);
c('comment signed by someone else refused', 'DRAFTER', 'update', '/boards/ac3/issues/i1', { text: 'x', _by: P.LEAD.email, _ts: NOW }, false);

// screenshots and history
c('editor adds a screenshot', 'DRAFTER', 'set', '/images/ac3/m2', stamp('DRAFTER', { data: 'data:image/jpeg;base64,BBBB' }), true);
c('a screenshot cannot be replaced', 'DRAFTER', 'set', '/images/ac3/m1', stamp('DRAFTER', { data: 'data:image/jpeg;base64,CCCC' }), false);
c('a screenshot must be an image', 'DRAFTER', 'set', '/images/ac3/m3', stamp('DRAFTER', { data: 'javascript:alert(1)' }), false);
c('history is appended', 'DRAFTER', 'set', '/boards/ac3/history/h2', { ts: NOW, user: P.DRAFTER.email, desc: 'x' }, true);
c('history cannot be rewritten', 'LEAD', 'set', '/boards/ac3/history/h1', { ts: NOW, user: P.LEAD.email, desc: 'x' }, false);
c('history signed by someone else refused', 'DRAFTER', 'set', '/boards/ac3/history/h3', { ts: NOW, user: P.LEAD.email, desc: 'x' }, false);

// Design changes board (design/changes.html, 12-15): meta + cards keyed by id + deleted
const meta = who => ({ name: 'AC3', updated: 'Tue Dec 15, 2026', _by: P[who].email, _ts: NOW });
const crd = (o = {}) => Object.assign({ title: 'W-12 back to original size', col: 'heads', date: '2026-12-07', tags: ['W-12'] }, o);
const board = who => ({ meta: meta(who), cards: { 'w12-original': crd(), '-Nabc_1': crd({ col: 'done' }) } });
c('design team reads the changes board', 'DRAFTER', 'read', '/changes/ac3', null, true);
c('a board member reads the changes board', 'PMV', 'read', '/changes/ac3', null, true);
c('a boss reads the changes board', 'BOSS', 'read', '/changes/ac3', null, true);
c('staff on no list cannot read the changes board', 'STAFF', 'read', '/changes/ac3', null, false);
c('tracker foreman cannot read the changes board', 'FOREMAN', 'read', '/changes/ac3', null, false);
c('an editor writes the whole changes board', 'LEAD', 'set', '/changes/ac3', board('LEAD'), true);
c('a board editor (PM) writes it too', 'PM', 'set', '/changes/ac3', board('PM'), true);
c('the design team edits one card', 'DRAFTER', 'set', '/changes/ac3/cards/w12-original', crd({ hidden: true, edited: true, editedBy: P.DRAFTER.email }), true);
c('the design team adds a card by hand', 'DRAFTER', 'set', '/changes/ac3/cards/-Nnew01', crd({ source: 'manual' }), true);
c('the design team deletes a card and leaves a note', 'DRAFTER', 'update', '/changes/ac3', { 'cards/w12-original': null, 'deleted/w12-original': { by: P.DRAFTER.email, ts: NOW, title: 'x' } }, true);
c('a viewer cannot edit a card', 'PMV', 'set', '/changes/ac3/cards/w12-original', crd(), false);
c('a boss cannot edit a card', 'BOSS', 'set', '/changes/ac3/cards/w12-original', crd(), false);
c('a card needs a known column', 'LEAD', 'set', '/changes/ac3/cards/x1', crd({ col: 'later' }), false);
c('a card needs a date like 2026-12-07', 'LEAD', 'set', '/changes/ac3/cards/x1', crd({ date: 'Dec 7' }), false);
c('a card needs a title', 'LEAD', 'set', '/changes/ac3/cards/x1', { col: 'heads', date: '2026-12-07' }, false);
c('a delete note signed by someone else refused', 'DRAFTER', 'set', '/changes/ac3/deleted/x1', { by: P.LEAD.email, ts: NOW }, false);
c('meta signed by someone else refused', 'LEAD', 'set', '/changes/ac3/meta', meta('PM'), false);
c('unknown keys on the board refused', 'LEAD', 'set', '/changes/ac3/other', 'x', false);
c('changes for a board that does not exist refused', 'LEAD', 'set', '/changes/nope', board('LEAD'), false);
c('nobody deletes the whole changes board from a page', 'LEAD', 'set', '/changes/ac3', null, false);
c('a picture for a card (write once)', 'DRAFTER', 'set', '/images/ac3/-Nimg1', { data: 'data:image/jpeg;base64,AAAA', _by: P.DRAFTER.email, _ts: NOW }, true);

// Excel schedules (design/schedules.html)
const sig = who => ({ _by: P[who].email, _ts: NOW });
c('staff on no list cannot read schedules (10-20)', 'STAFF', 'read', '/schedules/ac3', null, false);
c('a board editor edits that board\'s schedules', 'PM', 'set', '/schedules/ac3/chunks/b', JSON.stringify({ v: 3 }), true);
c('viewer reads schedules', 'VIEWER', 'read', '/schedules/ac3', null, true);
c('tracker foreman cannot read schedules', 'FOREMAN', 'read', '/schedules/ac3', null, false);
c('editor saves changed pieces, signed', 'DRAFTER', 'update', '/schedules/ac3', { 'chunks/i_1': '{"id":1}', meta: sig('DRAFTER') }, true);
c('editor takes a file off (piece removed)', 'DRAFTER', 'update', '/schedules/ac3', { 'chunks/f_f1_m': null, meta: sig('DRAFTER') }, true);
c('staff cannot save a schedule', 'STAFF', 'update', '/schedules/ac3', { 'chunks/i_1': '{"id":1}', meta: sig('STAFF') }, false);
c('viewer cannot save a schedule', 'VIEWER', 'update', '/schedules/ac3', { 'chunks/i_1': '{"id":1}', meta: sig('VIEWER') }, false);
c('a piece must be text', 'DRAFTER', 'update', '/schedules/ac3', { 'chunks/i_1': { id: 1 }, meta: sig('DRAFTER') }, false);
c('a piece over 3.6 MB refused', 'DRAFTER', 'update', '/schedules/ac3', { 'chunks/i_1': 'x'.repeat(3600001), meta: sig('DRAFTER') }, false);
c('a bad piece name refused', 'DRAFTER', 'update', '/schedules/ac3', { ['chunks/' + 'x'.repeat(81)]: '{}', meta: sig('DRAFTER') }, false);
c('save signed by someone else refused', 'DRAFTER', 'update', '/schedules/ac3', { 'chunks/b': '{}', meta: sig('LEAD') }, false);
c('schedule of a board that does not exist refused', 'DRAFTER', 'update', '/schedules/nope', { 'chunks/b': '{}', meta: sig('DRAFTER') }, false);
c('editor stores the original Excel', 'DRAFTER', 'set', '/scheduleFiles/ac3/f2', stamp('DRAFTER', { data: 'UEsDBA==', name: 'Door.xlsx' }), true);
c('staff cannot store an Excel', 'STAFF', 'set', '/scheduleFiles/ac3/f2', stamp('STAFF', { data: 'UEsDBA==', name: 'Door.xlsx' }), false);
c('foreman cannot read the Excel files', 'FOREMAN', 'read', '/scheduleFiles/ac3', null, false);

const clean = v => (v === undefined || v === null ? v : JSON.parse(JSON.stringify(v)));
for (const k of cases) {
  const db = targaryen.database(rules, clean(SEED), NOW).with({ debug: true }).as(authOf(k.as));
  const r = k.op === 'read' ? db.read(k.path) : k.op === 'update' ? db.update(k.path, clean(k.value)) : db.write(k.path, clean(k.value));
  ok(r.allowed === k.want, `rules: ${k.name} (got ${r.allowed ? 'allowed' : 'denied'})` + (process.env.DEBUG ? '\n' + r.info : ''));
}

// ─────────────────────────────────────────── schedules: pieces round trip ──
{
  const win = { DC: null, location: { hash: '', pathname: '/design/schedules.html', search: '' } };
  const ctx = vm.createContext({ window: win, globalThis: win, document: { querySelectorAll: () => [] }, console, JSON, Math, Date, Object, Array, String, Number, Set, Error, RegExp, Promise });
  win.window = win;
  for (const f of ['design/schedules/engine.js', 'design/schedules/ops.js', 'design/schedules/cloud-store.js']) vm.runInContext(read(f), ctx, { filename: f });
  const { toChunks, fromChunks } = win.DesignStore._chunks;
  const big = 'x'.repeat(8000000);
  const B = { v: 2, id: 'ac3', name: 'AC3', nextIssue: 3, curFile: 'f2', files: [
    { id: 'f2', name: 'Door.xlsx', base: { sheets: [], blob: big }, log: [{ k: 'set', s: 'A', a: 'B2', v: 1 }], versions: [{ name: 'Door.xlsx', t: 1, by: 'kim', at: 0 }], setup: {}, dismissed: {}, accepted: {} },
    { id: 'f1', name: 'Hillview.xlsx', base: { sheets: [{ name: 'GLAZING' }] }, log: [], versions: [], setup: { done: true }, dismissed: {}, accepted: {} },
  ], issues: [{ id: 2, fileId: 'f1', title: 'b' }, { id: 1, fileId: 'f2', title: 'a' }] };
  const ch = toChunks(B);
  ok(Object.keys(ch).every(k => /^[A-Za-z0-9_-]{1,80}$/.test(k) && typeof ch[k] === 'string' && ch[k].length <= 3600000), 'schedules: every piece has a valid name and fits the rule limit');
  ok(ch.f_f2_base === '#parts:3' && ch.f_f2_base_p2 && !('f_f1_base_p0' in ch), 'schedules: a big file is split into parts, a small one is not');
  ok(!/curFile/.test(ch.b), 'schedules: which file a person has open is not shared');
  const back = fromChunks('ac3', ch);
  ok(back.files.map(f => f.id).join() === 'f2,f1', 'schedules: file order kept');
  ok(back.files[0].base.blob.length === 8000000 && back.files[1].setup.done === true && back.files[0].log.length === 1, 'schedules: files come back whole');
  ok(back.issues.map(i => i.id).join() === '1,2' && back.nextIssue === 3, 'schedules: issues come back in order');
  const half = Object.assign({}, ch); delete half.f_f2_base_p1;
  ok(fromChunks('ac3', half).files.length === 1, 'schedules: a file with a missing part is left out, not broken');
}

console.log(`design: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
