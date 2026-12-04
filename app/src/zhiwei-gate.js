(() => {
  'use strict';
  const gate = document.querySelector('#gateway');
  if (!gate) return;
  const main = document.querySelector('#main');
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const links = [...gate.querySelectorAll('.zw-orb-link')];
  const skip = gate.querySelector('.zw-gate-skip');
  const replay = gate.querySelector('.zw-gate-replay');
  const status = gate.querySelector('.zw-gate-status');
  const orbits = gate.querySelector('.zw-gate-orbits');
  const footer = gate.querySelector('.zw-gate-footer');
  const canvas = gate.querySelector('canvas');
  const context = canvas.getContext('2d');
  const ticks = gate.querySelector('.zw-optic-ticks');
  let previous = /^#s[1-5]$/.test(location.hash) ? location.hash : '#s1';
  let introTimer = 0, frame = 0, lastFrame = 0, introElapsed = 0, lastTime = 0;
  let token = 0, flight = null, flightAnimation = null, pointerFrame = 0;
  let width = 0, height = 0, centerX = 0, centerY = 0, particles = [];
  const sceneEl = gate.querySelector('.zw-gate-scene');
  let focusOnArrival = false;
  let destination = previous;
  const safePush = hash => { try { history.pushState(null, '', hash); } catch (e) { location.hash = hash; } };
  for (let index = 0; index < 96; index++) {
    const angle = index / 96 * Math.PI * 2;
    const length = index % 8 === 0 ? 11 : index % 4 === 0 ? 6 : 3;
    const tick = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    tick.setAttribute('d', `M${Math.cos(angle) * (210 - length)} ${Math.sin(angle) * (210 - length)}L${Math.cos(angle) * 210} ${Math.sin(angle) * 210}`);
    ticks.append(tick);
  }
  function section(hash) {
    return /^#s[1-5]$/.test(hash) ? document.getElementById(hash.slice(1)) : null;
  }
  function cancelFlight() {
    token++;
    flightAnimation?.cancel();
    flight?.remove();
    flightAnimation = null;
    flight = null;
    gate.removeAttribute('aria-busy');
  }
  function finishIntro() {
    clearTimeout(introTimer);
    gate.classList.remove('from-prologue');
    gate.dataset.phase = 'idle';
    skip.hidden = true;
    replay.disabled = false;
    orbits.inert = false;
    footer.inert = false;
    status.textContent = '请选择一个光球，进入对应研究板块。';
    if (focusOnArrival || document.activeElement === skip) links[0].focus({preventScroll: true});
    focusOnArrival = false;
  }
  function playIntro(focus) {
    if (preference.matches) { finishIntro(); return; }
    clearTimeout(introTimer);
    gate.dataset.phase = 'idle';
    void gate.offsetWidth;
    gate.dataset.phase = 'intro';
    introElapsed = 0;
    focusOnArrival = focus;
    skip.hidden = false;
    replay.disabled = true;
    orbits.inert = true;
    footer.inert = true;
    if (focus) skip.focus({preventScroll: true});
    status.textContent = '正在聚焦研究现场，可以跳过开场。';
    introTimer = setTimeout(finishIntro, 1800);
  }
  function resizeField() {
    width = gate.clientWidth;
    height = gate.clientHeight;
    centerX = width * .5;
    centerY = (sceneEl ? sceneEl.offsetTop + (width <= 700 ? 105 : sceneEl.clientHeight * .453) : height * .45);
    const ratio = Math.min(devicePixelRatio || 1, 1.25);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context?.setTransform(ratio, 0, 0, ratio, 0, 0);
    particles = Array.from({length: width < 700 ? 45 : 90}, (_, index) => ({
      x: ((index * 373 + 137) % 997) / 997 * width,
      y: ((index * 211 + 53) % 991) / 991 * height,
      phase: index * 2.39996,
      bright: index % 9 === 0,
      radius: index % 9 === 0 ? 1.15 : .65
    }));
    drawField(performance.now());
  }
  function drawField(time) {
    if (!context) return;
    context.clearRect(0, 0, width, height);
    const intro = gate.dataset.phase === 'intro';
    const focus = intro ? Math.sin(Math.min(1, introElapsed / 1500) * Math.PI) : 0;
    const drift = preference.matches ? 0 : time * .0001;
    const ringR = Math.min(width * .14, 175);
    for (let pass = 0; pass < 2; pass++) {
      const wantBright = pass === 1;
      context.fillStyle = wantBright ? 'rgba(167, 166, 252, 0.432)' : 'rgba(178, 172, 206, 0.297)';
      context.beginPath();
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        if (p.bright !== wantBright) continue;
        const rx = p.x + Math.sin(drift + p.phase) * 10;
        const ry = p.y + Math.cos(drift * .7 + p.phase) * 8;
        const cx = focus ? rx + (centerX + Math.cos(p.phase) * ringR - rx) * focus : rx;
        const cy = focus ? ry + (centerY + Math.sin(p.phase) * ringR - ry) * focus : ry;
        context.moveTo(cx + p.radius, cy);
        context.arc(cx, cy, p.radius, 0, Math.PI * 2);
      }
      context.fill();
    }
  }
  function animate(time) {
    frame = 0;
    if (gate.hidden || document.hidden || preference.matches) return;
    const intro = gate.dataset.phase === 'intro';
    if (lastTime && intro) introElapsed += Math.min(time - lastTime, 80);
    lastTime = time;
    const interval = intro ? 28 : 50;
    if (time - lastFrame > interval) { drawField(time); lastFrame = time; }
    frame = requestAnimationFrame(animate);
  }
  function syncMotion() {
    cancelAnimationFrame(frame);
    frame = 0;
    lastTime = 0;
    gate.dataset.paused = String(document.hidden);
    if (!gate.hidden && !document.hidden && !preference.matches) frame = requestAnimationFrame(animate);
    else if (!gate.hidden) drawField(performance.now());
  }
  function open(play = false, focus = false) {
    cancelFlight();
    if (section(location.hash)) previous = location.hash;
    gate.hidden = false;
    main.inert = true;
    document.documentElement.classList.add('zw-gate-open');
    gate.scrollTop = 0;
    resizeField();
    if (play) playIntro(focus);
    else { focusOnArrival = focus; finishIntro(); }
    syncMotion();
  }
  function close() {
    clearTimeout(introTimer);
    gate.hidden = true;
    main.inert = false;
    document.documentElement.classList.remove('zw-gate-open');
    cancelAnimationFrame(frame);
    cancelAnimationFrame(pointerFrame);
    frame = 0;
    skip.hidden = true;
    gate.removeAttribute('aria-busy');
  }
  function arrive(hash, push = true) {
    previous = hash;
    if (push && location.hash !== hash) safePush(hash);
    close();
    const target = section(hash);
    target.scrollIntoView({behavior: 'instant', block: 'start'});
    const heading = target.querySelector('h1, h2');
    heading.tabIndex = -1;
    heading.focus({preventScroll: true});
    document.dispatchEvent(new CustomEvent('zhiwei:enter', {detail: {id: target.id}}));
  }
  async function enter(hash, origin) {
    if (!section(hash) || gate.dataset.phase === 'entering') return;
    clearTimeout(introTimer);
    skip.hidden = true;
    cancelFlight();
    const currentToken = token;
    gate.dataset.phase = 'entering';
    destination = hash;
    gate.setAttribute('aria-busy', 'true');
    status.textContent = '正在进入' + section(hash).querySelector('h1, h2').textContent;
    if (preference.matches || !Element.prototype.animate) { arrive(hash); return; }
    const rect = (origin?.querySelector('.zw-orb') || origin || gate).getBoundingClientRect();
    const centerX = rect.left + rect.width / 2, centerY = rect.top + rect.height / 2;
    flight = document.createElement('div');
    flight.className = 'zw-gate-flight';
    flight.style.setProperty('--tone', origin ? getComputedStyle(origin).getPropertyValue('--tone') || '155,134,242' : '155,134,242');
    flight.style.setProperty('--flight-x', centerX + 'px');
    flight.style.setProperty('--flight-y', centerY + 'px');
    document.body.append(flight);
    const cover = Math.hypot(Math.max(centerX, innerWidth - centerX), Math.max(centerY, innerHeight - centerY));
    try {
      flightAnimation = flight.animate([{clipPath: `circle(0px at ${centerX}px ${centerY}px)`}, {clipPath: `circle(${cover}px at ${centerX}px ${centerY}px)`}], {duration: 680, easing: 'cubic-bezier(.76,0,.24,1)', fill: 'forwards'});
      await flightAnimation.finished;
      if (currentToken !== token) return;
      arrive(hash);
      flightAnimation = flight.animate([{opacity: 1}, {opacity: 0}], {duration: 520, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'forwards'});
      await flightAnimation.finished;
    } catch (error) {
      if (currentToken === token) arrive(hash);
    } finally {
      if (currentToken === token) cancelFlight();
    }
  }
  links.forEach((link, index) => {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      enter(link.hash, link);
    });
    link.addEventListener('keydown', event => {
      const direction = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[event.key];
      if (!direction && event.key !== 'Home' && event.key !== 'End') return;
      event.preventDefault();
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? 4 : (index + direction + 5) % 5;
      links[next].focus();
    });
    let linkRect = null;
    link.addEventListener('pointerenter', () => { linkRect = link.getBoundingClientRect(); });
    link.addEventListener('pointermove', event => {
      if (event.pointerType !== 'mouse' || preference.matches || gate.dataset.phase !== 'idle') return;
      if (!linkRect) linkRect = link.getBoundingClientRect();
      const px = ((event.clientX - linkRect.left - linkRect.width / 2) * .08).toFixed(1) + 'px';
      const py = ((event.clientY - linkRect.top - linkRect.height / 2) * .08).toFixed(1) + 'px';
      cancelAnimationFrame(pointerFrame);
      pointerFrame = requestAnimationFrame(() => {
        link.style.setProperty('--orb-px', px);
        link.style.setProperty('--orb-py', py);
      });
    });
    link.addEventListener('pointerleave', () => {
      linkRect = null;
      cancelAnimationFrame(pointerFrame);
      link.style.removeProperty('--orb-px');
      link.style.removeProperty('--orb-py');
    });
  });
  document.addEventListener('click', event => {
    const anchor = event.target.closest('a');
    if (!anchor || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (anchor.matches('.brand')) {
      event.preventDefault();
      if (location.hash !== '#gateway') safePush('#gateway');
      open(false, true);
    } else if (!gate.hidden && anchor.matches('.deck-nav a, .zw-gate-start, .skip-link')) {
      event.preventDefault();
      cancelFlight();
      arrive(anchor.hash === '#main' ? '#s1' : anchor.hash);
    }
  });
  skip.addEventListener('click', finishIntro);
  replay.addEventListener('click', () => {
    const prologue = window.__zwPrologue;
    if (prologue && !preference.matches) { gate.dataset.phase = 'pre'; prologue.play(true); }
    else playIntro(true);
  });
  addEventListener('keydown', event => {
    if (gate.hidden || event.key !== 'Escape') return;
    event.preventDefault();
    if (gate.dataset.phase === 'intro') finishIntro();
    else { cancelFlight(); arrive(previous); }
  });
  addEventListener('hashchange', () => {
    if (location.hash === '#gateway' || (!location.hash && !new URLSearchParams(location.search).has('chapter'))) open(false, true);
    else if (section(location.hash)) {
      cancelFlight();
      if (!gate.hidden) arrive(location.hash, false);
      previous = location.hash;
    }
  });
  addEventListener('resize', () => { if (!gate.hidden) resizeField(); }, {passive: true});
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && gate.dataset.phase === 'intro') finishIntro();
    syncMotion();
  });
  preference.addEventListener('change', () => {
    if (preference.matches && gate.dataset.phase === 'intro') finishIntro();
    if (preference.matches && gate.dataset.phase === 'entering') { cancelFlight(); arrive(destination); }
    syncMotion();
  });
  addEventListener('pagehide', () => { cancelFlight(); cancelAnimationFrame(frame); });
  addEventListener('pageshow', () => {
    if (!gate.hidden && gate.dataset.phase === 'entering') finishIntro();
    syncMotion();
  });
  /* 卷首题词交接：入口在题词下方就位，测出标题“知微”两字的位置交给题词，题词结束后再显示标题 */
  const gateTitle = gate.querySelector('#zw-gate-title');
  function beginHandoff() {
    gate.classList.add('from-prologue');
    gateTitle.style.opacity = '0';
    playIntro(false);
    try {
      const node = gateTitle.firstChild, cs = getComputedStyle(gateTitle);
      const ls = parseFloat(cs.letterSpacing) || 0, size = parseFloat(cs.fontSize);
      const out = [0, 1].map(i => {
        const range = document.createRange(); range.setStart(node, i); range.setEnd(node, i + 1);
        const b = range.getBoundingClientRect();
        return { x: b.left + (b.width - ls) / 2, y: b.top + b.height / 2, size, ok: b.width > 0 };
      });
      return out.every(t => t.ok) ? out : null;
    } catch (error) { return null; }
  }
  function afterPrologue(skipped) {
    gateTitle.style.opacity = '';
    if (skipped) finishIntro();
  }
  window.__zwGate = { beginHandoff, afterPrologue };
  if (location.hash === '#gateway' || (!location.hash && !new URLSearchParams(location.search).has('chapter'))) {
    const prologue = window.__zwPrologue;
    if (prologue && prologue.shouldPlay()) { open(false); gate.dataset.phase = 'pre'; prologue.play(false); }
    else open(!preference.matches);
  }
})();
