/* New Year dress for all pages, on Dutch time: "Fijne jaarwisseling" with a clock until 1 January 2027 0:00, then "Happy New Year" with fireworks
   up to and including 5 January; from 6 January the site is its normal self again. Nothing to switch by hand.
   Look at another day with ?day=2026-12-31, ?day=2027-01-01 or ?day=2027-01-06 behind the address. */
(function () {
  var START = Date.parse('2027-01-01T00:00:00+01:00');
  var END = Date.parse('2027-01-06T00:00:00+01:00');
  var day = /[?&]day=(\d{4}-\d\d-\d\d)/.exec(location.search);
  var now = day ? Date.parse(day[1] + 'T12:00:00+01:00') : Date.now();
  if (!(now < END)) return;
  var eve = now < START, next = eve ? START : END, opened = Date.now();

  document.documentElement.classList.add('newyear');
  // a page left open changes by itself (setTimeout cannot wait longer than 24 days)
  if (!day && next - now < 2e9) setTimeout(function () { location.reload(); }, next - now + 500);

  // one of these under the wish, picked at random at every visit
  var BANTER = eve ? [
    'That is Dutch for: see you next year, and keep all your fingers.',
    'We don\'t say happy new year before midnight. That is how you wipe the raid.',
    'Step one: oliebollen. Step two: regret. Step three: more oliebollen.',
    'That one rocket? Somebody always pulls too early.',
    'Last chance to blame this year for your parses.'
  ] : [
    'New year, same fan. Still spinning, still no logs.',
    'New Year\'s resolution: stop standing in the fire. We give it until Tuesday.',
    'This is the year everybody is on time for the raid. Probably.',
    'A fresh year with zero wipes. Please don\'t pull yet.',
    'We are out of oliebollen. Morale is low. Happy 2027 anyway.'
  ];

  var COLOURS = ['#FF6B6B', '#FFD23F', '#5EEAD4', '#FFF4D6'];
  var HAT = '<g transform="rotate(5 256 190)" stroke="#13294B" stroke-linejoin="round">' +
    '<path d="M238 22L274 22L344 172Q256 206 168 172Z" fill="#FF6B6B"/>' +
    '<path d="M215 72L297 72L313 106Q256 122 199 106Z" fill="#FFD23F" stroke="none"/>' +
    '<path d="M184 138Q256 162 328 138L340 164Q256 196 172 164Z" fill="#5EEAD4" stroke="none"/>' +
    '<path d="M238 22L274 22L344 172Q256 206 168 172Z" fill="none" stroke-width="10"/>' +
    '<circle cx="256" cy="24" r="22" fill="#FFF4D6" stroke-width="10"/></g>';

  function dress() {
    document.querySelectorAll('.fan').forEach(function (svg) {
      var g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.innerHTML = HAT;
      svg.appendChild(g);
    });
    var est = document.querySelector('.est');
    if (est && est.textContent === 'EST. 2016') {
      est.textContent = eve ? 'FIJNE JAARWISSELING' : 'HAPPY NEW YEAR';
      if (eve) est.lang = 'nl';
      document.querySelector('.band p').textContent = Array(6).fill((eve ? 'FIJNE JAARWISSELING' : 'HAPPY 2027') + ' ★ HAPPY FAN CLUB').join(' ★ ');
      var line = document.createElement('p');
      line.className = 'banter';
      line.textContent = BANTER[Math.floor(Math.random() * BANTER.length)];
      est.after(line);
      if (eve) countdown(line);
    }
    var sky = document.querySelector('.hero, .page-head');
    if (sky && !matchMedia('(prefers-reduced-motion:reduce)').matches) fireworks(sky);
  }

  function countdown(line) {
    var p = document.createElement('p');
    p.className = 'countdown';
    line.after(p);
    function tick() {
      var s = Math.max(0, Math.ceil((START - now - (Date.now() - opened)) / 1000));
      p.textContent = '2027 in ' + [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map(function (n) { return String(n).padStart(2, '0'); }).join(':');
    }
    tick();
    setInterval(tick, 1000);
  }

  // fireworks behind the text of the top section: a rocket goes up, bursts in one of the fan's colours and falls apart
  function fireworks(sky) {
    var c = document.createElement('canvas'), x = c.getContext('2d'), rockets = [], sparks = [], w, h, last = 0, wait = eve ? 3 : .3;
    c.className = 'fireworks';
    c.setAttribute('aria-hidden', 'true');
    sky.prepend(c);
    function size() {
      var d = Math.min(devicePixelRatio || 1, 2);
      w = sky.clientWidth; h = sky.clientHeight;
      c.width = w * d; c.height = h * d;
      x.setTransform(d, 0, 0, d, 0, 0);
    }
    function pick() { return COLOURS[Math.floor(Math.random() * COLOURS.length)]; }
    function burst(r) {
      var n = w < 600 ? 36 : 60, speed = (w < 600 ? 95 : 150) * (.75 + Math.random() * .5), second = pick();
      for (var i = 0; i < n; i++) {
        var a = i / n * 6.283, v = speed * (i % 2 ? 1 : .6);
        sparks.push({ x: r.x, y: r.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 1, fade: .5 + Math.random() * .25, col: i % 2 ? r.col : second });
      }
    }
    function draw(t) {
      requestAnimationFrame(draw);
      var dt = Math.min(t - last, 50) / 1000;
      last = t;
      if (sky.getBoundingClientRect().bottom < 0) return; // scrolled past: rest
      wait -= dt;
      if (wait < 0) {
        wait = eve ? 9 + Math.random() * 6 : .9 + Math.random() * 1.3; // before midnight only the odd one that goes off too early
        rockets.push({ x: w * (.06 + Math.random() * .88), y: h, top: h * (.12 + Math.random() * .4), col: pick() });
      }
      x.clearRect(0, 0, w, h);
      x.lineCap = 'round';
      rockets = rockets.filter(function (r) {
        r.y -= h * .75 * dt;
        x.globalAlpha = .7;
        x.strokeStyle = r.col;
        x.lineWidth = 2.5;
        x.beginPath(); x.moveTo(r.x, r.y); x.lineTo(r.x, r.y + 18); x.stroke();
        if (r.y > r.top) return true;
        burst(r);
        return false;
      });
      sparks = sparks.filter(function (s) {
        var drag = Math.pow(.3, dt);
        s.vx *= drag; s.vy = s.vy * drag + 45 * dt;
        s.x += s.vx * dt; s.y += s.vy * dt;
        s.life -= s.fade * dt;
        if (s.life <= 0) return false;
        x.globalAlpha = s.life * .85;
        x.strokeStyle = s.col;
        x.lineWidth = 3;
        x.beginPath(); x.moveTo(s.x, s.y); x.lineTo(s.x - s.vx * .09, s.y - s.vy * .09); x.stroke();
        return true;
      });
    }
    addEventListener('resize', size);
    size();
    requestAnimationFrame(draw);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', dress);
  else dress();
})();
