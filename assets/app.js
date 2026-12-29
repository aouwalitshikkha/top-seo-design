/* BD SEO Directory — progressive enhancement for the home page directory.
   The first 12 profiles are server-rendered; this script lazy-loads the full
   index (assets/directory.json) on first interaction or when the URL already
   carries filters, then filters/sorts/pages entirely in the browser. */
(function () {
  'use strict';

  var grid = document.getElementById('dir-grid');
  if (!grid) return;

  var form = document.getElementById('dir-form');
  var qInput = document.getElementById('dir-q');
  var focusSel = document.getElementById('dir-focus');
  var locSel = document.getElementById('dir-loc');
  var sortSel = document.getElementById('dir-sort');
  var clearBtn = document.getElementById('dir-clear');
  var statusEl = document.getElementById('dir-status');
  var hintEl = document.querySelector('.dir-hint');
  var emptyEl = document.getElementById('dir-empty');
  var emptyClear = document.getElementById('dir-empty-clear');
  var moreBtn = document.getElementById('dir-more');
  var moreNote = document.getElementById('dir-more-note');
  var heroForm = document.getElementById('hero-form');
  var heroQ = document.getElementById('hero-q');
  var dirSection = document.getElementById('directory');

  var PAGE_SIZE = 12;
  var COLORS = ['#111111', '#333333', '#555555', '#222222', '#444444', '#606060'];

  var ICONS = {
    pin: '<svg class="ico ico-xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    globe: '<svg class="ico ico-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/></svg>',
    linkedin: '<svg class="ico ico-sm" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M4.98 3.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5ZM3 9h4v12H3V9Zm7 0h3.8v1.7h.1c.5-1 1.8-2 3.7-2 4 0 4.7 2.6 4.7 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21h-4V9Z"/></svg>',
    facebook: '<svg class="ico ico-sm" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M14 8.5V6.8c0-.8.5-1 1-1h2.5V2.2L14.2 2C11 2 10 4.3 10 6.6v1.9H7.5V12H10v10h4V12h2.8l.4-3.5H14Z"/></svg>'
  };

  var state = { q: '', focus: '', location: '', sort: 'az', limit: PAGE_SIZE };
  var data = null;
  var dataPromise = null;
  var filtered = [];
  var total = parseInt(grid.getAttribute('data-total'), 10) || 110;
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- helpers ---------- */
  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function norm(value) {
    var s = String(value || '').toLowerCase();
    if (s.normalize) {
      s = s.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    }
    return s;
  }

  function hasOption(sel, value) {
    for (var i = 0; i < sel.options.length; i++) {
      if (sel.options[i].value === value) return true;
    }
    return false;
  }

  function currentHash(force) {
    if (force) return '#directory';
    return location.hash === '#directory' ? '#directory' : '';
  }

  function syncUrl(hash) {
    var p = new URLSearchParams();
    if (state.q) p.set('q', state.q);
    if (state.focus) p.set('focus', state.focus);
    if (state.location) p.set('location', state.location);
    if (state.sort !== 'az') p.set('sort', state.sort);
    var qs = p.toString();
    var url = location.pathname + (qs ? '?' + qs : '') + (hash || '');
    try {
      history.replaceState(null, '', url);
    } catch (e) { /* ignore */ }
  }

  function scrollToDirectory() {
    if (!dirSection) return;
    dirSection.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
  }

  function iconLinks(it) {
    var out = '';
    if (it.w) {
      out += '<a class="icon-link" href="' + esc(it.w) + '" target="_blank" rel="noopener nofollow" aria-label="' +
        esc(it.n + ' website') + '" title="' + esc(it.dom || 'Website') + '">' + ICONS.globe + '</a>';
    }
    if (it.lu) {
      out += '<a class="icon-link" href="' + esc(it.lu) + '" target="_blank" rel="noopener nofollow" aria-label="' +
        esc(it.n + ' on LinkedIn') + '" title="LinkedIn">' + ICONS.linkedin + '</a>';
    }
    if (it.fu) {
      out += '<a class="icon-link" href="' + esc(it.fu) + '" target="_blank" rel="noopener nofollow" aria-label="' +
        esc(it.n + ' on Facebook') + '" title="Facebook">' + ICONS.facebook + '</a>';
    }
    return out;
  }

  function cardHtml(it) {
    var focus = it.f || [];
    var tags = '';
    for (var i = 0; i < Math.min(3, focus.length); i++) {
      tags += '<li>' + esc(focus[i]) + '</li>';
    }
    if (focus.length > 3) tags += '<li class="tag-more">+' + (focus.length - 3) + '</li>';
    var color = COLORS[it.c % COLORS.length];
    var photoSm = 'assets/portraits/' + it.s + '-sm.webp';
    var photoLg = 'assets/portraits/' + it.s + '.webp';
    return '<article class="card">' +
      '<div class="card-top">' +
        '<span class="avatar avatar-md has-photo" style="--av:' + color + '">' +
          '<span class="avatar-ini" aria-hidden="true">' + esc(it.i) + '</span>' +
          '<img class="avatar-img" src="' + esc(photoSm) + '" srcset="' + esc(photoSm) + ' 144w, ' + esc(photoLg) + ' 288w" sizes="56px" width="144" height="144" alt="" loading="lazy" decoding="async">' +
        '</span>' +
        '<div class="card-id">' +
          '<h3 class="card-name"><a class="card-link" href="profiles/' + esc(it.s) + '/">' + esc(it.n) + '</a></h3>' +
          '<p class="card-role">' + esc(it.r) + '</p>' +
        '</div>' +
      '</div>' +
      '<p class="card-desc">' + esc(it.d) + '</p>' +
      '<ul class="card-tags" aria-label="Expertise">' + tags + '</ul>' +
      '<div class="card-foot">' +
        '<span class="card-loc">' + ICONS.pin + '<span>' + esc(it.l) + '</span></span>' +
        '<div class="card-links">' + iconLinks(it) + '</div>' +
      '</div>' +
    '</article>';
  }

  /* ---------- data loading ---------- */
  function loadData() {
    if (data) return Promise.resolve(data);
    if (!dataPromise) {
      dataPromise = fetch('assets/directory.json', { credentials: 'same-origin' })
        .then(function (res) {
          if (!res.ok) throw new Error('HTTP ' + res.status);
          return res.json();
        })
        .then(function (json) {
          if (!Array.isArray(json)) throw new Error('Bad directory payload');
          data = json;
          total = data.length;
          return data;
        })
        .catch(function (err) {
          dataPromise = null;
          throw err;
        });
    }
    return dataPromise;
  }

  /* ---------- filtering ---------- */
  var HAYSTACK = null;
  function haystackFor(it) {
    var parts = [it.n, it.r, it.d, it.l, (it.f || []).join(' '), it.dom || ''];
    return norm(parts.join(' \u00b7 '));
  }

  function activeFilters() {
    return !!(state.q || state.focus || state.location || state.sort !== 'az');
  }

  function applyFilters() {
    if (!data) return;
    if (!HAYSTACK) {
      HAYSTACK = data.map(haystackFor);
    }
    var tokens = norm(state.q).split(/\s+/).filter(Boolean);
    filtered = [];
    for (var i = 0; i < data.length; i++) {
      var it = data[i];
      if (state.focus && (it.f || []).indexOf(state.focus) === -1) continue;
      if (state.location && it.l !== state.location) continue;
      if (tokens.length) {
        var hay = HAYSTACK[i];
        var ok = true;
        for (var t = 0; t < tokens.length; t++) {
          if (hay.indexOf(tokens[t]) === -1) { ok = false; break; }
        }
        if (!ok) continue;
      }
      filtered.push(it);
    }
    var dir = state.sort === 'za' ? -1 : 1;
    filtered.sort(function (a, b) {
      if (a.k < b.k) return -dir;
      if (a.k > b.k) return dir;
      return a.n < b.n ? -dir : a.n > b.n ? dir : 0;
    });
  }

  /* ---------- rendering ---------- */
  function updateControls() {
    var any = !!(state.q || state.focus || state.location);
    if (clearBtn) clearBtn.hidden = !any;
    if (hintEl) {
      hintEl.innerHTML = 'Sorted ' + (state.sort === 'za' ? 'Z to A' : 'A to Z') +
        ' <span aria-hidden="true">\u00b7</span> Not a ranking';
    }
  }

  function render() {
    var shown = filtered.slice(0, state.limit);
    var html = '';
    for (var i = 0; i < shown.length; i++) html += cardHtml(shown[i]);
    grid.innerHTML = html;

    var filteredActive = !!(state.q || state.focus || state.location);
    var isEmpty = filtered.length === 0;
    grid.hidden = isEmpty;
    if (emptyEl) emptyEl.hidden = !isEmpty;
    if (moreBtn) moreBtn.hidden = isEmpty || filtered.length <= shown.length;
    if (moreNote) {
      moreNote.hidden = isEmpty || filtered.length <= shown.length;
      moreNote.textContent = isEmpty ? '' : 'Showing ' + shown.length + ' of ' + filtered.length + ' matching specialists';
    }
    if (statusEl) {
      if (isEmpty) {
        statusEl.textContent = 'No specialists match your filters';
      } else if (filteredActive) {
        statusEl.textContent = 'Showing ' + shown.length + ' of ' + filtered.length + ' matching specialist' + (filtered.length === 1 ? '' : 's');
      } else {
        statusEl.textContent = 'Showing ' + shown.length + ' of ' + total + ' specialists';
      }
    }
    updateControls();
  }

  function refresh(options) {
    options = options || {};
    if (options.limit !== undefined) state.limit = options.limit;
    if (!data) {
      // Controls can render immediately, but results wait for the index.
      updateControls();
      loadData().then(function () {
        applyFilters();
        render();
        syncUrl(options.hash);
      }).catch(function () {
        if (statusEl) statusEl.textContent = 'The full directory could not load. Every profile is still listed in the A\u2013Z index below.';
        if (moreBtn) moreBtn.hidden = true;
      });
      return;
    }
    applyFilters();
    render();
    if (!options.silent) syncUrl(options.hash);
  }

  /* ---------- event wiring ---------- */
  var debounceTimer = 0;
  if (qInput) {
    qInput.addEventListener('input', function () {
      window.clearTimeout(debounceTimer);
      debounceTimer = window.setTimeout(function () {
        state.q = qInput.value.trim();
        refresh({ limit: PAGE_SIZE });
      }, 140);
    });
  }

  function onSelectChange() {
    state.focus = focusSel ? focusSel.value : '';
    state.location = locSel ? locSel.value : '';
    state.sort = sortSel && sortSel.value === 'za' ? 'za' : 'az';
    refresh({ limit: PAGE_SIZE });
  }
  [focusSel, locSel, sortSel].forEach(function (el) {
    if (!el) return;
    el.addEventListener('change', onSelectChange);
  });

  if (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      window.clearTimeout(debounceTimer);
      state.q = qInput ? qInput.value.trim() : state.q;
      state.focus = focusSel ? focusSel.value : '';
      state.location = locSel ? locSel.value : '';
      state.sort = sortSel && sortSel.value === 'za' ? 'za' : 'az';
      refresh({ limit: PAGE_SIZE, hash: currentHash(true) });
      scrollToDirectory();
    });
  }

  function clearAll() {
    state.q = '';
    state.focus = '';
    state.location = '';
    state.sort = 'az';
    if (qInput) qInput.value = '';
    if (focusSel) focusSel.value = '';
    if (locSel) locSel.value = '';
    if (sortSel) sortSel.value = 'az';
  }

  function onClear() {
    clearAll();
    refresh({ limit: PAGE_SIZE, hash: currentHash(false) });
    if (qInput && !data) qInput.focus();
  }
  if (clearBtn) clearBtn.addEventListener('click', onClear);
  if (emptyClear) emptyClear.addEventListener('click', function () {
    onClear();
    if (qInput) qInput.focus();
  });

  if (moreBtn) {
    moreBtn.addEventListener('click', function () {
      if (!data) {
        loadData().then(function () {
          state.limit = PAGE_SIZE * 2;
          applyFilters();
          render();
        }).catch(function () {});
        return;
      }
      state.limit += PAGE_SIZE;
      applyFilters();
      render();
    });
  }

  if (heroForm) {
    heroForm.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var value = heroQ ? heroQ.value.trim() : '';
      if (qInput) qInput.value = value;
      state.q = value;
      state.focus = '';
      state.location = '';
      state.sort = 'az';
      if (focusSel) focusSel.value = '';
      if (locSel) locSel.value = '';
      if (sortSel) sortSel.value = 'az';
      refresh({ limit: PAGE_SIZE, hash: '#directory' });
      scrollToDirectory();
    });
  }

  function onQuickFocus(ev) {
    var link = ev.currentTarget;
    var field = link.getAttribute('data-quick-focus') || '';
    if (!field) return;
    ev.preventDefault();
    if (!hasOption(focusSel, field)) return;
    state.q = '';
    state.focus = field;
    state.location = '';
    state.sort = 'az';
    if (qInput) qInput.value = '';
    if (focusSel) focusSel.value = field;
    if (locSel) locSel.value = '';
    if (sortSel) sortSel.value = 'az';
    refresh({ limit: PAGE_SIZE, hash: '#directory' });
    scrollToDirectory();
  }
  var quickLinks = document.querySelectorAll('[data-quick-focus]');
  for (var i = 0; i < quickLinks.length; i++) {
    quickLinks[i].addEventListener('click', onQuickFocus);
  }

  if (form) {
    form.addEventListener('reset', function (ev) {
      ev.preventDefault();
      onClear();
    });
  }

  /* ---------- initial state from the URL ---------- */
  (function init() {
    var params = new URLSearchParams(location.search);
    var q = (params.get('q') || '').trim();
    var focus = params.get('focus') || '';
    var loc = params.get('location') || '';
    var sort = params.get('sort') === 'za' ? 'za' : 'az';

    var validFocus = hasOption(focusSel, focus) ? focus : '';
    var validLoc = hasOption(locSel, loc) ? loc : '';

    if (!q && !validFocus && !validLoc && sort === 'az') {
      // No URL filters: keep the server-rendered first page exactly as is.
      if (moreBtn) moreBtn.hidden = false;
      updateControls();
      return;
    }

    state.q = q;
    state.focus = validFocus;
    state.location = validLoc;
    state.sort = sort;
    if (qInput) qInput.value = q;
    if (focusSel) focusSel.value = validFocus;
    if (locSel) locSel.value = validLoc;
    if (sortSel) sortSel.value = sort;

    loadData().then(function () {
      applyFilters();
      render();
      syncUrl(currentHash(false));
    }).catch(function () {
      if (statusEl) statusEl.textContent = 'The full directory could not load. Every profile is still listed in the A\u2013Z index below.';
      if (moreBtn) moreBtn.hidden = true;
    });
  })();
})();
