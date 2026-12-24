// Kemsira Wiki: menu, search and Discord count. No libraries.
(function () {
  var btn = document.querySelector('.menu'), side = document.getElementById('side');
  btn.addEventListener('click', function () {
    var open = side.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  var q = document.getElementById('q'), box = document.getElementById('results'), idx = window.WIKI_INDEX || [];
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function snippet(text, term) {
    var i = text.toLowerCase().indexOf(term);
    if (i < 0) return text.slice(0, 110) + '…';
    var start = Math.max(0, i - 45);
    return (start ? '…' : '') + text.slice(start, i + 75) + '…';
  }
  function run() {
    var term = q.value.trim().toLowerCase();
    if (term.length < 2) { box.hidden = true; return; }
    var hits = [];
    idx.forEach(function (p) {
      var t = p.t.toLowerCase(), score = Math.min(p.x.toLowerCase().split(term).length - 1, 8);
      if (t.indexOf(term) >= 0) score += 10;
      if (t === term) score += 20;
      if (score) hits.push([score, p]);
    });
    hits.sort(function (a, b) { return b[0] - a[0]; });
    box.innerHTML = hits.length ? hits.slice(0, 8).map(function (h) {
      return '<a href="' + h[1].u + '"><b>' + esc(h[1].t) + '</b><small>' + esc(h[1].s) + ' · ' + esc(snippet(h[1].x, term)) + '</small></a>';
    }).join('') : '<div class="none">Nothing found for “' + esc(q.value) + '”.</div>';
    box.hidden = false;
  }
  q.addEventListener('input', run);
  q.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { var a = box.querySelector('a'); if (a) location.href = a.getAttribute('href'); }
    if (e.key === 'Escape') { box.hidden = true; q.blur(); }
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.search')) box.hidden = true; });

  // Discord box: how many people are online (a number only, no names)
  var join = document.querySelector('.join[data-guild]');
  if (join && window.fetch) {
    fetch('https://discord.com/api/guilds/' + join.dataset.guild + '/widget.json')
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(function (d) {
        if (typeof d.presence_count !== 'number') return;
        join.querySelector('.num').textContent = d.presence_count;
        join.querySelector('.online').hidden = false;
      })
      .catch(function () {}); // Discord unreachable: the join button still works
  }
})();
