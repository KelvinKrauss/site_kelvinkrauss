/* ── Capivara do Itajaí: a small runner game with the site's capybara ──
   Loaded only the first time someone clicks the capybara (js/alt.js), then opened with capyGame.open().
   She runs along the riverbank; Space, ↑, W or a tap jumps (hold for a higher jump). Rocks and logs end the run,
   grass tufts give +10. Everything is drawn on a 320 x 112 canvas scaled up with crisp pixels; the capybara frames
   are the same SVGs as the one in the black bar, turned into images. Text (score, messages) is HTML on top. ── */
(function () {
  const W = 320, H = 112, GROUND = 96;            // GROUND: the line her feet stand on
  const CX = 28;                                  // her left edge, in canvas px
  const GRAV = 1100, JUMP = -340, CUT = -140;     // px/s², start speed of a jump, speed kept when the key is let go early
  const START = 120, ACCEL = 4, TOP = 280;        // run speed in px/s, how much it grows per second, and its limit
  const BEST_KEY = 'capyBest';
  const en = () => document.documentElement.lang.startsWith('en');
  const T = {
    title: ['Capivara do Itajaí', 'Itajaí Capybara'],
    start: ['Espaço, ↑ ou toque para pular. Segure para pular mais alto.<br>Coma a grama e desvie das pedras e dos troncos.',
      'Space, ↑ or tap to jump. Hold to jump higher.<br>Eat the grass and dodge the rocks and logs.'],
    go: ['Começar', 'Start'],
    over: ['Ela tropeçou!', 'She tripped!'],
    again: ['Jogar de novo', 'Play again'],
    record: ['Novo recorde!', 'New record!'],
    paused: ['Pausado', 'Paused'],
    resume: ['Continuar', 'Resume'],
    pts: ['pontos', 'points'], best: ['recorde', 'best'], close: ['Fechar o jogo', 'Close the game'],
  };
  const t = k => T[k][en() ? 1 : 0];

  /* ── sprites ── */
  const src = document.getElementById('capy');
  const toImg = svg => { const i = new Image(); i.src = 'data:image/svg+xml,' + encodeURIComponent(new XMLSerializer().serializeToString(svg)); return i; };
  const pick = sel => src && src.querySelector(sel);
  const IMG = { base: pick('svg:first-child'), step: pick('svg.step'), shut: pick('svg.shut'), eat: pick('svg.eat1') };
  for (const k in IMG) IMG[k] = IMG[k] ? toImg(IMG[k]) : null;

  // small offscreen canvases for the props, drawn pixel by pixel once
  function sprite(w, h, paint) { const c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d'), w, h); return c; }
  const GRASS_MAP = ['.....L......', '..L..L...L..', '..L..LL..L..', '..LL.DL.LL..', 'L..L.DL.L..L',
    'LL.LDDL.LD.L', '.DLDD.DLDDLD', 'DDLDDLDDDLDD', 'DDDDDDDDDDDD', 'DDDDDDDDDDDD'];
  const GRASS = sprite(12, 10, (g) => GRASS_MAP.forEach((row, y) => [...row].forEach((ch, x) => {
    if (ch === '.') return; g.fillStyle = ch === 'L' ? '#7ddc6a' : '#2f9e44'; g.fillRect(x, y, 1, 1); })));
  // a rock: a dome, light on the upper left, darker on the right, dark outline
  const rock = (w, h) => sprite(w, h, (g) => {
    const inside = (x, y) => { const dx = (x + .5 - w / 2) / (w / 2), dy = (y + .5 - h) / h; return dx * dx + dy * dy <= 1; };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (!inside(x, y)) continue;
      const edge = !inside(x - 1, y) || !inside(x + 1, y) || !inside(x, y - 1) || y === h - 1;
      g.fillStyle = edge ? '#3b3f3c' : (x < w * .4 && y < h * .5) ? '#b7bfb9' : x > w * .72 ? '#6b726d' : '#8b938d';
      g.fillRect(x, y, 1, 1);
    }
  });
  const LOG = sprite(26, 8, (g) => {
    g.fillStyle = '#3a2010'; g.fillRect(1, 0, 25, 8);
    g.fillStyle = '#7a4a26'; g.fillRect(2, 1, 23, 6);
    g.fillStyle = '#5a3418'; [[6, 2, 5], [13, 4, 6], [19, 2, 4]].forEach(([x, y, l]) => g.fillRect(x, y, l, 1));
    g.fillStyle = '#c4844f'; g.fillRect(0, 1, 3, 6); g.fillStyle = '#93582f'; g.fillRect(1, 3, 1, 2);
  });
  const KINDS = [
    { img: rock(11, 8), from: 0 }, { img: rock(15, 11), from: 8 }, { img: LOG, from: 18 },
    { img: rock(11, 8), pair: true, from: 30 },
  ];

  /* ── the dialog ── */
  let dlg, stage, cv, ctx, msg, msgText, msgBtn, scoreEl, bestEl;
  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'game';
    dlg.setAttribute('aria-labelledby', 'game-t');
    dlg.innerHTML = '<div class="game-head"><strong id="game-t"></strong><span class="game-score"><b id="game-pts">0</b> <span data-k="pts"></span> · <span data-k="best"></span> <b id="game-best">0</b></span>' +
      '<button class="game-x" type="button">✕</button></div>' +
      '<div class="game-stage"><canvas width="' + W + '" height="' + H + '"></canvas>' +
      '<div class="game-msg"><p></p><button class="btn btn-green btn-sm" type="button"></button></div></div>';
    document.body.appendChild(dlg);
    cv = dlg.querySelector('canvas'); ctx = cv.getContext('2d'); ctx.imageSmoothingEnabled = false;
    msg = dlg.querySelector('.game-msg'); msgText = msg.querySelector('p'); msgBtn = msg.querySelector('button');
    scoreEl = dlg.querySelector('#game-pts'); bestEl = dlg.querySelector('#game-best');
    dlg.querySelector('.game-x').addEventListener('click', () => dlg.close());
    dlg.addEventListener('close', stop);
    msgBtn.addEventListener('click', e => { e.stopPropagation(); press(); release(); });
    stage = dlg.querySelector('.game-stage'); stage.tabIndex = -1;
    stage.addEventListener('pointerdown', e => { if (e.target === msgBtn) return; e.preventDefault(); press(); });
    stage.addEventListener('pointerup', release); stage.addEventListener('pointercancel', release);
    dlg.addEventListener('keydown', e => {
      if (!['Space', 'ArrowUp', 'KeyW'].includes(e.code) || e.target === msgBtn && state !== 'run') return;
      e.preventDefault(); if (!e.repeat) press();
    });
    dlg.addEventListener('keyup', e => { if (['Space', 'ArrowUp', 'KeyW'].includes(e.code)) release(); });
    document.addEventListener('visibilitychange', () => { if (document.hidden && state === 'run') pause(); });
  }
  function texts() {
    dlg.querySelector('#game-t').textContent = t('title');
    dlg.querySelectorAll('[data-k]').forEach(el => { el.textContent = t(el.dataset.k); });
    dlg.querySelector('.game-x').setAttribute('aria-label', t('close'));
  }
  function show(html, btn) { msgText.innerHTML = html; msgBtn.textContent = btn; msg.hidden = false; }

  /* ── the run ── */
  let state = 'ready', raf = 0, last = 0;
  let y, vy, holding, speed, dist, eaten, things, gap, frameT, scroll, best = +localStorage.getItem(BEST_KEY) || 0, chew = 0;
  function reset() {
    y = 0; vy = 0; holding = false; speed = START; dist = 0; eaten = 0; things = []; gap = 140; frameT = 0; scroll = 0; chew = 0;
  }
  const score = () => Math.floor(dist / 12) + eaten * 10;
  function press() {
    if (state !== 'run') {
      if (state !== 'paused') reset();
      state = 'run'; msg.hidden = true; stage.focus();             // the button hides, so the keys go to the stage
      cancelAnimationFrame(raf); last = performance.now(); raf = requestAnimationFrame(loop); return;
    }
    holding = true;
    if (y === 0) vy = JUMP;
  }
  function release() { holding = false; if (vy < CUT) vy = CUT; }
  function pause() { state = 'paused'; cancelAnimationFrame(raf); show(t('paused'), t('resume')); }
  function stop() { cancelAnimationFrame(raf); if (state === 'run') state = 'paused'; }

  function spawn() {
    const level = (speed - START) / ACCEL;                       // seconds of running, more or less
    const kinds = KINDS.filter(k => level >= k.from), k = kinds[(Math.random() * kinds.length) | 0];
    const x = W + 4;
    things.push({ type: 'block', img: k.img, x, w: k.img.width, h: k.img.height });
    if (k.pair) things.push({ type: 'block', img: k.img, x: x + k.img.width + 2, w: k.img.width, h: k.img.height });
    // grass: often high up over the obstacle (a reward for jumping), sometimes on the ground before it
    if (Math.random() < .55) {
      const high = Math.random() < .6;
      things.push({ type: 'grass', x: high ? x : x - 44 - Math.random() * 30, lift: high ? 38 + Math.random() * 10 : 0, w: 12, h: 10 });
    }
    const min = speed * .62, max = speed * 1.35;              // room between obstacles grows with the speed
    gap = min + Math.random() * (max - min) + (k.pair ? 20 : 0);
  }

  function loop(now) {
    const dt = Math.min(.033, (now - last) / 1000); last = now;
    // move
    speed = Math.min(TOP, speed + ACCEL * dt);
    const dx = speed * dt; dist += dx; scroll += dx; gap -= dx;
    if (gap <= 0) spawn();
    vy += GRAV * dt * (holding && vy < 0 ? .62 : 1);             // holding the key floats her a little longer
    y = Math.min(0, y + vy * dt);
    if (y === 0 && vy > 0) vy = 0;
    things.forEach(o => { o.x -= dx; });
    things = things.filter(o => o.x + o.w > -4 && !o.gone);
    if (chew > 0) chew -= dt;
    frameT += dt;
    // hits: a box a bit smaller than her drawn body, so near misses feel fair
    const top = GROUND - 28 + y;
    const me = { l: CX + 8, r: CX + 42, t: top + 8, b: top + 25 };
    for (const o of things) {
      const ot = o.type === 'grass' ? GROUND - o.h - o.lift : GROUND - o.h;
      const hit = me.r > o.x + 2 && me.l < o.x + o.w - 2 && me.b > ot + 2 && me.t < ot + o.h;
      if (!hit) continue;
      if (o.type === 'grass') { o.gone = true; eaten++; chew = .25; continue; }
      return over();
    }
    draw();
    const s = score(); if (scoreEl.textContent !== String(s)) scoreEl.textContent = s;
    raf = requestAnimationFrame(loop);
  }

  function over() {
    state = 'over'; holding = false;
    const s = score(), rec = s > best;
    scoreEl.textContent = s;
    if (rec) { best = s; localStorage.setItem(BEST_KEY, best); bestEl.textContent = best; }
    draw(true);
    show(t('over') + ' <b>' + s + '</b> ' + t('pts') + (rec ? '<br>' + t('record') : ''), t('again'));
  }

  /* ── drawing ── */
  const hill = x => 14 + 7 * Math.sin(x / 37) + 4 * Math.sin(x / 13 + 1) + 3 * Math.sin(x / 71 + 2);  // Blumenau's hills
  function draw(dead) {
    const g = ctx;
    g.fillStyle = '#dfe8e2'; g.fillRect(0, 0, W, H);                                         // sky
    g.fillStyle = '#f7f9f7'; [[30, 14, 22], [150, 9, 30], [255, 18, 18]].forEach(([x, cy, w]) => {   // clouds
      const cx = ((x - scroll * .05) % (W + 40) + W + 40) % (W + 40) - 30;
      g.fillRect(cx, cy, w, 3); g.fillRect(cx + 4, cy - 2, w - 10, 2);
    });
    for (let x = 0; x < W; x++) {                                                            // two layers of hills
      const far = hill(x + scroll * .12), near = hill((x + scroll * .3) * 1.6 + 400) * .8;
      g.fillStyle = '#c3d3c8'; g.fillRect(x, 66 - far - 10, 1, far + 12);
      g.fillStyle = '#9fbaa7'; g.fillRect(x, 70 - near, 1, near + 4);
    }
    g.fillStyle = '#5b9aa0'; g.fillRect(0, 72, W, 14);                                       // the river
    g.fillStyle = '#9cc9cc';
    for (let i = 0; i < 14; i++) { const x = ((i * 53 - scroll * .5) % W + W) % W; g.fillRect(x, 75 + (i % 4) * 3, 6 + (i % 3) * 3, 1); }
    g.fillStyle = '#4b8a3e'; g.fillRect(0, 86, W, 2);                                        // the bank
    g.fillStyle = '#7ddc6a'; g.fillRect(0, 88, W, 8);
    g.fillStyle = '#2f9e44'; for (let x = -(scroll % 8); x < W; x += 8) g.fillRect(x, 88, 2, 2);
    g.fillStyle = '#8a5a3b'; g.fillRect(0, GROUND, W, H - GROUND);                           // the path she runs on
    g.fillStyle = '#6b4329'; for (let x = -(scroll % 14); x < W; x += 14) g.fillRect(x, GROUND + 6, 3, 1), g.fillRect(x + 7, GROUND + 11, 2, 1);
    for (const o of things) {
      const oy = o.type === 'grass' ? GROUND - o.h - o.lift : GROUND - o.h;
      g.drawImage(o.type === 'grass' ? GRASS : o.img, Math.round(o.x), oy);
    }
    // her: two walking frames on the ground, one in the air, mouth down for a moment after a bite, eyes shut when she trips
    const step = y === 0 && !dead && Math.floor(frameT * speed / 14) % 2 === 1;
    const img = chew > 0 && IMG.eat ? IMG.eat : step && IMG.step ? IMG.step : IMG.base;
    const py = Math.round(GROUND - 28 + y);
    if (img && img.complete) g.drawImage(img, CX, py);
    if (dead && IMG.shut && IMG.shut.complete) g.drawImage(IMG.shut, CX, py);
  }

  window.capyGame = {
    open() {
      if (!dlg) build();
      texts(); bestEl.textContent = best;
      if (state === 'run') state = 'paused';
      if (state === 'ready') { reset(); show(t('start'), t('go')); }
      else if (state === 'paused') show(t('paused'), t('resume'));
      dlg.showModal();
      Promise.all(Object.values(IMG).filter(Boolean).map(i => i.decode().catch(() => {}))).then(() => draw(state === 'over'));
      msgBtn.focus();
    },
  };
})();
