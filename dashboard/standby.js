/* Dashboard standby keeps touch available; it is not hardware suspend. */
(function () {
  var idleTimer, asleep = false, held = false, blockedUntil = 0;
  var cover = document.createElement('div');
  cover.id = 'standby-cover';
  cover.innerHTML = '<div id="standby-clock" style="position:absolute;top:30%;left:0;right:0;text-align:center;font-size:80px;font-weight:400;font-family:Satoshi,Arial,Helvetica,sans-serif;"></div><div style="position:absolute;top:75%;left:0;right:0;text-align:center;font-size:18px;font-weight:700;letter-spacing:3px;">TAP TO WAKE</div>';
  var clockTimer;
  function clock() {
    var now = new Date(), hours = now.getHours(), minutes = now.getMinutes();
    document.getElementById('standby-clock').textContent = (hours % 12 || 12) + ':' + (minutes < 10 ? '0' : '') + minutes + (hours < 12 ? ' AM' : ' PM');
    if (asleep) { clockTimer = setTimeout(clock, 60000 - (Date.now() % 60000)); }
  }
  cover.style.cssText = 'display:none;position:absolute;left:0;right:0;top:0;bottom:0;z-index:99999;background:black;color:white;';
  document.body.appendChild(cover);
  function arm() { clearTimeout(idleTimer); idleTimer = setTimeout(sleep, 60000); }
  function sleep() {
    // Sixty seconds without input also clears a missed native release.
    if (held) { held = false; if (window.nativePanCancel) { window.nativePanCancel(); } }
    // A status request may coincide with the deadline; retry shortly, not in a minute.
    if (!lightController.standby()) { idleTimer = setTimeout(sleep, 1000); return; }
    var panel = document.getElementsByTagName('main')[0];
    cover.style.height = Math.max(window.innerHeight || 0, panel ? panel.offsetHeight : 0) + 'px';
    cover.style.bottom = 'auto';
    asleep = true; if (window.homeClockPause) { window.homeClockPause(); } cover.style.display = 'block'; clock();
    // Refresh after the black overlay has painted, so the final screen is clean.
    setTimeout(function () { if (asleep) { lightController.refreshDisplay(); } }, 300);
  }
  function input(e) {
    if (asleep || Date.now() < blockedUntil) {
      e.preventDefault(); e.stopImmediatePropagation();
      if (asleep && (e.type === 'click' || e.type === 'touchend')) {
        asleep = false; clearTimeout(clockTimer); blockedUntil = Date.now() + 700;
        cover.style.display = 'none'; if (window.homeClockResume) { window.homeClockResume(); } lightController.wake(); arm();
      }
      return;
    }
    if (e.type === 'mousemove' && !held) { return; }
    held = e.type === 'mousedown' || e.type === 'touchstart' ? true :
      (e.type === 'mouseup' || e.type === 'touchend' || e.type === 'touchcancel' ? false : held);
    arm();
  }
  ['mousedown','mouseup','mousemove','click','touchstart','touchmove','touchend','touchcancel'].forEach(function (name) {
    document.addEventListener(name, input, true);
  });
  var pan = window.nativePanUpdate;
  window.nativePanUpdate = function () {
    if (asleep || Date.now() < blockedUntil) { return; }
    held = arguments[4] === 1 || arguments[4] === 2;
    arm(); return pan.apply(window, arguments);
  };
  arm();
}());
