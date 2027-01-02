/* A random line of banter under "EST. 2016" on the homepage, another one at every visit. Add or remove lines here. */
(function () {
  var BANTER = [
    'Same fan. Still spinning, still no logs.',
    'Resolution: stop standing in the fire. We give it until Tuesday.',
    'This is the year everybody is on time for the raid. Probably.',
    'Zero wipes so far. Please don\'t pull yet.',
    'We are out of oliebollen. Morale is low.',
    'Step one: oliebollen. Step two: regret. Step three: more oliebollen.',
    'Somebody always pulls too early.'
  ];

  function show() {
    var est = document.querySelector('.est');
    if (!est) return;
    var line = document.createElement('p');
    line.className = 'banter';
    line.textContent = BANTER[Math.floor(Math.random() * BANTER.length)];
    est.after(line);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', show);
  else show();
})();
