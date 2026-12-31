import pathlib

p = pathlib.Path('dime-app.js')
text = p.read_text(encoding='utf-8')

def rep(old, new):
    global text
    assert text.count(old) == 1, f'expected 1 match, got {text.count(old)}: {old[:70]!r}'
    text = text.replace(old, new)

rep(
    "'@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}'",
    "'@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}',\n"
    "    '#home{background:#202020}',\n"
    "    '#home .home-head{background:linear-gradient(180deg,#4079c6 0%,#3567ac 58%,#244a7d 84%,#202020 100%);padding:14px 16px 24px;border-radius:0}',\n"
    "    '#home .home-brand{font-size:32px;font-weight:800;letter-spacing:3px;direction:ltr;text-align:center;color:#fff;padding:2px 0 10px}',\n"
    "    '#home .home-brand .dime-logo-d{color:#e02424}',\n"
    "    '#home .greeting{font-size:16px;font-weight:600}',\n"
    "    '#home .mini-avatar{background:#ffe9d6;color:#8a5a2b;font-size:20px;display:flex;align-items:center;justify-content:center;font-weight:700}',\n"
    "    '#home .quick-circle{width:72px;height:72px;border:3px solid rgba(255,255,255,.65);box-shadow:0 4px 14px rgba(0,0,0,.18)}',\n"
    "    '#home .quick{font-size:12.5px;line-height:1.5}',\n"
    "    '#home .promo{height:208px;margin:20px 14px 0;border-radius:26px;background:linear-gradient(90deg,#fff 0%,#fff 47%,#8f1420 47%,#5f0b13 100%)}',\n"
    "    '#home .promo-fest{font-size:13px;color:#777;margin-bottom:6px}',\n"
    "    '#home .promo-title{font-size:20px;font-weight:800;color:#d92323;line-height:1.5}',\n"
    "    '#home .promo-sub{font-size:14px;color:#444;margin-top:6px;line-height:1.7}',\n"
    "    '#home .promo-note{font-size:13px;color:#666;margin-top:8px;line-height:1.7}',\n"
    "    '#home .promo-text{top:24px;left:18px;right:auto;width:45%;text-align:right}',\n"
    "    '#home .promo-art{right:24px;left:auto;top:38px;font-size:58px}',\n"
    "    '#home .promo-cta{right:20px;left:auto;bottom:14px;color:#fff;font-weight:700}',\n"
    "    '#home .service-circle{width:72px;height:72px;background:#3b3b3b}',\n"
    "    '#home .see-all{margin-top:26px}'"
)

rep(
    '  onReady(function () {\n    initBalance();',
    '''  function initHomeReplica() {
    var home = document.getElementById('home');
    if (!home) return;
    var brand = home.querySelector('.home-brand');
    if (brand) brand.innerHTML = '<span class="dime-logo-d">D</span>IME';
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
    initBalance();'''
)

p.write_text(text, encoding='utf-8')
print('home replica patched')
