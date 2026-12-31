/* Dime app shell: server balance, history navigation, mobile app polish.
   Loaded by main.py on the Dime and bank-transfer pages. */
(function () {
  'use strict';

  var viewport = document.querySelector('meta[name="viewport"]');
  if (viewport) viewport.setAttribute('content', 'width=device-width, initial-scale=1.0, viewport-fit=cover');

  var style = document.createElement('style');
  style.id = 'dime-app-style';
  style.textContent = [
    ':root{color-scheme:dark}',
    'html{-webkit-text-size-adjust:100%}',
    'body{min-height:100dvh;overscroll-behavior-y:none;-webkit-tap-highlight-color:transparent}',
    'button,a,input,[data-go],.nav-item,.tab,.pill{touch-action:manipulation}',
    'button,.nav-item,.tab,.pill{min-height:44px}',
    '.icon-btn{width:40px;height:40px;flex:0 0 auto}',
    'input,select,textarea{font-size:16px}',
    '.app,#main-app{min-height:100dvh}',
    '.screen{min-height:100dvh;overscroll-behavior:contain}',
    '.top-bar{padding-top:calc(18px + env(safe-area-inset-top))}',
    '.bottom-nav{position:sticky!important;bottom:0;z-index:60;padding-bottom:calc(10px + env(safe-area-inset-bottom))!important;box-shadow:0 -8px 24px rgba(0,0,0,.35)}',
    ':focus-visible{outline:2px solid #f5c400;outline-offset:2px}',
    '.balance-value{transition:opacity .2s ease}',
    '.dime-loading{opacity:.55}',
    '.dime-balance-error{cursor:pointer}',
    '@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}'
  ].join('\n');
  document.head.appendChild(style);

  function onReady(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  /* ---------- Server balance (bank-transfer accounts screen) ---------- */
  var balanceEl = null;
  var balanceLoading = false;
  var balanceLoaded = false;

  async function dimeLogin(force) {
    if (!force) {
      var existing = localStorage.getItem('token');
      if (existing) return existing;
    }
    var fd = new FormData();
    fd.append('grant_type', 'password');
    fd.append('username', 'admin');
    fd.append('password', 'admin123');
    var res = await fetch(window.location.origin + '/auth/login', { method: 'POST', body: fd });
    if (!res.ok) throw new Error('login ' + res.status);
    var data = await res.json();
    localStorage.setItem('token', data.access_token);
    return data.access_token;
  }

  async function dimeApiFetch(path, retry) {
    var token = await dimeLogin(false);
    var res = await fetch(window.location.origin + path, { headers: { Authorization: 'Bearer ' + token } });
    if (res.status === 401 && retry !== false) {
      localStorage.removeItem('token');
      await dimeLogin(true);
      return dimeApiFetch(path, false);
    }
    return res;
  }

  function setDimeBalance(value) {
    if (!balanceEl) return;
    balanceEl.classList.remove('dime-loading', 'dime-balance-error');
    balanceEl.textContent = Number(value).toLocaleString('fa-IR') + ' \u0631\u06cc\u0627\u0644';
    balanceLoaded = true;
  }

  async function loadDimeBalance() {
    if (!balanceEl || balanceLoading) return;
    balanceLoading = true;
    balanceEl.classList.add('dime-loading');
    if (!balanceLoaded) balanceEl.textContent = '\u062f\u0631 \u062d\u0627\u0644 \u0628\u0627\u0631\u06af\u0630\u0627\u0631\u06cc...';
    try {
      var res = await dimeApiFetch('/inventory/summary');
      if (!res.ok) throw new Error('summary ' + res.status);
      var sum = await res.json();
      setDimeBalance(sum.total_quantity != null ? sum.total_quantity : (sum.balance != null ? sum.balance : 0));
    } catch (e) {
      console.error(e);
      balanceEl.classList.remove('dime-loading');
      balanceEl.classList.add('dime-balance-error');
      if (!balanceLoaded) balanceEl.textContent = '\u062e\u0637\u0627 \u062f\u0631 \u062f\u0631\u06cc\u0627\u0641\u062a \u2014 \u0644\u0645\u0633 \u0628\u0631\u0627\u06cc \u062a\u0644\u0627\u0634 \u0645\u062c\u062f\u062f';
    } finally {
      balanceLoading = false;
      balanceEl.classList.remove('dime-loading');
    }
  }

  function initBalance() {
    balanceEl = document.querySelector('#accounts .balance-value');
    if (!balanceEl) return; // Dime home page already loads its own balance.
    var label = document.querySelector('#accounts .balance-label');
    if (label) { label.style.cursor = 'pointer'; label.addEventListener('click', loadDimeBalance); }
    balanceEl.addEventListener('click', loadDimeBalance);
    loadDimeBalance();
  }

  /* ---------- Bank-transfer page: history navigation ---------- */
  function initBankNavigation() {
    if (!document.querySelector('.screen') || typeof window.showScreen !== 'function') return;
    if (!document.querySelector('[data-go]')) return;
    var origShow = window.showScreen;
    var valid = {};
    document.querySelectorAll('.screen').forEach(function (s) { valid[s.id] = true; });
    var current = (document.querySelector('.screen.active') || {}).id || 'accounts';
    var fromHash = window.location.hash.replace('#', '');
    if (valid[fromHash] && fromHash !== current) { origShow(fromHash); current = fromHash; }
    history.replaceState({ dimeApp: 'bank', screen: current, idx: 0 }, '', '#' + current);

    function showBank(id, push) {
      if (!valid[id]) return;
      origShow(id);
      if (id === 'accounts') loadDimeBalance();
      if (push && id !== current) {
        var idx = ((history.state && history.state.idx) || 0) + 1;
        history.pushState({ dimeApp: 'bank', screen: id, idx: idx }, '', '#' + id);
      }
      current = id;
    }
    window.showScreen = function (id) { showBank(id, true); };

    document.addEventListener('click', function (ev) {
      var back = ev.target.closest ? ev.target.closest('.back-btn,[data-back]') : null;
      if (!back) return;
      ev.preventDefault();
      ev.stopPropagation();
      if (history.state && history.state.idx > 0) history.back();
      else showBank(back.getAttribute('data-go') || 'accounts', false);
    }, true);

    window.addEventListener('popstate', function (ev) {
      var id = (ev.state && ev.state.screen) || window.location.hash.replace('#', '') || 'accounts';
      if (valid[id]) { origShow(id); current = id; if (id === 'accounts') loadDimeBalance(); }
    });
  }

  /* ---------- Dime home page: history navigation ---------- */
  function initDimeNavigation() {
    if (!document.getElementById('main-app')) return;
    if (typeof window.enterApp !== 'function') return;
    var origEnter = window.enterApp;
    var origCards = window.openCards;
    var origProfile = window.openProfile;
    var origHome = window.goHome;
    var current = 'home';

    function apply(screen) {
      if (screen === 'cards' && typeof origCards === 'function') origCards();
      else if (screen === 'profile' && typeof origProfile === 'function') origProfile();
      else if (typeof origHome === 'function') origHome();
      current = screen;
    }
    function go(screen, push) {
      apply(screen);
      if (push && screen !== current) { /* current already updated by apply */ }
      if (push) {
        var idx = ((history.state && history.state.idx) || 0) + 1;
        history.pushState({ dimeApp: 'dime', screen: screen, idx: idx }, '', '#' + screen);
      }
    }
    window.enterApp = function () {
      origEnter();
      try { sessionStorage.setItem('dimeEntered', '1'); } catch (e) {}
      current = 'home';
      history.replaceState({ dimeApp: 'dime', screen: 'home', idx: 0 }, '', '#home');
    };
    if (typeof origCards === 'function') window.openCards = function () { var was = current; apply('cards'); if (was !== 'cards') history.pushState({ dimeApp: 'dime', screen: 'cards', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#cards'); };
    if (typeof origProfile === 'function') window.openProfile = function () { var was = current; apply('profile'); if (was !== 'profile') history.pushState({ dimeApp: 'dime', screen: 'profile', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#profile'); };
    if (typeof origHome === 'function') window.goHome = function () {
      var was = current;
      apply('home');
      if (was !== 'home') history.pushState({ dimeApp: 'dime', screen: 'home', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#home');
    };

    window.addEventListener('popstate', function (ev) {
      if (!ev.state || ev.state.dimeApp !== 'dime') return;
      apply(ev.state.screen || 'home');
    });

    var entered = false;
    try { entered = sessionStorage.getItem('dimeEntered') === '1'; } catch (e) {}
    var hash = window.location.hash.replace('#', '');
    if (entered || hash === 'cards' || hash === 'profile' || hash === 'home') {
      origEnter();
      var target = (hash === 'cards' || hash === 'profile') ? hash : 'home';
      apply(target);
      history.replaceState({ dimeApp: 'dime', screen: target, idx: 0 }, '', '#' + target);
    }
  }

  onReady(function () {
    initBalance();
    initBankNavigation();
    initDimeNavigation();
  });

  window.addEventListener('pageshow', function () {
    if (balanceEl) loadDimeBalance();
    else if (typeof window.loginAndLoad === 'function' && document.getElementById('balance-display')) window.loginAndLoad();
  });
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible' && balanceEl) loadDimeBalance();
  });
})();
