/* Christmas dress for all pages. Shows up to and including 1 January 2027 (Dutch time); from 2 January the site is its normal self again.
   Nothing to switch off by hand. Look at another day with ?day=2027-01-02 behind the address. */
(function () {
  var END = Date.parse('2027-01-02T00:00:00+01:00');
  var NEW_YEAR = Date.parse('2026-12-27T00:00:00+01:00');
  var day = /[?&]day=(\d{4}-\d\d-\d\d)/.exec(location.search);
  var now = day ? Date.parse(day[1] + 'T12:00:00+01:00') : Date.now();
  if (!(now < END)) return;

  var root = document.documentElement;
  root.classList.add('xmas');
  // a page left open takes the decorations down by itself (setTimeout cannot wait longer than 24 days)
  if (!day && END - now < 2e9) setTimeout(function () { location.reload(); }, END - now + 1000);

  var HAT = '<path d="M188 176C190 112 226 62 290 60C338 62 362 98 360 138C340 122 326 126 324 176Z" fill="#E5383B" stroke="#13294B" stroke-width="10" stroke-linejoin="round"/>' +
    '<rect x="170" y="160" width="172" height="38" rx="19" fill="#fff" stroke="#13294B" stroke-width="10"/>' +
    '<circle cx="360" cy="146" r="22" fill="#fff" stroke="#13294B" stroke-width="10"/>';

  function dress() {
    document.querySelectorAll('.fan, .brand svg').forEach(function (svg) {
      var g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.setAttribute('class', 'hat');
      g.innerHTML = HAT;
      svg.appendChild(g);
    });
    var wish = now < NEW_YEAR ? 'MERRY CHRISTMAS' : 'HAPPY NEW YEAR';
    var est = document.querySelector('.est');
    var band = document.querySelector('.band p');
    if (est && est.textContent === 'EST. 2016') {
      est.textContent = wish;
      band.textContent = Array(5).fill(wish + ' ★ HAPPY FAN CLUB').join(' ★ ');
    }
    if (!matchMedia('(prefers-reduced-motion:reduce)').matches) snow();
  }

  function snow() {
    var c = document.createElement('canvas'), x = c.getContext('2d'), flakes = [], w, h, last = 0;
    c.className = 'snow';
    c.setAttribute('aria-hidden', 'true');
    document.body.appendChild(c);
    function size() {
      var d = Math.min(devicePixelRatio || 1, 2);
      w = innerWidth; h = innerHeight;
      c.width = w * d; c.height = h * d;
      x.setTransform(d, 0, 0, d, 0, 0);
      var n = Math.min(90, Math.round(w / 14));
      while (flakes.length < n) flakes.push({ x: Math.random(), y: Math.random() * h, r: 1 + Math.random() * 2.6, p: Math.random() * 6.3 });
      flakes.length = n;
    }
    function draw(t) {
      var dt = Math.min(t - last, 50) / 1000;
      last = t;
      x.clearRect(0, 0, w, h);
      x.fillStyle = '#fff';
      flakes.forEach(function (f) {
        f.y += (14 + f.r * 16) * dt;
        if (f.y > h + 5) { f.y = -5; f.x = Math.random(); }
        x.globalAlpha = .25 + f.r * .13;
        x.beginPath();
        x.arc(f.x * w + Math.sin(t / 1600 + f.p) * 14, f.y, f.r, 0, 6.3);
        x.fill();
      });
      requestAnimationFrame(draw);
    }
    addEventListener('resize', size);
    size();
    requestAnimationFrame(draw);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', dress);
  else dress();
})();
