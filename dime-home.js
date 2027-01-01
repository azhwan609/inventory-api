/* Reference home replica + realistic app page transitions.
   Loaded after dime-app.js; only restyles #home and animates .screen changes. */
(function () {
  'use strict';

  var style = document.createElement('style');
  style.id = 'dime-home-style';
  style.textContent = [
    '/* --- Page transitions: incoming slides/fades, outgoing fades --- */',
    '.app{position:relative;overflow-x:hidden}',
    '.screen{will-change:transform,opacity}',
    '.screen.dime-enter{animation:dimePageIn .36s cubic-bezier(.22,.9,.24,1) both;position:relative;z-index:2}',
    '.screen.dime-exit{display:flex!important;position:absolute!important;inset:0;width:100%;height:100%;z-index:1;pointer-events:none;animation:dimePageOut .32s ease both}',
    '@keyframes dimePageIn{from{opacity:0;transform:translateX(-34px)}to{opacity:1;transform:translateX(0)}}',
    '@keyframes dimePageOut{from{opacity:1;transform:translateX(0)}to{opacity:0;transform:translateX(22px)}}',
    '@media (prefers-reduced-motion:reduce){.screen.dime-enter,.screen.dime-exit{animation:none!important}}',
    '/* --- Reference home screen --- */',
    '#home{background:#1e1e1e}',
    '#home .home-head{background:linear-gradient(180deg,#4580cf 0%,#3567ad 42%,#244a7d 74%,#1e1e1e 100%);padding:calc(14px + env(safe-area-inset-top)) 16px 22px;border-radius:0}',
    '#home .home-brand{font-size:34px;font-weight:800;letter-spacing:3px;direction:ltr;text-align:center;color:#fff;line-height:1.1}',
    '#home .home-brand .dime-d{color:#ff2027}',
    '#home .greeting{font-size:17px;font-weight:600;color:#fff}',
    '#home .mini-avatar{background:#fff;color:#111;display:flex;align-items:center;justify-content:center;font-size:25px;overflow:hidden}',
    '#home .round-tool{background:#101418;border:1px solid rgba(255,255,255,.08)}',
    '#home .quick-row{margin-top:24px}',
    '#home .quick{font-size:13px;font-weight:500;color:#fff;line-height:1.5}',
    '#home .quick-circle{width:74px;height:74px;background:#fff;border:3px solid rgba(255,255,255,.6);box-shadow:0 4px 14px rgba(0,0,0,.18)}',
    '#home .promo{margin:20px 14px 0;height:208px;border-radius:26px;background:linear-gradient(90deg,#ffffff 0%,#ffffff 47%,#a8121d 47%,#730c15 100%);box-shadow:0 10px 28px rgba(0,0,0,.28)}',
    '#home .promo-fest{font-size:13px;font-weight:700;color:#333;margin-bottom:8px}',
    '#home .promo-title{font-size:22px;font-weight:800;color:#d92323;line-height:1.4}',
    '#home .promo-sub{font-size:14px;font-weight:500;color:#444;margin-top:8px}',
    '#home .promo-note{font-size:13px;font-weight:600;color:#333;margin-top:10px;line-height:1.7}',
    '#home .promo-art{font-size:58px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.35))}',
    '#home .promo-cta{color:#fff;font-size:16px;font-weight:700}',
    '#home .see-all{margin-top:26px;font-size:16px}',
    '#home .services{padding:24px 18px 0}',
    '#home .service{font-size:14px}',
    '#home .service-circle{width:74px;height:74px;background:#3a3a3a;border:1px solid #4b4b4b}',
    '#home .bottom-nav{border-radius:28px 28px 0 0}'
  ].join('\n');
  document.head.appendChild(style);

  function onReady(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  var ICONS = [
    '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.6" stroke-linejoin="round"><path d="M12 3l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/></svg>',
    '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.6" stroke-linecap="round"><rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/></svg>',
    '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.6" stroke-linejoin="round"><path d="M7 4h10l3 5-8 11L4 9z"/><path d="M4 9h16M12 20L8.5 9l2-5M12 20l3.5-11-2-5"/></svg>',
    '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="18" height="13" rx="3"/><path d="M16 12.5h2M7 6V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v1"/></svg>'
  ];
  var QUICK_LABELS = ['دستیار هوشمند', 'ملت کارت', 'طلای زرین ملت', 'دیما پی'];

  function initHomeReplica() {
    var home = document.getElementById('home');
    if (!home) return;
    var brand = home.querySelector('.home-brand');
    if (brand) brand.innerHTML = '<span class="dime-d">D</span>IME';
    var greeting = home.querySelector('.greeting span');
    if (greeting) greeting.textContent = 'سلام کاربر 👋';
    var avatar = home.querySelector('.mini-avatar');
    if (avatar) avatar.textContent = '🧑';
    home.querySelectorAll('.quick').forEach(function (quick, i) {
      if (QUICK_LABELS[i] && quick.lastElementChild) quick.lastElementChild.textContent = QUICK_LABELS[i];
      var circle = quick.querySelector('.quick-circle');
      if (circle && ICONS[i]) circle.innerHTML = ICONS[i];
    });
    var title = home.querySelector('.promo-title');
    if (title) {
      if (!home.querySelector('.promo-fest')) {
        var fest = document.createElement('div');
        fest.className = 'promo-fest';
        fest.textContent = 'جشنواره 🎉';
        title.parentNode.insertBefore(fest, title);
      }
      title.textContent = '۵۰ میلیارد تومان جایزه';
    }
    var sub = home.querySelector('.promo-sub');
    if (sub) sub.textContent = 'با نصب دیما و دعوت از دوستان';
    var note = home.querySelector('.promo-note');
    if (note) note.textContent = 'هر هفته ۱۰ میلیارد تومان برای ۱۰ نفر';
    var art = home.querySelector('.promo-art');
    if (art) art.textContent = '🎁';
    var cta = home.querySelector('.promo-cta');
    if (cta) cta.textContent = 'همین حالا دعوت کن >';
  }

  function initTransitions() {
    var screens = Array.prototype.slice.call(document.querySelectorAll('.screen'));
    if (!screens.length) return;
    var current = document.querySelector('.screen.active, .screen.show');
    var observer = new MutationObserver(function () {
      var next = document.querySelector('.screen.active, .screen.show');
      if (!next || next === current) return;
      var prev = current;
      current = next;
      if (prev && prev !== next) {
        prev.classList.add('dime-exit');
        setTimeout(function () { prev.classList.remove('dime-exit'); }, 340);
      }
      next.classList.add('dime-enter');
      setTimeout(function () { next.classList.remove('dime-enter'); }, 390);
    });
    screens.forEach(function (screen) {
      observer.observe(screen, { attributes: true, attributeFilter: ['class'] });
    });
  }

  onReady(function () {
    initHomeReplica();
    initTransitions();
  });
})();
