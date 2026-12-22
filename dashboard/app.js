(function () {
  // Only the PW1 launcher opts in; ordinary browser viewports stay responsive.
  if (/(?:[?&])kindleFullScreen=1(?:&|$)/.test(window.location.search)) {
    document.documentElement.className += ' kindle-fullscreen';
    function fitKindleScreen() {
      var footer = document.getElementsByTagName('footer')[0];
      // PW1 Mesquite can retain a shorter viewport after the status bar is hidden.
      // Size the panel to the physical display ratio instead of that stale viewport.
      if (/Kindle|armv7l/i.test(navigator.userAgent)) {
        var width = window.innerWidth || document.documentElement.clientWidth;
        var panel = document.getElementsByTagName('main')[0];
        var height = Math.round(width * 1024 / 758) + 'px';
        if (panel.style.height !== height) { panel.style.height = height; }
        if (panel.style.bottom !== 'auto') { panel.style.bottom = 'auto'; }
        if (footer.style.position !== 'absolute') { footer.style.position = 'absolute'; }
      }
      var area = document.getElementById('lights'), bottom = footer.offsetHeight + 'px';
      if (area.style.bottom !== bottom) { area.style.bottom = bottom; }
    }
    fitKindleScreen();
    window.addEventListener('resize', fitKindleScreen, false);
    window.addEventListener('load', fitKindleScreen, false);
    setTimeout(fitKindleScreen, 1500);
  }
  var nativeTargets = [], nativeActive = null, nativePaintTimer = null;
  var paths = {
    moon: '<path d="M16 3A14 14 0 1 0 30 21 12 12 0 0 1 16 3Z"/><path d="m26 3 1.7 4.3L32 9l-4.3 1.7L26 15l-1.7-4.3L20 9l4.3-1.7Z" stroke-width="1.8"/>',
    sun: '<circle cx="16" cy="16" r="6"/><path d="M16 1v4m0 22v4M1 16h4m22 0h4M5 5l3 3m16 16 3 3M5 27l3-3M24 8l3-3"/>',
    bed: '<path d="M2 28V16q0-3 3-3h22q3 0 3 3v12M2 25h28M5 13V6q0-2 2-2h18q2 0 2 2v7M16 4v9"/>',
    lamp: '<path d="M11 4h12l6 16H5L11 4ZM17 20v10M10 30h14"/>'
  };
  function icon(name) { return '<svg class="icon" aria-hidden="true" viewBox="0 0 34 34" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">' + paths[name] + '</svg>'; }
  function text(node, value) { if (node.textContent !== undefined) { if (node.textContent !== value) { node.textContent = value; } } else if (node.innerText !== value) { node.innerText = value; } }
  // Set the position directly on touch, including a single tap anywhere on the bar.
  function touchSlider(input, paint, start, finish, cancel) {
    nativeTargets.push({input: input, paint: paint, start: start, finish: finish, cancel: cancel});
    function position(event) {
      var touch = event.touches[0] || event.changedTouches[0];
      var rect = input.getBoundingClientRect();
      var low = parseInt(input.min, 10), high = parseInt(input.max, 10);
      var ratio = Math.max(0, Math.min(1, (touch.clientX - rect.left) / (rect.right - rect.left)));
      input.value = Math.round(low + ratio * (high - low)); paint();
    }
    input.addEventListener('touchstart', function (event) {
      if (input.disabled) { return; } event.preventDefault(); start(); position(event);
    }, false);
    input.addEventListener('touchmove', function (event) {
      if (input.disabled) { return; } event.preventDefault(); position(event);
    }, false);
    input.addEventListener('touchend', function (event) {
      if (input.disabled) { return; } event.preventDefault(); position(event); finish();
    }, false);
    input.addEventListener('touchcancel', function () { cancel(); }, false);
  }
  var screenToggle = document.getElementById('screen-brightness-toggle');
  var screenPopover = document.getElementById('screen-brightness-popover');
  var screenSlider = document.getElementById('screen-brightness-slider');
  var screenFill = screenPopover.querySelector('.slider-fill');
  screenToggle.innerHTML = icon('sun'); screenFill.innerHTML = icon('sun');
  for (var st = 1; st < 10; st++) {
    var tickMark = document.createElement('i'); tickMark.style.left = st * 10 + '%';
    screenPopover.querySelector('.slider-ticks').appendChild(tickMark);
  }
  function paintScreenSlider() {
    var shell = screenPopover.querySelector('.slider-shell'), minimum = shell.offsetHeight || 48;
    screenFill.style.width = Math.round(minimum + (screenSlider.value / 24) * Math.max(0, shell.clientWidth - minimum)) + 'px';
  }
  var screenOpen = false, screenDragging = false, screenSubmitted = null;
  function closeScreen() { screenOpen = false; screenPopover.style.display = 'none'; screenToggle.setAttribute('aria-expanded', 'false'); }
  screenToggle.onclick = function () {
    screenOpen = !screenOpen; screenPopover.style.display = screenOpen ? 'block' : 'none';
    screenToggle.setAttribute('aria-expanded', screenOpen ? 'true' : 'false');
    if (screenOpen) { paintScreenSlider(); }
  };
  document.getElementById('screen-brightness-close').onclick = closeScreen;
  document.addEventListener('click', function (event) {
    if (screenOpen && !screenPopover.contains(event.target) && !screenToggle.contains(event.target)) { closeScreen(); }
  }, false);
  document.addEventListener('keydown', function (event) { if (event.keyCode === 27) { closeScreen(); screenToggle.focus(); } }, false);
  function commitScreen() {
    screenDragging = false;
    var level = parseInt(screenSlider.value, 10);
    if (level === screenSubmitted || !lightController.canScreen()) { return; }
    screenSubmitted = level; lightController.setFrontlight(level);
  }
  screenSlider.oninput = paintScreenSlider;
  screenSlider.onmousedown = function () { screenDragging = true; };
  screenSlider.onchange = function () { if (!screenDragging) { commitScreen(); } };
  document.addEventListener('mouseup', function () { if (screenDragging && !nativeActive) { commitScreen(); } }, false);
  touchSlider(screenSlider, paintScreenSlider, function () { screenDragging = true; }, commitScreen,
    function () { screenDragging = false; update(); });
  window.addEventListener('resize', paintScreenSlider, false);
  var container = document.getElementById('lights'), views = {}, page = 0, layout = '';
  function turn(delta) {
    window.nativePanCancel();
    page += delta;
    update();
  }
  document.getElementById('prev').onclick = function () { turn(-1); };
  document.getElementById('next').onclick = function () { turn(1); };
  function setDisabled(node, value) { if (node.disabled !== value) { node.disabled = value; } }
  function update() {
    var frontlight = lightController.getFrontlight();
    setDisabled(screenSlider, !lightController.canScreen());
    if (!screenDragging && !lightController.isScreenBusy() && frontlight !== null) {
      screenSlider.value = frontlight; screenSubmitted = frontlight;
      if (screenOpen) { paintScreenSlider(); }
    }
    text(document.getElementById('screen-brightness-message'), lightController.getScreenMessage());
    var battery = lightController.getBattery();
    text(document.getElementById('kindle-battery'), battery === null ? '—%' : battery + '%');
    var state = lightController.getLights(), j, light, view;
    var count = Math.ceil(state.length / 2);
    page = Math.max(0, Math.min(page, count - 1));
    var visible = state.slice(page * 2, page * 2 + 2);
    var key = JSON.stringify([page, count, visible.map(function (item) { return [item.id, item.name]; })]);
    if (layout !== key) {
      layout = key;
      container.innerHTML = '';
      views = {};
      nativeTargets = nativeTargets.filter(function (target) { return target.input === screenSlider; });
      visible.forEach(build);
      document.getElementById('pages').style.display = count > 1 ? 'block' : 'none';
      text(document.getElementById('page-number'), (page + 1) + ' / ' + count);
      setDisabled(document.getElementById('prev'), page === 0);
      setDisabled(document.getElementById('next'), page + 1 >= count);
    }
    state = visible;
    for (j = 0; j < state.length; j++) {
      light = state[j]; view = views[light.id];
      var sectionClass = 'light' + (light.on ? ' is-on' : '');
      if (view.section.className !== sectionClass) { view.section.className = sectionClass; }
      text(view.status, light.available ? (light.on ? 'ON' : 'OFF') : 'OFFLINE');
      if (view.lastOn !== light.on || view.lastAvailable !== light.available) {
        view.power.innerHTML = '<span class="toggle-state">' + (light.available ? (light.on ? 'ON' : 'OFF') : 'OFFLINE') + '</span><i class="toggle-track" aria-hidden="true"><b class="toggle-thumb"></b></i>';
        view.lastOn = light.on; view.lastAvailable = light.available;
      }
      view.power.className = 'power light-toggle' + (light.available && light.on ? ' toggle-on' : '') + (!light.available ? ' toggle-offline' : '');
      view.power.setAttribute('role', 'switch');
      view.power.setAttribute('aria-checked', light.available && light.on ? 'true' : 'false');
      view.power.setAttribute('aria-label', light.name + (light.available ? ' power' : ' unavailable'));
      if (!view.dragging && !lightController.isBusy()) {
        text(view.level, light.available && light.brightness !== null ? light.brightness + '%' : '—');
        if (light.available && light.brightness !== null && !lightController.isBusy()) {
          view.slider.value = light.brightness;
          view.lastSubmitted = parseInt(view.slider.value, 10);
          view.paintSlider();
        }
      }
      setDisabled(view.slider, !light.available || !lightController.canBrightness());
      for (var k = 0; k < view.buttons.length; k++) { setDisabled(view.buttons[k], !light.available || !lightController.canCommand()); }
      view.section.setAttribute('aria-busy', lightController.isBusy() ? 'true' : 'false');
    }
    setDisabled(document.getElementById('all-off'), !lightController.canCommand());
    setDisabled(document.getElementById('all-on'), !lightController.canCommand());
    var notice = document.getElementById('connection-status');
    text(notice, lightController.getMessage());
    var display = lightController.getMessage() ? 'block' : 'none';
    if (notice.style.display !== display) { notice.style.display = display; }
  }
  function build(light) {
    var section = document.createElement('section');
    section.className = 'light';
    section.innerHTML = '<div class="light-heading"><h2>' + icon(light.icon) + '<span></span></h2><span class="status"><span class="dot"></span><span class="status-text"></span></span></div><button type="button" class="power">' + icon('moon') + '<span class="button-label"></span></button><div class="brightness"><span class="level" aria-live="polite"></span><div class="slider-shell"><div class="slider-ticks" aria-hidden="true"></div><div class="slider-fill" aria-hidden="true">' + icon('sun') + '</div><input class="brightness-slider" type="range" min="10" max="100" step="1" value="10"></div></div>';
    container.appendChild(section);
    var spans = section.getElementsByTagName('span'), buttons = section.getElementsByTagName('button');
    text(spans[0], light.name);
    views[light.id] = { section: section, status: spans[3], power: buttons[0], buttons: buttons, level: spans[5] };
    var view = views[light.id];
    view.slider = section.getElementsByTagName('input')[0];
    view.slider.setAttribute('aria-label', light.name + ' brightness percent');
    view.dragging = false;
    var shell = section.querySelector('.slider-shell'), fill = section.querySelector('.slider-fill');
    var ticks = section.querySelector('.slider-ticks');
    for (var tick = 1; tick < 10; tick++) {
      var mark = document.createElement('i'); mark.style.left = (tick * 10) + '%'; ticks.appendChild(mark);
    }
    view.paintSlider = function () {
      var progress = (parseInt(view.slider.value, 10) - 10) / 90;
      var minimum = shell.offsetHeight || 48;
      var width = Math.round(minimum + progress * Math.max(0, shell.clientWidth - minimum)) + 'px';
      if (fill.style.width !== width) { fill.style.width = width; }
    };
    view.slider.oninput = function () {
      view.paintSlider(); text(view.level, view.slider.value + '%');
    };
    window.addEventListener('resize', view.paintSlider, false);
    view.paintSlider();
    function commit() {
      view.dragging = false;
      var value = parseInt(view.slider.value, 10);
      if (value === view.lastSubmitted || !lightController.canBrightness()) { return; }
      view.lastSubmitted = value;
      lightController.brightness(light.id, value);
    }
    view.slider.onmousedown = function () { view.dragging = true; };
    // Only send on release; movement is handled locally by the native slider.
    view.slider.onchange = function () { if (!view.dragging && !lightController.isBusy()) { commit(); } };
    touchSlider(view.slider, view.slider.oninput, function () { view.dragging = true; }, commit,
      function () { view.dragging = false; update(); });
    document.addEventListener('mouseup', function () { if (view.dragging && !nativeActive) { commit(); } }, false);
    buttons[0].onclick = function () { lightController.toggle(light.id); update(); };

  }

  document.getElementById('all-off').innerHTML = icon('moon') + '<span class="button-label">ALL OFF</span>';
  document.getElementById('all-on').innerHTML = icon('sun') + '<span class="button-label">ALL ON</span>';
  document.getElementById('all-off').onclick = function () { lightController.setAll(false); update(); };
  document.getElementById('all-on').onclick = function () { lightController.setAll(true); update(); };
  function nativePaint() {
    nativePaintTimer = null;
    if (nativeActive) { nativeActive.paint(); }
  }
  window.nativePanCancel = function () {
    clearTimeout(nativePaintTimer); nativePaintTimer = null;
    var previous = nativeActive; nativeActive = null;
    if (previous) { previous.cancel(); }
  };
  function inside(x, y, r) { return x >= r.left && x <= r.right && y >= r.top && y <= r.bottom; }
  window.nativePanUpdate = function (ax, ay, bx, by, state) {
    if (typeof ax !== 'number' || typeof ay !== 'number' || typeof bx !== 'number' || typeof by !== 'number' ||
        !isFinite(ax) || !isFinite(ay) || !isFinite(bx) || !isFinite(by)) { return; }
    if (state === 0) { return; }
    if (state === 1) {
      window.nativePanCancel();
      // The open popover takes precedence over the lamp sliders beneath it.
      for (var n = 0; n < nativeTargets.length; n++) {
        var target = nativeTargets[n], input = target.input, r = input.getBoundingClientRect();
        if (input.disabled || r.right <= r.left || r.bottom <= r.top) { continue; }
        if (screenOpen && input !== screenSlider) { continue; }
        if (input === screenSlider && !screenOpen) { continue; }
        if (inside(ax, ay, r) || inside(bx, by, r)) { nativeActive = target; target.start(); break; }
      }
    }
    if (!nativeActive || (state !== 1 && state !== 2 && state !== 3)) { return; }
    var active = nativeActive, rect = active.input.getBoundingClientRect();
    if (rect.right <= rect.left) { window.nativePanCancel(); return; }
    var low = parseInt(active.input.min, 10), high = parseInt(active.input.max, 10);
    active.input.value = Math.round(low + Math.max(0, Math.min(1, (bx - rect.left) / (rect.right - rect.left))) * (high - low));
    if (state === 3) {
      clearTimeout(nativePaintTimer); nativePaintTimer = null;
      active.paint(); nativeActive = null; active.finish();
    } else if (nativePaintTimer === null) { nativePaintTimer = setTimeout(nativePaint, 100); }
  };
  window.addEventListener('blur', window.nativePanCancel, false);
  window.addEventListener('unload', window.nativePanCancel, false);
  update();
  lightController.start(update);
}());

