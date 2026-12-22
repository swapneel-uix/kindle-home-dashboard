/* Same-origin HTTP adapter. The WiZ signing key stays in the Python backend. */
var lightController = (function () {
  var lights = [
    { id: 'bedroom', name: 'Bedroom', icon: 'lamp', on: null, brightness: null, available: false },
    { id: 'living-room', name: 'Living Room Lamp', icon: 'lamp', on: null, brightness: null, available: false }
  ];
  var waking = false, sleeping = false, savedFrontlight = null;
  var battery = null, frontlight = null, screenBusy = false, screenMessage = '', screenTimer, screenPending = null;
  var token = '', busy = false, commandBusy = false, pending = [], timer, listener = function () {}, message = 'Connecting…';
  function notify() { listener(); }
  function request(body) {
    if (sleeping) { return; }
    if (busy) { if (body) { pending.push(body); } return; }
    clearTimeout(timer); busy = true; commandBusy = !!body; if (commandBusy) { notify(); }
    var xhr = new XMLHttpRequest(), finished = false;
    function finish() {
      if (finished) { return; } finished = true;
      busy = false; commandBusy = false; waking = false;
      try {
        if (xhr.status !== 200) { throw new Error('Connection failed'); }
        var response = JSON.parse(xhr.responseText);
        if (!response.lights) { throw new Error('Missing state'); }
        lights = response.lights;
        if (typeof response.battery === 'number' || response.battery === null) { battery = response.battery; }
        if (response.token) { token = response.token; }
        message = response.error || '';
      } catch (e) {
        message = body ? 'Command could not be verified. Reconnecting…' : 'Controller unavailable. Reconnecting…';
        for (var i = 0; i < lights.length; i++) { lights[i].available = false; lights[i].on = null; lights[i].brightness = null; }
        token = '';
      }
      if (pending.length && token) { request(pending.shift()); return; } pending = []; notify(); if (!sleeping) { timer = setTimeout(function () { request(null); }, 15000); }
    }
    xhr.open(body ? 'POST' : 'GET', body ? '/api/action' : '/api/lights', true);
    xhr.timeout = 20000;
    xhr.onreadystatechange = function () { if (xhr.readyState === 4) { finish(); } };
    xhr.onerror = finish; xhr.ontimeout = finish;
    if (body) { xhr.setRequestHeader('Content-Type', 'application/json'); xhr.setRequestHeader('X-Controller-Token', token); }
    xhr.send(body ? JSON.stringify(body) : null);
  }
  function requestScreen(level) {
    if (screenBusy) { if (level !== null) { screenPending = level; } return; }
    clearTimeout(screenTimer); screenBusy = true;
    if (level !== null) { notify(); }
    var xhr = new XMLHttpRequest(), finished = false;
    function finishScreen() {
      if (finished) { return; } finished = true; screenBusy = false;
      try {
        if (xhr.status !== 200) { throw new Error('Device unavailable'); }
        var response = JSON.parse(xhr.responseText);
        if (typeof response.frontlight !== 'number') { throw new Error('No frontlight'); }
        frontlight = response.frontlight;
        if (response.token) { token = response.token; }
        screenMessage = '';
      } catch (e) { frontlight = null; screenMessage = 'Screen brightness unavailable'; }
      if (screenPending !== null && token) { var nextLevel = screenPending; screenPending = null; requestScreen(nextLevel); return; } screenPending = null; notify(); if (!sleeping) { screenTimer = setTimeout(function () { requestScreen(null); }, 30000); }
    }
    xhr.open(level === null ? 'GET' : 'POST', '/api/device', true); xhr.timeout = 8000;
    xhr.onreadystatechange = function () { if (xhr.readyState === 4) { finishScreen(); } };
    xhr.onerror = finishScreen; xhr.ontimeout = finishScreen;
    if (level !== null) {
      xhr.setRequestHeader('Content-Type', 'application/json'); xhr.setRequestHeader('X-Controller-Token', token);
    }
    xhr.send(level === null ? null : JSON.stringify({action: 'frontlight', level: level}));
  }
  return {
    refreshDisplay: function () {
      if (!token || !sleeping) { return; }
      var xhr = new XMLHttpRequest();
      xhr.open('POST', '/api/device', true); xhr.timeout = 5000;
      xhr.setRequestHeader('Content-Type', 'application/json');
      xhr.setRequestHeader('X-Controller-Token', token);
      xhr.send(JSON.stringify({action: 'refresh'}));
    },
    standby: function () {
      if (busy || screenBusy || pending.length || screenPending !== null) { return false; }
      sleeping = true; clearTimeout(timer); clearTimeout(screenTimer);
      savedFrontlight = frontlight;
      if (frontlight !== null && token) { requestScreen(0); }
      return true;
    },
    wake: function () {
      sleeping = false; waking = true; request(null); notify();
      if (savedFrontlight !== null && token) { requestScreen(savedFrontlight); }
      else { requestScreen(null); }
    },
    getFrontlight: function () { return frontlight; },
    isScreenBusy: function () { return screenBusy; },
    getScreenMessage: function () { return screenMessage; },
    canScreen: function () { return !!token && frontlight !== null; },
    setFrontlight: function (level) { if (token) { requestScreen(level); } },
    brightness: function (id, level) { if (token) { request({action: "brightness", id: id, level: level}); } },
    getBattery: function () { return battery; },
    getLights: function () { return lights; },
    isBusy: function () { return busy || pending.length > 0; },
    getMessage: function () { return message; },
    canBrightness: function () { return !!token && !waking && !sleeping; },
    canCommand: function () { return !!token && !commandBusy && !waking && !sleeping; },
    start: function (callback) { listener = callback; request(null); requestScreen(null); },
    toggle: function (id) {
      for (var i = 0; i < lights.length; i++) {
        if (lights[i].id === id && lights[i].available && token) { request({action: 'power', id: id, on: !lights[i].on}); return; }
      }
    },
    adjust: function (id, delta) { if (token) { request({action: 'adjust', id: id, delta: delta}); } },
    setAll: function (on) { if (token) { request({action: 'all', on: on}); } }
  };
}());
