// Minstrel.io: a local tracker for CTF Jeopardy challenges. It does not solve anything.
(() => {
  'use strict';

  const CATEGORIES = { web: 'Web', crypto: 'Crypto', pwn: 'Pwn', rev: 'Reverse', forensics: 'Forensics', osint: 'OSINT', misc: 'Misc' };
  const DIFFICULTIES = ['Easy', 'Medium', 'Hard'];
  const THEMES = ['system', 'light', 'dark'];
  const PRESETS = [[1280, 720], [1366, 768], [1600, 900], [1920, 1080]];
  const STORAGE_KEY = 'minstrel.data';
  const SAMPLES = [
    ['web', 'Cookie Jar', 'Easy', 100, 'A login page that trusts its cookies a little too much.'],
    ['crypto', 'XOR Marks the Spot', 'Easy', 100, 'A short ciphertext and a key that repeats itself.'],
    ['pwn', 'Buffer & Beyond', 'Hard', 400, 'A tiny binary that never checks how long its input is.'],
    ['rev', 'Reverse Signal', 'Medium', 250, 'A program that only accepts one very specific phrase.'],
    ['forensics', 'Packet Ghost', 'Medium', 200, 'A network capture with one conversation that should not be there.'],
    ['osint', 'Echo Location', 'Easy', 150, 'A single photo. Work out where it was taken.'],
  ].map(([category, name, difficulty, points, brief], index) => ({
    id: `sample-${index + 1}`, category, name, difficulty, points,
    description: `Sample challenge. ${brief}`,
  }));

  // The desktop shell announces itself in the user agent (see app.py).
  const desktop = navigator.userAgent.startsWith('Minstrel.io/');
  const state = { settings: {}, challenges: [], view: 'home', query: '', category: 'all', status: 'all', selected: null, fullscreen: false, ready: false };
  let api;
  let field;
  let unsaved = false;
  let saving = false;
  let toastTimer;

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const plural = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;
  const current = () => state.challenges.find((challenge) => challenge.id === state.selected);
  const meta = (c) => [CATEGORIES[c.category], c.difficulty, c.points ? `${c.points} pts` : ''].filter(Boolean).join(' · ');

  function el(tag, props = {}, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(props)) {
      if (key === 'dataset') Object.assign(node.dataset, value);
      else if (key.startsWith('aria-')) node.setAttribute(key, value);
      else node[key] = value;
    }
    node.append(...children.filter(Boolean));
    return node;
  }

  function icon(name) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
    svg.setAttribute('class', 'icon');
    svg.setAttribute('aria-hidden', 'true');
    use.setAttribute('href', `#i-${name}`);
    svg.append(use);
    return svg;
  }

  function toast(message) {
    const node = $('#toast');
    node.textContent = message;
    node.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => node.classList.remove('show'), 2600);
  }

  /* ---------- Data ---------- */

  // Everything read from disk or an imported file goes through here.
  function normalize(raw) {
    const name = typeof raw?.name === 'string' ? raw.name.trim().slice(0, 120) : '';
    if (!name) return null;
    return {
      id: typeof raw.id === 'string' && raw.id ? raw.id : crypto.randomUUID(),
      name,
      category: Object.hasOwn(CATEGORIES, raw.category) ? raw.category : 'misc',
      difficulty: DIFFICULTIES.includes(raw.difficulty) ? raw.difficulty : 'Medium',
      points: Math.min(100000, Math.max(0, Math.round(Number(raw.points) || 0))),
      description: String(raw.description ?? '').slice(0, 5000),
      notes: String(raw.notes ?? '').slice(0, 50000),
      solved: raw.solved === true,
    };
  }

  function normalizeSettings(raw) {
    return { theme: THEMES.includes(raw?.theme) ? raw.theme : 'system', motion: raw?.motion !== false };
  }

  async function load() {
    const text = desktop ? await api.load() : localStorage.getItem(STORAGE_KEY);
    let raw = null;
    try {
      raw = text ? JSON.parse(text) : null;
    } catch {
      localStorage.setItem(`${STORAGE_KEY}.corrupt`, text);
    }
    state.settings = normalizeSettings(raw?.settings);
    state.challenges = (raw?.challenges ?? SAMPLES).map(normalize).filter(Boolean);
  }

  // Saves at once. Changes made while a write is running are merged into one
  // follow-up write, so an older version can never land after a newer one.
  async function save() {
    unsaved = true;
    if (saving || !state.ready) return;
    saving = true;
    try {
      while (unsaved) {
        unsaved = false;
        const text = JSON.stringify({ version: 1, settings: state.settings, challenges: state.challenges });
        await (desktop ? api.save(text) : localStorage.setItem(STORAGE_KEY, text));
      }
    } catch (error) {
      console.error(error);
      toast('Your changes could not be saved.');
    } finally {
      saving = false;
    }
  }

  /* ---------- Views ---------- */

  function visible() {
    const query = state.query.trim().toLowerCase();
    return state.challenges.filter((c) =>
      (state.category === 'all' || c.category === state.category)
      && (state.status === 'all' || (state.status === 'solved') === c.solved)
      && (!query || [c.name, CATEGORIES[c.category], c.difficulty, c.description, c.notes].some((v) => v.toLowerCase().includes(query))));
  }

  function chip(action, value, label, count) {
    return el('button', { type: 'button', className: 'chip', dataset: { action, value, cat: value } },
      value !== 'all' && el('span', { className: 'dot' }),
      el('span', { textContent: label }),
      el('span', { className: 'count', textContent: count }));
  }

  function categoryCounts() {
    const counts = {};
    for (const { category } of state.challenges) counts[category] = (counts[category] ?? 0) + 1;
    return counts;
  }

  function renderHome() {
    const counts = categoryCounts();
    const solved = state.challenges.filter((c) => c.solved).length;
    $('#strip').replaceChildren(...Object.entries(CATEGORIES)
      .filter(([key]) => counts[key])
      .map(([key, label]) => chip('open-category', key, label, counts[key])));
    const allScripts = window.MINSTREL_SCRIPTS || [];
    $('#progress').textContent = allScripts.length
      ? `${allScripts.length} template script Python offline siap pakai`
      : 'Belum ada script.';
  }

  function renderRow(c) {
    return el('button', { type: 'button', className: 'row', dataset: { action: 'select', value: c.id, cat: c.category }, 'aria-current': String(c.id === state.selected) },
      el('span', { className: 'dot' }),
      el('span', {}, el('strong', { textContent: c.name }), el('small', { textContent: meta(c) })),
      c.solved && el('span', { title: 'Solved' }, icon('solved')));
  }

  function emptyState() {
    const none = !state.challenges.length;
    return el('div', { className: 'empty' },
      el('p', { textContent: none ? 'No challenges yet.' : 'Nothing matches these filters.' }),
      el('button', { type: 'button', className: 'btn tonal', textContent: none ? 'New challenge' : 'Clear filters', dataset: { action: none ? 'new' : 'clear-filters' } }));
  }

  function renderDetail() {
    const c = current();
    const detail = $('#detail');
    if (!c) {
      detail.replaceChildren(el('div', { className: 'empty' }, el('p', { textContent: 'Select a challenge to see its details.' })));
      return;
    }
    const notes = el('textarea', { value: c.notes, maxLength: 50000, placeholder: 'Ideas, commands, the flag…' });
    notes.addEventListener('input', () => {
      c.notes = notes.value;
      save();
    });
    detail.replaceChildren(
      el('div', { className: 'tags' },
        el('span', { className: 'tag cat', textContent: CATEGORIES[c.category], dataset: { cat: c.category } }),
        el('span', { className: 'tag', textContent: c.difficulty }),
        c.points > 0 && el('span', { className: 'tag', textContent: `${c.points} pts` }),
        c.solved && el('span', { className: 'tag solved', textContent: 'Solved' })),
      el('h2', { textContent: c.name }),
      c.description && el('p', { className: 'description', textContent: c.description }),
      el('label', { className: 'field' }, 'Notes (saved automatically)', notes),
      el('div', { className: 'detail-actions' },
        el('button', { type: 'button', className: c.solved ? 'btn tonal' : 'btn primary', dataset: { action: 'toggle-solved' } },
          c.solved ? null : icon('solved'), c.solved ? 'Reopen' : 'Mark solved'),
        el('span', { className: 'spacer' }),
        el('button', { type: 'button', className: 'icon-btn', title: 'Edit', dataset: { action: 'edit' }, 'aria-label': 'Edit challenge' }, icon('edit')),
        el('button', { type: 'button', className: 'icon-btn', title: 'Delete', dataset: { action: 'delete' }, 'aria-label': 'Delete challenge' }, icon('delete'))));
  }

  function renderChallenges() {
    const items = visible();
    const counts = categoryCounts();
    const solved = state.challenges.filter((c) => c.solved).length;
    if (!items.some((c) => c.id === state.selected)) state.selected = items[0]?.id ?? null;

    $('#summary').textContent = `${plural(state.challenges.length, 'challenge')} · ${solved} solved`;
    $('#categories').replaceChildren(
      chip('category', 'all', 'All', state.challenges.length),
      ...Object.entries(CATEGORIES).map(([key, label]) => chip('category', key, label, counts[key] ?? 0)));
    $$('#categories .chip').forEach((node) => node.setAttribute('aria-pressed', String(node.dataset.value === state.category)));
    $$('[data-action="status"]').forEach((node) => node.setAttribute('aria-pressed', String(node.dataset.value === state.status)));
    $('#list').replaceChildren(...(items.length ? items.map(renderRow) : [emptyState()]));
    renderDetail();
  }

  const SCRIPT_CATS = { all: 'Semua', crypto: 'Crypto', forensik: 'Forensik', rev: 'Reverse', osint: 'OSINT', misc: 'Misc' };
  let scriptCat = 'all';
  let scriptSelected = null;

  function renderScriptDetail(items) {
    const detail = $('#script-detail');
    if (!detail) return;
    const item = items.find((s) => s.id === scriptSelected) || items[0];
    if (!item) {
      detail.replaceChildren(el('div', { className: 'empty' }, el('p', { textContent: 'Pilih script untuk melihat isinya.' })));
      return;
    }
    scriptSelected = item.id;
    const pre = el('pre', { className: 'code-box', textContent: item.code });
    const copyBtn = el('button', { type: 'button', className: 'btn primary', textContent: 'Copy kode' });
    copyBtn.addEventListener('click', () => {
      navigator.clipboard?.writeText(item.code).then(() => toast('Kode disalin ke clipboard.'), () => toast('Gagal menyalin kode.'));
    });
    detail.replaceChildren(
      el('div', { className: 'tags' },
        el('span', { className: 'tag cat', textContent: SCRIPT_CATS[item.category] || item.category, dataset: { cat: item.category === 'forensik' ? 'forensics' : item.category } }),
        el('span', { className: 'tag', textContent: item.tier })),
      el('h2', { textContent: item.path }),
      el('p', { className: 'description', textContent: item.summary }),
      pre,
      el('div', { className: 'detail-actions' }, copyBtn));
  }

  function renderScripts() {
    const all = window.MINSTREL_SCRIPTS || [];
    const query = state.query.trim().toLowerCase();
    const items = all.filter((s) =>
      (scriptCat === 'all' || s.category === scriptCat)
      && (!query || s.path.toLowerCase().includes(query) || s.summary.toLowerCase().includes(query)));
    const catsEl = $('#script-categories');
    if (!catsEl) return;
    catsEl.replaceChildren(...Object.entries(SCRIPT_CATS).map(([key, label]) => {
      const count = key === 'all' ? all.length : all.filter((s) => s.category === key).length;
      const b = chip('script-cat', key, label, count);
      b.setAttribute('aria-pressed', String(key === scriptCat));
      b.addEventListener('click', () => { scriptCat = key; renderScripts(); });
      return b;
    }));
    const listEl = $('#script-list');
    listEl.replaceChildren(...(items.length ? items.map((s) => {
      const row = el('button', { type: 'button', className: 'row', dataset: { cat: s.category === 'forensik' ? 'forensics' : s.category }, 'aria-current': String(s.id === scriptSelected) },
        el('span', { className: 'dot' }),
        el('span', {}, el('strong', { textContent: s.name }), el('small', { textContent: `${s.category}/${s.tier}` })));
      row.addEventListener('click', () => { scriptSelected = s.id; renderScripts(); });
      return row;
    }) : [el('div', { className: 'empty' }, el('p', { textContent: 'Tidak ada script yang cocok.' }))]));
    renderScriptDetail(items);
  }

  function render() {
    if (state.view === 'home') renderHome();
    if (state.view === 'script') renderScripts();
  }

  function route() {
    const view = ['script', 'tools', 'settings'].includes(location.hash.slice(1)) ? location.hash.slice(1) : 'home';
    state.view = view;
    $$('.view').forEach((node) => { node.hidden = node.id !== `view-${view}`; });
    $$('nav a').forEach((link) => {
      if (link.hash === `#${view}`) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
    render();
    if (view === 'home') field.show();
  }

  function go(view) {
    if (location.hash === `#${view}`) route();
    else location.hash = view;
  }

  /* ---------- Settings and window ---------- */

  function applySettings() {
    const { theme, motion } = state.settings;
    if (theme === 'system') delete document.documentElement.dataset.theme;
    else document.documentElement.dataset.theme = theme;
    $$('[data-action="theme"]').forEach((node) => node.setAttribute('aria-pressed', String(node.dataset.value === theme)));
    $('#motion').checked = motion;
    field.setMotion(motion);
  }

  function showFullscreen(active) {
    state.fullscreen = active;
    $('[data-action="fullscreen"]').setAttribute('aria-pressed', String(active));
  }

  async function toggleFullscreen() {
    if (desktop) showFullscreen(await api.toggle_fullscreen());
    else if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen().catch(() => toast('Fullscreen is not available here.'));
  }

  // Sizes are CSS pixels, which is what the desktop shell expects on scaled displays.
  async function resizeWindow(width, height) {
    if (!desktop) return toast('Window sizing is available in the desktop app.');
    if (state.fullscreen) await toggleFullscreen();
    const w = Math.min(width, screen.availWidth);
    const h = Math.min(height, screen.availHeight);
    const x = (screen.availLeft ?? 0) + Math.max(0, (screen.availWidth - w) / 2);
    const y = (screen.availTop ?? 0) + Math.max(0, (screen.availHeight - h) / 2);
    await api.resize(w, h, x, y);
    return toast(`Window set to ${Math.round(w)} × ${Math.round(h)}.`);
  }

  /* ---------- Editing ---------- */

  function openEditor(challenge) {
    const dialog = $('#editor');
    const form = $('form', dialog);
    const fields = form.elements;
    form.reset();
    dialog.dataset.id = challenge?.id ?? '';
    $('#editor-title').textContent = challenge ? 'Edit challenge' : 'New challenge';
    fields.namedItem('name').value = challenge?.name ?? '';
    fields.namedItem('category').value = challenge?.category ?? (state.category === 'all' ? 'web' : state.category);
    fields.namedItem('difficulty').value = challenge?.difficulty ?? 'Medium';
    fields.namedItem('points').value = challenge?.points || '';
    fields.namedItem('description').value = challenge?.description ?? '';
    dialog.showModal();
    fields.namedItem('name').focus();
  }

  function submitEditor(event) {
    event.preventDefault();
    const dialog = $('#editor');
    const existing = state.challenges.find((c) => c.id === dialog.dataset.id);
    const next = normalize({ ...existing, ...Object.fromEntries(new FormData(event.target)), id: existing?.id });
    if (!next) return toast('Give the challenge a name.');
    if (existing) Object.assign(existing, next);
    else state.challenges.unshift(next);
    state.selected = next.id;
    if (!visible().some((c) => c.id === next.id)) clearFilters();
    dialog.close();
    save();
    go('challenges');
    return toast(existing ? 'Challenge updated.' : 'Challenge added.');
  }

  function confirmDelete(title, message) {
    const dialog = $('#confirm');
    $('h2', dialog).textContent = title;
    $('p', dialog).textContent = message;
    dialog.returnValue = '';
    dialog.showModal();
    return new Promise((resolve) => {
      dialog.addEventListener('close', () => resolve(dialog.returnValue === 'ok'), { once: true });
    });
  }

  function clearFilters() {
    state.query = '';
    state.category = 'all';
    state.status = 'all';
    $('#search').value = '';
  }

  async function exportData() {
    const text = JSON.stringify({ app: 'Minstrel.io', version: 1, challenges: state.challenges }, null, 2);
    if (desktop) {
      const path = await api.export_data(text);
      if (path) toast(`Exported to ${path}`);
      return;
    }
    const url = URL.createObjectURL(new Blob([text], { type: 'application/json' }));
    el('a', { href: url, download: 'minstrel-challenges.json' }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  // Import merges by id: matching challenges are updated, new ones are added.
  async function importData(event) {
    const [file] = event.target.files;
    event.target.value = '';
    if (!file) return;
    try {
      const raw = JSON.parse(await file.text());
      const incoming = (Array.isArray(raw) ? raw : raw.challenges).map(normalize).filter(Boolean);
      if (!incoming.length) throw new Error('No challenges found');
      const byId = new Map(state.challenges.map((c) => [c.id, c]));
      incoming.forEach((c) => byId.set(c.id, c));
      state.challenges = [...byId.values()];
      save();
      render();
      toast(`Imported ${plural(incoming.length, 'challenge')}.`);
    } catch (error) {
      console.error(error);
      toast('That file does not contain Minstrel.io challenges.');
    }
  }

  const actions = {
    new: () => openEditor(),
    edit: () => openEditor(current()),
    close: (node) => node.closest('dialog').close(),
    select: (node) => {
      state.selected = node.dataset.value;
      renderChallenges();
      $(`.row[data-value="${CSS.escape(state.selected)}"]`)?.focus();
    },
    category: (node) => {
      state.category = node.dataset.value;
      renderChallenges();
    },
    'open-category': (node) => {
      const val = node.dataset.value === 'forensics' ? 'forensik' : node.dataset.value;
      scriptCat = Object.hasOwn(SCRIPT_CATS, val) ? val : 'all';
      go('script');
    },
    status: (node) => {
      state.status = node.dataset.value;
      renderChallenges();
    },
    'clear-filters': () => {
      clearFilters();
      renderChallenges();
    },
    'toggle-solved': () => {
      const c = current();
      c.solved = !c.solved;
      save();
      renderChallenges();
      toast(c.solved ? 'Marked as solved.' : 'Challenge reopened.');
    },
    delete: async () => {
      const c = current();
      if (!await confirmDelete('Delete challenge?', `“${c.name}” and its notes will be removed.`)) return;
      state.challenges = state.challenges.filter((other) => other !== c);
      save();
      renderChallenges();
      toast('Challenge deleted.');
    },
    'delete-all': async () => {
      if (!state.challenges.length) return toast('There is nothing to delete.');
      if (!await confirmDelete('Delete all challenges?', 'Every challenge and note will be removed. Export first if you want a copy.')) return;
      state.challenges = [];
      save();
      toast('All challenges deleted.');
    },
    theme: (node) => {
      state.settings.theme = node.dataset.value;
      applySettings();
      save();
    },
    fullscreen: () => toggleFullscreen(),
    maximize: async () => {
      if (state.fullscreen) await toggleFullscreen();
      await api.maximize();
    },
    preset: (node) => resizeWindow(...node.dataset.value.split('x').map(Number)),
    export: () => exportData(),
    import: () => $('#import-file').click(),
  };

  function onKeyDown(event) {
    const typing = event.target.matches('input:not([type="checkbox"]), textarea, select');
    const search = $('#search');
    if (event.key === 'F11' && desktop) {
      event.preventDefault();
      toggleFullscreen();
      return;
    }
    if ($('dialog[open]')) return;
    if ((event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey)) || (event.key === '/' && !typing)) {
      event.preventDefault();
      search.focus();
      search.select();
    } else if (event.key === 'Escape') {
      if (state.fullscreen && !typing) toggleFullscreen();
      else event.target.blur();
    } else if (state.view === 'challenges' && ['ArrowUp', 'ArrowDown'].includes(event.key) && (!typing || event.target === search)) {
      const items = visible();
      if (!items.length) return;
      event.preventDefault();
      const step = event.key === 'ArrowDown' ? 1 : -1;
      const index = items.findIndex((c) => c.id === state.selected);
      state.selected = items[Math.min(items.length - 1, Math.max(0, index + step))].id;
      renderChallenges();
      const row = $('.row[aria-current="true"]');
      row.scrollIntoView({ block: 'nearest' });
      if (event.target !== search) row.focus();
    } else if (event.key.toLowerCase() === 'n' && !typing && !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault();
      openEditor();
    }
  }

  /* ---------- Start ---------- */

  async function boot() {
    if (desktop) api = window.pywebview.api;
    document.documentElement.classList.toggle('desktop', desktop);
    field = window.createDotField($('#field'), $('#view-home'));
    try {
      await load();
      state.ready = true;
    } catch (error) {
      console.error(error);
      state.settings = normalizeSettings();
      toast('Your data could not be loaded, so nothing will be saved.');
    }

    const form = $('#editor form');
    form.elements.namedItem('category').append(...Object.entries(CATEGORIES).map(([value, textContent]) => el('option', { value, textContent })));
    form.elements.namedItem('difficulty').append(...DIFFICULTIES.map((value) => el('option', { value, textContent: value })));
    $('#presets').append(...PRESETS.map(([w, h]) =>
      el('button', { type: 'button', className: 'chip', textContent: `${w} × ${h}`, dataset: { action: 'preset', value: `${w}x${h}` } })));

    document.addEventListener('click', (event) => {
      const node = event.target.closest('[data-action]');
      if (node && actions[node.dataset.action]) actions[node.dataset.action](node);
    });
    document.addEventListener('keydown', onKeyDown);
    document.addEventListener('fullscreenchange', () => showFullscreen(Boolean(document.fullscreenElement)));
    form.addEventListener('submit', submitEditor);
    $('#size-form').addEventListener('submit', (event) => {
      event.preventDefault();
      const size = new FormData(event.target);
      resizeWindow(Number(size.get('width')), Number(size.get('height')));
    });
    $('#import-file').addEventListener('change', importData);
    $('#motion').addEventListener('change', (event) => {
      state.settings.motion = event.target.checked;
      applySettings();
      save();
    });
    $('#search').addEventListener('input', (event) => {
      state.query = event.target.value;
      if (state.view === 'script') renderScripts();
      else go('script');
    });
    window.addEventListener('hashchange', route);

    applySettings();
    route();

    if (desktop) {
      const info = await api.info();
      $('#data-path').textContent = `Saved on this computer in ${info.data_path}`;
      // Small or heavily scaled screens: fill the screen instead of overflowing it.
      if (window.outerWidth > screen.availWidth || window.outerHeight > screen.availHeight) await api.maximize();
    }
    document.documentElement.dataset.ready = desktop ? 'desktop' : 'browser';
  }

  if (!desktop || window.pywebview?.api?.load) boot();
  else window.addEventListener('pywebviewready', boot, { once: true });
})();
