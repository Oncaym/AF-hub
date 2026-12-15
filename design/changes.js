/* ============================================================
   Design changes board — design/changes.html  (?board=ac3 or #b=ac3)
   ------------------------------------------------------------
   Leo 12-14/15: the design team hears about changes last. Twice a week
   (Tue/Fri) Claude adds cards from Procore, PM email and minutes.
   Editors (design team on /allowlist, board editors) can also add, edit,
   move (drag to another column), hide and delete cards and add pictures
   (file or Ctrl+V). Hidden cards: editors only, with "Show hidden".

   /changes/<board> = {
     meta:    { name, project, since, updated, _by, _ts },
     cards:   { <id>: { col: 'change'|'heads'|'done', date: 'YYYY-MM-DD', title,
                        tags: [], todo, where, sheets: [], quote, who,
                        resubmitted: { date, what }, images: [<imgId>],
                        hidden, edited, editedBy, editedAt, source: 'auto'|'manual' } },
     deleted: { <id>: { by, ts, title } }   // so the Tue/Fri run never brings it back
   }
   Pictures: /images/<board>/<imgId> = { data: 'data:image/jpeg;base64,…', _by, _ts } (write once).
   Done = the shop drawings were resubmitted after the change (Leo).
   ============================================================ */
(function () {
  'use strict';
  const PROJECTS = [
    { id: 'ac3', label: 'AC3', name: 'Atlantic Chestnut Building 3' },
    { id: 'cp2', label: 'CP2', name: 'Cooper Park 2' },
    { id: 'lex', label: '355 Lex', name: '355 Lexington Ave' },
    { id: 'p7', label: 'P7', name: 'Package 7 (A-37811)' },
  ];
  const COLS = [
    ['change', 'Change drawings', 'Update the shop drawings'],
    ['heads', 'Heads-up', 'Check — may affect drawings'],
    ['done', 'Done', 'Covered by a later resubmittal'],
  ];
  const $ = id => document.getElementById(id);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = d => { const t = new Date(String(d) + 'T00:00:00Z'); return isNaN(t) ? esc(d) : t.toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' }); };
  const today = () => { const d = new Date(); return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
  const list = v => Array.isArray(v) ? v.filter(x => x != null && x !== '') : (v && typeof v === 'object' ? Object.values(v) : []);
  const splitList = s => String(s || '').split(',').map(x => x.trim()).filter(Boolean);

  // ---------------------------------------------------------------- theme --
  const isDay = () => { try { return localStorage.getItem('af_hub_theme') === 'day'; } catch (e) { return false; } };
  function applyTheme(day) { document.body.classList.toggle('day-mode', day); document.documentElement.className = ''; const b = $('cbTheme'); if (b) b.textContent = day ? '🌙' : '☀️'; }
  applyTheme(isDay());
  $('cbTheme').onclick = () => { const day = !document.body.classList.contains('day-mode'); try { localStorage.setItem('af_hub_theme', day ? 'day' : 'night'); } catch (e) {} applyTheme(day); };

  // ---------------------------------------------------------------- state --
  const fromUrl = String(new URLSearchParams(location.search).get('board') || (/[#&]b=([^&]+)/.exec(location.hash) || [])[1] || '').toLowerCase();
  let last = null; try { last = localStorage.getItem('af_design_proj'); } catch (e) {}
  let board = PROJECTS.some(p => p.id === fromUrl) ? fromUrl : PROJECTS.some(p => p.id === last) ? last : PROJECTS[0].id;
  let data = null, ref = null, showHidden = false;
  const imgCache = {};
  const canEdit = () => DC.isEditor(board);
  const proj = () => PROJECTS.find(p => p.id === board) || { id: board, label: board.toUpperCase(), name: '' };

  // --------------------------------------------------------------- render --
  function cardsOf(d) {
    const c = d && d.cards;
    if (!c) return [];
    if (Array.isArray(c)) return c.filter(Boolean).map(x => Object.assign({}, x));            // old shape (12-15 morning)
    return Object.keys(c).map(k => Object.assign({ id: k }, c[k]));
  }
  function imgTag(id, cls) {
    const src = imgCache[id];
    return `<img data-img="${esc(id)}" ${src ? `src="${src}"` : ''} alt="picture" class="${cls || ''}">`;
  }
  function card(c) {
    const ed = canEdit();
    const tags = list(c.tags).map(t => `<span class="cb-tag">${esc(t)}</span>`).join('');
    const imgs = list(c.images);
    const flags = (c.hidden ? '<span class="cb-flag">hidden</span>' : '') + (c.source === 'manual' ? '<span class="cb-flag">added by hand</span>' : '');
    const thumbs = imgs.length ? `<div class="cb-thumbs">${imgs.slice(0, 3).map(i => imgTag(i)).join('')}${imgs.length > 3 ? `<span class="cb-flag">+${imgs.length - 3}</span>` : ''}</div>` : '';
    const sheets = list(c.sheets).join(', ') || '—';
    const q = c.quote ? `<blockquote>“${esc(c.quote)}”<cite>— ${esc(c.who || '')}${c.date ? ', ' + fmt(c.date) : ''}</cite></blockquote>` : '';
    const r = c.resubmitted && c.resubmitted.date ? `<div class="cb-resub">✓ Resubmitted ${fmt(c.resubmitted.date)}${c.resubmitted.what ? ' — ' + esc(c.resubmitted.what) : ''}</div>` : '';
    const acts = ed ? `<div class="cb-acts"><button class="btn" data-act="edit">Edit</button><button class="btn" data-act="hide">${c.hidden ? 'Unhide' : 'Hide'}</button><button class="btn danger" data-act="del">Delete</button></div>` : '';
    const big = imgs.length ? `<div class="cb-thumbs">${imgs.map(i => imgTag(i, 'cb-zoom')).join('')}</div>` : '';
    const by = c.edited && c.editedBy ? `<p class="cb-hint">Edited by ${esc(String(c.editedBy).split('@')[0])}</p>` : '';
    return `<article class="cb-card cb-${esc(c.col)}${c.hidden ? ' cb-hidden' : ''}" data-id="${esc(c.id)}" tabindex="0" aria-expanded="false"${ed ? ' draggable="true"' : ''}>
      <div class="cb-top"><h3>${esc(c.title)}</h3><time>${fmt(c.date)}</time></div>
      <div class="cb-tags">${tags}${flags}</div>${thumbs}${r}
      <div class="cb-more"><dl><dt>To do</dt><dd>${esc(c.todo || '')}</dd>
        <dt>Where</dt><dd>${esc(c.where || '')}<br><span class="cb-sheets">Sheets: ${esc(sheets)}</span></dd></dl>${q}${big}${by}${acts}</div>
    </article>`;
  }
  function render() {
    const p = proj();
    $('cbTabs').innerHTML = PROJECTS.map(x => `<button class="cb-tab${x.id === board ? ' on' : ''}" data-t="${x.id}" title="${esc(x.name)}">${esc(x.label)}</button>`).join('');
    document.title = p.label + ' · Design changes';
    if (!DC.roleFor(board)) {
      $('cbTools').hidden = true; $('cbSub').textContent = p.name;
      $('cbBoard').innerHTML = '<p class="cb-msg">You don\'t have access to this project. Ask Leo to add you.</p>';
      return;
    }
    const meta = (data && (data.meta || data)) || {};
    const all = cardsOf(data);
    const nHidden = all.filter(c => c.hidden).length;
    $('cbTools').hidden = !canEdit();
    $('cbNHidden').textContent = nHidden ? '(' + nHidden + ')' : '';
    $('cbShowHidden').checked = showHidden;
    $('cbSub').textContent = [meta.project || p.name, meta.since ? 'since ' + fmt(meta.since) : '', meta.updated ? 'updated ' + meta.updated : ''].filter(Boolean).join(' · ');
    const shown = all.filter(c => !c.hidden || (showHidden && canEdit()));
    if (!all.length) { $('cbBoard').innerHTML = '<p class="cb-msg">No changes posted for this project yet.</p>'; return; }
    $('cbBoard').innerHTML = COLS.map(([key, title, sub]) => {
      const items = shown.filter(c => c.col === key).sort((a, b) => String(b.date).localeCompare(String(a.date)));
      return `<section class="cb-col cb-${key}" data-col="${key}"><header><h2>${title}<span class="cb-n">${items.length}</span></h2><p>${sub}</p></header>${items.map(card).join('') || '<p class="cb-empty">Nothing here.</p>'}</section>`;
    }).join('');
    loadImages();
  }
  function loadImages() {
    document.querySelectorAll('img[data-img]:not([src])').forEach(el => {
      const id = el.dataset.img;
      if (imgCache[id]) { el.src = imgCache[id]; return; }
      if (imgCache[id] === null) return;
      imgCache[id] = null;
      DC.db.ref('images/' + board + '/' + id + '/data').once('value').then(s => {
        imgCache[id] = s.val() || '';
        document.querySelectorAll('img[data-img="' + CSS.escape(id) + '"]').forEach(i => { if (imgCache[id]) i.src = imgCache[id]; });
      }, () => { imgCache[id] = ''; });
    });
  }

  // ---------------------------------------------------------------- board --
  function useBoard(id) {
    board = id; data = null;
    try { localStorage.setItem('af_design_proj', id); } catch (e) {}
    history.replaceState(null, '', location.pathname + '?board=' + id);
    if (ref) ref.off();
    ref = null;
    render();
    if (!DC.roleFor(board)) return;
    $('cbBoard').innerHTML = '<p class="cb-msg">Loading…</p>';
    ref = DC.db.ref('changes/' + board);
    ref.on('value', s => { data = s.val(); render(); }, err => { $('cbBoard').innerHTML = '<p class="cb-msg">Could not load: ' + esc(err && err.message) + '</p>'; });
  }

  // ---------------------------------------------------------------- write --
  const stamp = () => ({ edited: true, editedBy: DC.email, editedAt: DC.TS });
  async function ensureShape() {
    // First write on a board: make sure /boardInfo/<board> exists (the rules need it),
    // and turn the old array shape (12-15 morning) into cards keyed by id.
    const p = proj();
    const info = await DC.db.ref('boardInfo/' + board).once('value');
    if (!info.exists()) await DC.db.ref('boardInfo/' + board).set({ name: p.name, _by: DC.email, _ts: DC.TS });
    const cur = (await ref.once('value')).val();
    if (cur && Array.isArray(cur.cards)) {
      const cards = {};
      cur.cards.filter(Boolean).forEach(c => { const id = c.id || ('c' + Math.random().toString(36).slice(2, 9)); const x = Object.assign({}, c); delete x.id; cards[id] = x; });
      await ref.set({ meta: { name: cur.name || p.label, project: cur.project || p.name, since: cur.since || '', updated: cur.updated || '', _by: DC.email, _ts: DC.TS }, cards, deleted: cur.deleted || {} });
    } else if (!cur || !cur.meta) {
      await ref.child('meta').set({ name: p.label, project: p.name, since: '', updated: '', _by: DC.email, _ts: DC.TS });
    }
  }
  async function saveCard(id, fields) { await ensureShape(); await ref.child('cards/' + id).update(Object.assign({}, fields, stamp())); }
  async function deleteCard(c) {
    await ensureShape();
    await ref.update({ ['cards/' + c.id]: null, ['deleted/' + c.id]: { by: DC.email, ts: DC.TS, title: c.title || '' } });
  }
  function shrink(file) {   // → JPEG data URL, longest side ≤ 1600 px, under the 1.5 MB rule
    return new Promise((ok, bad) => {
      const fr = new FileReader();
      fr.onerror = () => bad(new Error('Could not read the picture'));
      fr.onload = () => {
        const im = new Image();
        im.onerror = () => bad(new Error('Not a picture'));
        im.onload = () => {
          let w = im.naturalWidth, h = im.naturalHeight, s = Math.min(1, 1600 / Math.max(w, h));
          for (let q = 0.85; q > 0.3; q -= 0.15) {
            const cv = document.createElement('canvas'); cv.width = Math.round(w * s); cv.height = Math.round(h * s);
            const g = cv.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, cv.width, cv.height); g.drawImage(im, 0, 0, cv.width, cv.height);
            const url = cv.toDataURL('image/jpeg', q);
            if (url.length < 1400000) return ok(url);
            s *= 0.8;
          }
          bad(new Error('Picture too big'));
        };
        im.src = fr.result;
      };
      fr.readAsDataURL(file);
    });
  }
  async function storeImage(url) {
    const k = DC.db.ref('images/' + board).push().key;
    await DC.db.ref('images/' + board + '/' + k).set({ data: url, _by: DC.email, _ts: DC.TS });
    imgCache[k] = url;
    return k;
  }

  // --------------------------------------------------------------- dialogs --
  function closeModal() { $('cbModal').hidden = true; $('cbDlg').innerHTML = ''; document.onpaste = null; }
  $('cbModal').addEventListener('mousedown', e => { if (e.target === $('cbModal')) closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeModal(); $('cbLight').hidden = true; } });
  $('cbLight').onclick = () => { $('cbLight').hidden = true; };

  function editDialog(c) {
    const isNew = !c;
    c = c || { col: 'heads', date: today(), tags: [], sheets: [], images: [] };
    let imgs = list(c.images).slice();
    const pending = [];   // new pictures as data URLs, stored on save
    const opt = (v, t) => `<option value="${v}"${c.col === v ? ' selected' : ''}>${t}</option>`;
    $('cbDlg').innerHTML = `<h2>${isNew ? 'Add card' : 'Edit card'} · ${esc(proj().label)}</h2>
      <div class="cb-form">
        <label>Title</label><input id="fTitle" maxlength="300" value="${esc(c.title || '')}">
        <label>Column</label><select id="fCol">${opt('change', '🔴 Change drawings')}${opt('heads', '🟡 Heads-up')}${opt('done', '✅ Done')}</select>
        <label>Date</label><input id="fDate" type="date" value="${esc(c.date || today())}">
        <label>Tags</label><input id="fTags" placeholder="W-12, Canopy" value="${esc(list(c.tags).join(', '))}">
        <label>To do</label><textarea id="fTodo">${esc(c.todo || '')}</textarea>
        <label>Where</label><input id="fWhere" value="${esc(c.where || '')}">
        <label>Sheets</label><input id="fSheets" placeholder="AC3-100, AC3-500" value="${esc(list(c.sheets).join(', '))}">
        <label>Quote</label><textarea id="fQuote" placeholder="Exact words from the email / reviewer">${esc(c.quote || '')}</textarea>
        <label>Who</label><input id="fWho" placeholder="Name (firm), source" value="${esc(c.who || '')}">
        <label>Resubmitted</label><div style="display:flex;gap:6px"><input id="fRDate" type="date" style="max-width:160px" value="${esc((c.resubmitted && c.resubmitted.date) || '')}"><input id="fRWhat" placeholder="what was resubmitted" value="${esc((c.resubmitted && c.resubmitted.what) || '')}"></div>
        <label>Pictures</label><div><div class="cb-imgs" id="fImgs"></div>
          <div style="margin-top:6px"><label class="btn" style="cursor:pointer">Add picture<input type="file" id="fFile" accept="image/*" multiple hidden></label>
          <span class="cb-hint">or paste a screenshot (Ctrl+V) here</span></div></div>
      </div>
      <div class="cb-err" id="fErr"></div>
      <div class="cb-row"><button class="btn" id="fCancel">Cancel</button><button class="btn primary" id="fSave">Save</button></div>`;
    $('cbModal').hidden = false;
    const drawImgs = () => {
      $('fImgs').innerHTML = imgs.map((k, i) => `<figure>${imgTag(k)}<button title="Remove" data-rm="o${i}">×</button></figure>`).join('') +
        pending.map((u, i) => `<figure><img src="${u}" alt="new picture"><button title="Remove" data-rm="n${i}">×</button></figure>`).join('');
      loadImages();
    };
    $('fImgs').onclick = e => { const b = e.target.closest('[data-rm]'); if (!b) return; const t = b.dataset.rm; if (t[0] === 'o') imgs.splice(+t.slice(1), 1); else pending.splice(+t.slice(1), 1); drawImgs(); };
    const addFiles = async files => {
      for (const f of files) { if (!/^image\//.test(f.type)) continue; try { pending.push(await shrink(f)); } catch (e) { $('fErr').textContent = e.message; } }
      drawImgs();
    };
    $('fFile').onchange = e => addFiles(Array.from(e.target.files || []));
    document.onpaste = e => { const fs = Array.from((e.clipboardData && e.clipboardData.files) || []); if (fs.length) { e.preventDefault(); addFiles(fs); } };
    drawImgs();
    $('fCancel').onclick = closeModal;
    $('fSave').onclick = async () => {
      const title = $('fTitle').value.trim();
      if (!title) { $('fErr').textContent = 'A title is needed.'; return; }
      $('fSave').disabled = true; $('fErr').textContent = 'Saving…';
      try {
        await ensureShape();
        for (const u of pending) imgs.push(await storeImage(u));
        const rd = $('fRDate').value, rw = $('fRWhat').value.trim();
        const fields = {
          title, col: $('fCol').value, date: $('fDate').value || today(), tags: splitList($('fTags').value),
          todo: $('fTodo').value.trim(), where: $('fWhere').value.trim(), sheets: splitList($('fSheets').value),
          quote: $('fQuote').value.trim(), who: $('fWho').value.trim(),
          resubmitted: rd ? { date: rd, what: rw } : null, images: imgs,
        };
        const id = isNew ? ref.child('cards').push().key : c.id;
        if (isNew) fields.source = 'manual';
        await saveCard(id, fields);
        closeModal();
      } catch (e) { $('fErr').textContent = 'Could not save: ' + (e.message || e); $('fSave').disabled = false; }
    };
  }
  function deleteDialog(c) {
    $('cbDlg').innerHTML = `<h2>Delete this card?</h2><p>${esc(c.title)}</p>
      <p class="cb-hint">It disappears for everyone and the Tue/Fri update will not add it again. If you might need it later, use Hide instead.</p>
      <div class="cb-err" id="fErr"></div>
      <div class="cb-row"><button class="btn" id="fCancel">Cancel</button><button class="btn primary" id="fDel" style="background:var(--red);border-color:var(--red)">Delete</button></div>`;
    $('cbModal').hidden = false;
    $('fCancel').onclick = closeModal;
    $('fDel').onclick = async () => { try { await deleteCard(c); closeModal(); } catch (e) { $('fErr').textContent = 'Could not delete: ' + (e.message || e); } };
  }

  // ---------------------------------------------------------------- events --
  const cardById = id => cardsOf(data).find(c => c.id === id);
  $('cbTabs').onclick = e => { const b = e.target.closest('[data-t]'); if (b && b.dataset.t !== board) useBoard(b.dataset.t); };
  $('cbShowHidden').onchange = e => { showHidden = e.target.checked; render(); };
  $('cbAdd').onclick = () => editDialog(null);
  $('cbBoard').addEventListener('click', e => {
    const z = e.target.closest('img.cb-zoom');
    if (z && z.src) { $('cbLightImg').src = z.src; $('cbLight').hidden = false; return; }
    const act = e.target.closest('[data-act]');
    const el = e.target.closest('.cb-card');
    if (!el) return;
    if (act) {
      const c = cardById(el.dataset.id); if (!c) return;
      if (act.dataset.act === 'edit') editDialog(c);
      else if (act.dataset.act === 'del') deleteDialog(c);
      else if (act.dataset.act === 'hide') saveCard(c.id, { hidden: !c.hidden }).catch(err => alert('Could not save: ' + err.message));
      return;
    }
    if (e.target.closest('.cb-more')) return;
    el.setAttribute('aria-expanded', el.getAttribute('aria-expanded') !== 'true');
  });
  $('cbBoard').addEventListener('keydown', e => { const c = e.target.closest && e.target.closest('.cb-card'); if (c && e.target === c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); c.setAttribute('aria-expanded', c.getAttribute('aria-expanded') !== 'true'); } });
  // drag a card to another column (editors)
  let dragId = null;
  $('cbBoard').addEventListener('dragstart', e => { const c = e.target.closest('.cb-card'); if (!c || !canEdit()) return; dragId = c.dataset.id; c.classList.add('cb-drag'); e.dataTransfer.effectAllowed = 'move'; try { e.dataTransfer.setData('text/plain', dragId); } catch (x) {} });
  $('cbBoard').addEventListener('dragend', () => { dragId = null; document.querySelectorAll('.cb-drag,.cb-over').forEach(x => x.classList.remove('cb-drag', 'cb-over')); });
  $('cbBoard').addEventListener('dragover', e => { const col = e.target.closest('.cb-col'); if (!col || !dragId) return; e.preventDefault(); document.querySelectorAll('.cb-over').forEach(x => x !== col && x.classList.remove('cb-over')); col.classList.add('cb-over'); });
  $('cbBoard').addEventListener('drop', e => {
    const col = e.target.closest('.cb-col'); if (!col || !dragId) return; e.preventDefault();
    const c = cardById(dragId); const to = col.dataset.col; dragId = null;
    if (c && c.col !== to) saveCard(c.id, { col: to }).catch(err => alert('Could not move: ' + err.message));
  });

  window.CB = { render, get board() { return board; }, PROJECTS };
  DC.onReady(async () => {
    $('cbWho').textContent = String(DC.email).split('@')[0];
    $('cbOut').onclick = () => DC.signOut();
    await DC.loadRoles(PROJECTS.map(p => p.id));
    useBoard(board);
  });
})();
