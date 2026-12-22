(() => {
  'use strict';

  const challenges = [
    { name: 'Ivory Study', category: 'WEB', difficulty: 'MEDIUM', description: 'Sample content for interface evaluation.' },
    { name: 'Golden Hour', category: 'CRYPTO', difficulty: 'EASY', description: 'Sample content for interface evaluation.' },
    { name: 'Blue Period', category: 'PWN', difficulty: 'HARD', description: 'Sample content for interface evaluation.' },
    { name: 'Line and Form', category: 'REV', difficulty: 'MEDIUM', description: 'Sample content for interface evaluation.' },
    { name: 'Quiet Morning', category: 'FORENSICS', difficulty: 'MEDIUM', description: 'Sample content for interface evaluation.' },
    { name: 'Starry Field', category: 'OSINT', difficulty: 'EASY', description: 'Sample content for interface evaluation.' },
  ];
  const pageMeta = {
    overview: { title: 'Overview' },
    solver: { title: 'Solver' },
    settings: { title: 'Settings' },
  };
  const state = { page: null, category: 'ALL', query: '', selected: 0, fullscreen: false, transitioning: false };
  let pendingPage = null;
  let toastTimer;
  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => [...document.querySelectorAll(selector)];
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setStatus(message, notify = false) {
    $('#status-message').textContent = message;
    if (notify) showToast(message);
  }

  function showToast(message) {
    const toast = $('#toast');
    toast.textContent = message;
    toast.classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('visible'), 2600);
  }

  function updateChrome(page) {
    $$('.nav-item').forEach((item) => {
      const active = item.dataset.page === page;
      item.classList.toggle('active', active);
      if (active) item.setAttribute('aria-current', 'page');
      else item.removeAttribute('aria-current');
    });
    document.title = `Minstrel.io - ${pageMeta[page].title}`;
  }

  async function navigate(page, instant = false) {
    if (!pageMeta[page]) return;
    if (state.transitioning) {
      pendingPage = page;
      return;
    }
    if (state.page === page) return;
    state.transitioning = true;
    const oldPage = state.page ? $(`#page-${state.page}`) : null;
    const newPage = $(`#page-${page}`);
    if (oldPage && !instant && !reducedMotion) {
      try {
        await oldPage.animate(
          [{ opacity: 1, transform: 'translateX(0)' }, { opacity: 0, transform: 'translateX(-22px)' }],
          { duration: 150, easing: 'ease-in', fill: 'forwards' },
        ).finished;
      } catch (_error) { /* Animation can be cancelled by a rapid navigation. */ }
    }
    if (oldPage && oldPage !== newPage) {
      oldPage.getAnimations().forEach((animation) => animation.cancel());
      oldPage.classList.remove('active');
    }
    newPage.classList.add('active');
    state.page = page;
    updateChrome(page);
    if (page === 'solver') renderChallenges();
    if (page === 'settings') {
      updateResolution();
      updateFullscreenUI();
    }
    $('#content').scrollTo({ top: 0, behavior: instant || reducedMotion ? 'auto' : 'smooth' });
    if (!instant && !reducedMotion) {
      try {
        await newPage.animate(
          [{ opacity: 0, transform: 'translateX(22px)' }, { opacity: 1, transform: 'translateX(0)' }],
          { duration: 260, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'both' },
        ).finished;
      } catch (_error) { /* The page remains visible if animation is interrupted. */ }
      newPage.getAnimations().forEach((animation) => animation.cancel());
    }
    state.transitioning = false;
    const next = pendingPage;
    pendingPage = null;
    if (next) navigate(next);
  }

  function filteredChallenges() {
    const query = state.query.toLowerCase();
    return challenges.map((challenge, index) => ({ ...challenge, index })).filter((challenge) => {
      const categoryMatch = state.category === 'ALL' || challenge.category === state.category;
      const queryMatch = !query || challenge.name.toLowerCase().includes(query) || challenge.category.toLowerCase().includes(query);
      return categoryMatch && queryMatch;
    });
  }

  function renderDetail() {
    const challenge = challenges[state.selected];
    $('#challenge-detail').innerHTML = `
      <div class="eyebrow">CHALLENGE BRIEF</div>
      <h3>${challenge.name}</h3>
      <div class="badges"><span class="badge">${challenge.category}</span><span class="badge secondary">${challenge.difficulty}</span></div>
      <p class="detail-description">${challenge.description}</p>
      <div class="detail-divider"></div>
      <span class="module-label">ABOUT THIS PREVIEW</span>
      <div class="module-card"><strong>Designed for your workflow.</strong><p>Sample content is used only to demonstrate layout and navigation.</p></div>`;
  }

  function renderChallenges() {
    const filtered = filteredChallenges();
    if (filtered.length && !filtered.some((challenge) => challenge.index === state.selected)) state.selected = filtered[0].index;
    $('#result-count').textContent = `${filtered.length} item${filtered.length === 1 ? '' : 's'}`;
    if (!filtered.length) {
      $('#challenge-list').innerHTML = '<div class="empty-state"><strong>No items match this filter.</strong><span>Try another category or clear the search field above.</span></div>';
      renderDetail();
      return;
    }
    $('#challenge-list').innerHTML = filtered.map((challenge) => {
      const selected = challenge.index === state.selected;
      return `<button class="challenge-row${selected ? ' selected' : ''}" type="button" data-index="${challenge.index}">
        <span class="challenge-copy"><strong>${challenge.name}</strong><small>${challenge.category}</small></span>
        <span class="challenge-meta"><span>${challenge.difficulty}</span><span>${selected ? 'Selected' : 'View'}</span></span>
      </button>`;
    }).join('');
    renderDetail();
  }

  function updateFullscreenUI() {
    const label = state.fullscreen ? 'Exit fullscreen' : 'Fullscreen';
    $('#fullscreen-button').textContent = label;
    $('#fullscreen-button').setAttribute('aria-pressed', String(state.fullscreen));
    $('#settings-fullscreen').textContent = state.fullscreen ? 'Exit fullscreen' : 'Enter fullscreen';
    document.body.classList.toggle('is-fullscreen', state.fullscreen);
  }

  async function toggleFullscreen() {
    if (!window.minstrel) {
      showToast('Fullscreen is available in the desktop app.');
      return;
    }
    try {
      state.fullscreen = Boolean(await window.minstrel.toggleFullscreen());
      updateFullscreenUI();
      setStatus(state.fullscreen ? 'Fullscreen enabled' : 'Windowed mode');
    } catch (error) {
      console.error(error);
      showToast('Fullscreen could not be changed.');
    }
  }

  function updateResolution() {
    const width = window.innerWidth;
    const height = window.innerHeight;
    $('#current-resolution').textContent = `${width} x ${height}`;
    if (document.activeElement !== $('#custom-width')) $('#custom-width').value = width;
    if (document.activeElement !== $('#custom-height')) $('#custom-height').value = height;
    $$('.preset-button').forEach((button) => button.classList.toggle('active', Number(button.dataset.width) === width && Number(button.dataset.height) === height));
  }

  async function resizeWindow(width, height) {
    width = Number(width);
    height = Number(height);
    if (!Number.isFinite(width) || !Number.isFinite(height) || width < 1100 || height < 700) {
      showToast('Minimum window size: 1100 x 700');
      return;
    }
    if (!window.minstrel) {
      showToast('Window resizing is available in the desktop app.');
      return;
    }
    try {
      await window.minstrel.resizeWindow(width, height);
      setStatus(`Window size: ${width} x ${height}`, true);
      setTimeout(updateResolution, 250);
    } catch (error) {
      console.error(error);
      showToast('Window size could not be changed.');
    }
  }

  async function useScreenSize() {
    if (!window.minstrel) {
      showToast('Screen size detection is available in the desktop app.');
      return;
    }
    try {
      const size = await window.minstrel.getScreenSize();
      await resizeWindow(size.width, size.height);
    } catch (error) {
      console.error(error);
      showToast('Screen size could not be detected.');
    }
  }

  document.addEventListener('click', (event) => {
    const target = event.target.closest('[data-page]');
    if (target) navigate(target.dataset.page);
  });
  $('#filter-chips').addEventListener('click', (event) => {
    const button = event.target.closest('[data-category]');
    if (!button) return;
    state.category = button.dataset.category;
    $$('.chip').forEach((chip) => chip.classList.toggle('active', chip === button));
    renderChallenges();
  });
  $('#challenge-list').addEventListener('click', (event) => {
    const row = event.target.closest('.challenge-row');
    if (!row) return;
    state.selected = Number(row.dataset.index);
    renderChallenges();
    setStatus(`Selected: ${challenges[state.selected].name}`);
  });
  $('#global-search').addEventListener('input', (event) => {
    state.query = event.target.value.trim();
    if (state.page === 'solver') renderChallenges();
  });
  $('#global-search').addEventListener('keydown', (event) => {
    if (event.key === 'Enter') {
      event.preventDefault();
      state.query = event.target.value.trim();
      navigate('solver');
      setStatus(state.query ? `Filter applied: ${state.query}` : 'Showing all items');
    }
  });
  $('#search-go').addEventListener('click', () => {
    state.query = $('#global-search').value.trim();
    navigate('solver');
  });
  $('#fullscreen-button').addEventListener('click', toggleFullscreen);
  $('#settings-fullscreen').addEventListener('click', toggleFullscreen);
  $('#screen-size').addEventListener('click', useScreenSize);
  $('#apply-size').addEventListener('click', () => resizeWindow($('#custom-width').value, $('#custom-height').value));
  [$('#custom-width'), $('#custom-height')].forEach((input) => input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') resizeWindow($('#custom-width').value, $('#custom-height').value);
  }));
  $$('.preset-button').forEach((button) => button.addEventListener('click', () => resizeWindow(button.dataset.width, button.dataset.height)));
  document.addEventListener('keydown', (event) => {
    if (event.key === 'F11') {
      event.preventDefault();
      toggleFullscreen();
    }
    if (event.key === 'Escape' && state.fullscreen) toggleFullscreen();
  });
  window.addEventListener('resize', updateResolution);

  renderChallenges();
  updateFullscreenUI();
  updateResolution();
  navigate(window.location.hash.slice(1) || 'overview', true);
})();
