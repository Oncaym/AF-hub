/* ============================================================
   Design changes board — design/changes.html?board=ac3
   ------------------------------------------------------------
   Leo 12-15: the design team hears about changes last. Twice a
   week (Tue/Fri) Claude reads Procore, PM email and minutes and
   writes /changes/<board> = { updated, since, cards: [...], _by, _ts }.
   This page only shows it: three columns, no buttons.
     card = { id, col: 'change'|'heads'|'done', date: 'YYYY-MM-DD', title,
              tags: [], todo, where, sheets: [], quote, who,
              resubmitted: { date, what } | null }
   Done = the shop drawings were resubmitted after the change (Leo).
   Who can open it: same as the board (design team, board members,
   viewers, boss) — platform/design-database.rules.json /changes.
   ============================================================ */
(function () {
  'use strict';
  const board = String(new URLSearchParams(location.search).get('board') || (/[#&]b=([^&]+)/.exec(location.hash) || [])[1] || 'ac3').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 24) || 'ac3';
  const $ = id => document.getElementById(id);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = d => { const t = new Date(String(d) + 'T00:00:00Z'); return isNaN(t) ? esc(d) : t.toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' }); };
  const COLS = [
    ['change', 'Change drawings', 'Update the shop drawings'],
    ['heads', 'Heads-up', 'Check — may affect drawings'],
    ['done', 'Done', 'Covered by a later resubmittal'],
  ];

  function card(c) {
    const tags = (c.tags || []).map(t => `<span class="cb-tag">${esc(t)}</span>`).join('');
    const sheets = (c.sheets || []).join(', ') || '—';
    const q = c.quote ? `<blockquote>“${esc(c.quote)}”<cite>— ${esc(c.who || '')}, ${fmt(c.date)}</cite></blockquote>` : '';
    const r = c.resubmitted ? `<div class="cb-resub">✓ Resubmitted ${fmt(c.resubmitted.date)} — ${esc(c.resubmitted.what || '')}</div>` : '';
    return `<article class="cb-card cb-${esc(c.col)}" tabindex="0" aria-expanded="false">
      <div class="cb-top"><h3>${esc(c.title)}</h3><time>${fmt(c.date)}</time></div>
      <div class="cb-tags">${tags}</div>${r}
      <div class="cb-more"><dl><dt>To do</dt><dd>${esc(c.todo || '')}</dd>
        <dt>Where</dt><dd>${esc(c.where || '')}<br><span class="cb-sheets">Sheets: ${esc(sheets)}</span></dd></dl>${q}</div>
    </article>`;
  }

  function render(data) {
    const name = (data && data.name) || board.toUpperCase();
    $('cbTitle').textContent = name + ' · Design changes';
    document.title = name + ' · Design changes';
    if (!data || !Array.isArray(data.cards)) {
      $('cbSub').textContent = '';
      $('cbBoard').innerHTML = '<p class="cb-msg">No changes posted for this project yet.</p>';
      return;
    }
    $('cbSub').textContent = [data.project, data.since ? 'since ' + fmt(data.since) : '', data.updated ? 'updated ' + data.updated : ''].filter(Boolean).join(' · ');
    $('cbBoard').innerHTML = COLS.map(([key, title, sub]) => {
      const items = data.cards.filter(c => c && c.col === key).sort((a, b) => String(b.date).localeCompare(String(a.date)));
      return `<section class="cb-col cb-${key}"><header><h2>${title}<span class="cb-n">${items.length}</span></h2><p>${sub}</p></header>${items.map(card).join('') || '<p class="cb-empty">Nothing here.</p>'}</section>`;
    }).join('');
  }

  document.addEventListener('click', e => { const c = e.target.closest('.cb-card'); if (c) c.setAttribute('aria-expanded', c.getAttribute('aria-expanded') !== 'true'); });
  document.addEventListener('keydown', e => { const c = e.target.closest && e.target.closest('.cb-card'); if (c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); c.click(); } });

  window.CB = { render, board };
  DC.onReady(async () => {
    $('cbWho').textContent = DC.email;
    $('cbOut').onclick = e => { e.preventDefault(); DC.signOut(); };
    await DC.loadRoles([board]);
    if (!DC.roleFor(board)) { $('cbBoard').innerHTML = '<p class="cb-msg">You don\'t have access to this project\'s board. Ask Leo to add you.</p>'; return; }
    DC.db.ref('changes/' + board).on('value', s => render(s.val()), err => { $('cbBoard').innerHTML = '<p class="cb-msg">Could not load: ' + esc(err && err.message) + '</p>'; });
  });
})();
