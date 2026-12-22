// The home-screen dot field, after antigravity.google. It only animates while
// something is moving (intro or pointer), so an idle window costs no CPU.
window.createDotField = (canvas, host) => {
  'use strict';

  const context = canvas.getContext('2d');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const smooth = (from, to, value) => {
    const t = Math.min(1, Math.max(0, (value - from) / (to - from)));
    return t * t * (3 - 2 * t);
  };
  const pointer = { x: -1e4, y: -1e4 };
  let dots = [];
  let colors = {};
  let width = 0;
  let height = 0;
  let frame = 0;
  let started = -1e6;
  let motion = true;

  const animated = () => motion && !reducedMotion.matches;

  function readColors() {
    const dark = document.documentElement.dataset.theme === 'dark'
      || (!document.documentElement.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
    colors = dark
      ? { base: '#1fd698', deep: '#0ea372', accent: '#31edae' }
      : { base: '#00c982', deep: '#08875b', accent: '#31edae' };
  }

  function layout() {
    if (!host.clientWidth || !host.clientHeight) return false;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);

    // Rays of dots around an empty ellipse that keeps the headline clear.
    const centerX = width / 2;
    const centerY = height / 2;
    const clearX = Math.min(width * 0.4, 500);
    const clearY = Math.min(height * 0.4, 300);
    const stretch = Math.max(1, width / height);
    const reach = Math.hypot(centerX / stretch, centerY);
    const rays = 56;
    dots = [];
    for (let radius = 90, ring = 0; radius < reach; radius += 24, ring += 1) {
      for (let ray = 0; ray < rays; ray += 1) {
        const angle = (ray / rays) * Math.PI * 2 + ring * 0.018;
        const x = centerX + Math.cos(angle) * radius * stretch;
        const y = centerY + Math.sin(angle) * radius;
        if (x < 0 || x > width || y < 0 || y > height) continue;
        const distance = Math.hypot((x - centerX) / clearX, (y - centerY) / clearY);
        const alpha = smooth(0.95, 1.5, distance) * (1 - 0.5 * smooth(1.6, 2.4, distance));
        if (alpha < 0.04) continue;
        const wave = Math.sin(angle * 3 + ring * 0.55);
        const tone = wave > 0.8 ? 'accent' : wave < -0.93 ? 'deep' : 'base';
        dots.push({ x, y, alpha, tone, size: 0.9 + Math.min(1.2, distance * 0.5), dx: 0, dy: 0 });
      }
    }
    return true;
  }

  function paint(now) {
    frame = 0;
    const progress = animated() ? Math.min(1, Math.max(0, (now - started) / 1100)) : 1;
    const ease = 1 - (1 - progress) ** 3;
    let moving = progress < 1;
    context.clearRect(0, 0, width, height);
    for (const dot of dots) {
      const awayX = dot.x - pointer.x;
      const awayY = dot.y - pointer.y;
      const gap = Math.hypot(awayX, awayY);
      const force = gap < 140 && animated() ? (1 - gap / 140) ** 2 : 0;
      const targetX = force ? (awayX / (gap || 1)) * force * 26 : 0;
      const targetY = force ? (awayY / (gap || 1)) * force * 26 : 0;
      dot.dx += (targetX - dot.dx) * 0.14;
      dot.dy += (targetY - dot.dy) * 0.14;
      if (Math.abs(targetX - dot.dx) > 0.05 || Math.abs(targetY - dot.dy) > 0.05) moving = true;

      const pull = 0.82 + 0.18 * ease;
      const x = width / 2 + (dot.x - width / 2) * pull + dot.dx;
      const y = height / 2 + (dot.y - height / 2) * pull + dot.dy;
      context.globalAlpha = Math.min(1, dot.alpha * ease + force);
      context.fillStyle = force > 0.2 ? colors.accent : colors[dot.tone];
      context.beginPath();
      context.arc(x, y, dot.size + force * 1.8, 0, Math.PI * 2);
      context.fill();
    }
    if (moving && animated()) wake();
  }

  function wake() {
    if (!frame && dots.length && !host.hidden) frame = requestAnimationFrame(paint);
  }

  function redraw(withIntro = false) {
    cancelAnimationFrame(frame);
    frame = 0;
    if (host.hidden || !layout()) return;
    readColors();
    if (withIntro) started = performance.now();
    paint(performance.now());
  }

  host.addEventListener('pointermove', (event) => {
    const box = canvas.getBoundingClientRect();
    pointer.x = event.clientX - box.left;
    pointer.y = event.clientY - box.top;
    wake();
  });
  host.addEventListener('pointerleave', () => {
    pointer.x = pointer.y = -1e4;
    wake();
  });
  new ResizeObserver(() => redraw()).observe(canvas);
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => redraw());

  return {
    show: () => redraw(true),
    refresh: () => redraw(),
    setMotion(enabled) {
      motion = enabled;
      redraw();
    },
  };
};
