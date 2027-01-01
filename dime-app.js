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
    '@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}',
    '#home{background:#202020}',
    '#home .home-head{background-image:repeating-linear-gradient(135deg,transparent 0 26px,rgba(255,255,255,.018) 26px 27px),radial-gradient(circle at 18% 15%,rgba(255,255,255,.12),transparent 42%),linear-gradient(180deg,#367fc3 0%,#2d5d99 64%,#202020 100%);padding:4px 16px 15px;border-radius:0}',
    '#home .home-brand{font-size:31px;line-height:1.15;font-weight:800;letter-spacing:1px;direction:ltr;text-align:center;color:#fff;padding:2px 0 8px}',
    '#home .home-brand .dime-logo-d{color:#e02424}',
    '#home .home-top{margin-top:16px;min-height:40px;direction:ltr}',
    '#home .home-tools{gap:8px}',
    '#home .round-tool{width:38px;height:38px;background:rgba(10,18,30,.92);border:1px solid rgba(255,255,255,.12)}',
    '#home .tool-sep{display:none}',
    '#home .greeting{font-size:0;gap:0;min-height:38px}',
    '#home .mini-avatar{width:38px;height:38px;background:#ffe9d6;color:#8a5a2b;font-size:20px;display:flex;align-items:center;justify-content:center;font-weight:700}',
    '#home .quick-row{margin-top:17px;gap:2px;align-items:flex-start}',
    '#home .quick{font-size:11.5px;line-height:1.4;gap:6px}',
    '#home .quick-circle{width:60px;height:60px;border:2px solid #9aa7bf;box-shadow:0 4px 14px rgba(0,0,0,.18)}',
    '#home .promo{height:178px;margin:18px 14px 0;border-radius:25px;background:linear-gradient(90deg,#fff 0%,#fff 49%,#92131d 49%,#5f0b13 100%)}',
    '#home .promo-fest{font-size:12px;color:#777;margin-bottom:4px}',
    '#home .promo-title{font-size:18px;font-weight:800;color:#d92323;line-height:1.5}',
    '#home .promo-sub{font-size:13px;color:#444;margin-top:5px;line-height:1.55}',
    '#home .promo-note{font-size:11.5px;color:#666;margin-top:6px;line-height:1.55}',
    '#home .promo-text{top:18px;left:16px;right:auto;width:45%;text-align:right;direction:rtl}',
    '#home .promo-art{right:16px;left:auto;top:32px;font-size:52px}',
    '#home .promo-cta{right:14px;left:auto;bottom:12px;color:#fff;font-size:13px;font-weight:700}',
    '#home .see-all{margin-top:96px;gap:4px;font-size:13px}',
    '#home .services{padding:26px 16px 0}',
    '#home .service{gap:8px;font-size:11px;line-height:1.4}',
    '#home .service-circle{width:58px;height:58px;background:#3b3b3b}',
    '#home .bottom-nav{margin-top:14px}',
    '@media(max-width:360px){#home .home-head{padding-inline:12px}#home .quick-circle{width:54px;height:54px}#home .service-circle{width:52px;height:52px}#home .promo-title{font-size:16px}#home .promo-text{width:46%}}',
    '#home .greeting{font-size:15px;gap:8px;color:#fff}',
    '#home .mini-avatar{width:44px;height:44px;font-size:21px}',
    '#home .quick-circle{width:52px;height:52px}',
    '#home .quick{font-size:11px}',
    '#home .promo{margin-top:8px;height:190px}',
    '#home .home-head{padding-bottom:10px}',
    '#home .see-all{margin-top:auto;padding-top:30px;font-size:14px}',
    '#home .spacer{flex:0 0 6px;min-height:6px}',
    '#home .services{padding-top:18px}',
    '#home .service-circle{width:52px;height:52px}',
    '.app{position:relative;overflow-x:clip}',
    '.screen.dime-enter{display:flex!important;animation:dimeIn .36s cubic-bezier(.22,.9,.28,1) both}',
    '.screen.dime-enter-back{display:flex!important;animation:dimeInBack .36s cubic-bezier(.22,.9,.28,1) both}',
    '.screen.dime-leave{display:flex!important;position:absolute;inset:0;width:100%;z-index:8;animation:dimeOut .30s ease both;pointer-events:none}',
    '@keyframes dimeIn{from{opacity:0;transform:translateX(-28px)}to{opacity:1;transform:translateX(0)}}',
    '@keyframes dimeInBack{from{opacity:0;transform:translateX(28px)}to{opacity:1;transform:translateX(0)}}',
    '@keyframes dimeOut{from{opacity:1;transform:translateX(0)}to{opacity:.25;transform:translateX(16px)}}',
    '@media (prefers-reduced-motion:reduce){.screen.dime-enter,.screen.dime-enter-back,.screen.dime-leave{animation:none!important}}'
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

    var animTimer = null;
    function animateTo(id, direction) {
      var prev = document.querySelector('.screen.active');
      origShow(id);
      var next = document.getElementById(id);
      if (!next || prev === next) return;
      document.querySelectorAll('.dime-leave').forEach(function (s) { if (s !== prev) s.classList.remove('dime-leave'); });
      next.classList.remove('dime-enter', 'dime-enter-back');
      void next.offsetWidth;
      next.classList.add(direction === 'back' ? 'dime-enter-back' : 'dime-enter');
      if (prev) prev.classList.add('dime-leave');
      if (animTimer) clearTimeout(animTimer);
      animTimer = setTimeout(function () {
        next.classList.remove('dime-enter', 'dime-enter-back');
        if (prev) prev.classList.remove('dime-leave');
      }, 390);
    }
    function showBank(id, push) {
      if (!valid[id]) return;
      animateTo(id, push ? 'forward' : 'back');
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
      if (valid[id]) { animateTo(id, 'back'); current = id; if (id === 'accounts') loadDimeBalance(); }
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

  function initHomeReplica() {
    var home = document.getElementById('home');
    if (!home) return;
    var brand = home.querySelector('.home-brand');
    if (brand) brand.innerHTML = '<span class="dime-logo-d">D</span>ime';
    var greet = home.querySelector('.greeting span');
    if (greet) greet.textContent = 'سلام، کاربر 👋';
    var avatar = home.querySelector('.mini-avatar');
    if (avatar) avatar.textContent = '👤';
    var labels = ['دستیار هوشمند', 'ملت کارت', 'طلای زرین ملت', 'دیما پی'];
    home.querySelectorAll('.quick').forEach(function (q, i) {
      if (!labels[i]) return;
      var spans = q.querySelectorAll('span');
      var label = spans[spans.length - 1];
      if (label) label.textContent = labels[i];
    });
    var promo = home.querySelector('.promo');
    if (promo) {
      var title = promo.querySelector('.promo-title');
      var sub = promo.querySelector('.promo-sub');
      var note = promo.querySelector('.promo-note');
      var cta = promo.querySelector('.promo-cta');
      if (title && !promo.querySelector('.promo-fest')) {
        var fest = document.createElement('div');
        fest.className = 'promo-fest';
        fest.textContent = 'جشنواره 🎉';
        title.parentNode.insertBefore(fest, title);
      }
      if (title) title.textContent = '۵۰ میلیارد تومان جایزه';
      if (sub) sub.textContent = 'با نصب دیما و دعوت از دوستان';
      if (note) note.textContent = 'هر هفته ۱۰ میلیارد تومان برای ۱۰ نفر';
      if (cta) cta.textContent = 'همین حالا دعوت کن >';
    }
  }

  onReady(function () {
    initHomeReplica();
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
