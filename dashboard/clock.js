(function () {
  var timer;
  function tick() {
    clearTimeout(timer);
    var d = new Date(), h = d.getHours(), m = d.getMinutes();
    document.getElementById('home-time').textContent = (h % 12 || 12) + ':' + (m < 10 ? '0' : '') + m;
    document.getElementById('home-period').textContent = h < 12 ? 'AM' : 'PM';
    timer = setTimeout(tick, 60000 - Date.now() % 60000);
  }
  window.homeClockPause = function () { clearTimeout(timer); };
  window.homeClockResume = tick;
  tick();
}());
