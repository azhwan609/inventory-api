import pathlib

p = pathlib.Path('dime-app.js')
text = p.read_text(encoding='utf-8')

def rep(old, new):
    global text
    assert text.count(old) == 1, f'expected 1 match, got {text.count(old)}: {old[:70]!r}'
    text = text.replace(old, new)

# 1) Home closeness + page-transition styles, appended last so they win the cascade
old_media = "    '@media(max-width:360px){#home .home-head{padding-inline:12px}#home .quick-circle{width:54px;height:54px}#home .service-circle{width:52px;height:52px}#home .promo-title{font-size:16px}#home .promo-text{width:46%}}'"
new_media = old_media + ",\n" + "\n".join([
    "    '#home .greeting{font-size:15px;gap:8px;color:#fff}'",
    "    '#home .mini-avatar{width:44px;height:44px;font-size:21px}'",
    "    '#home .quick-circle{width:52px;height:52px}'",
    "    '#home .quick{font-size:11px}'",
    "    '#home .promo{margin-top:8px;height:190px}'",
    "    '#home .home-head{padding-bottom:10px}'",
    "    '#home .see-all{margin-top:auto;padding-top:30px;font-size:14px}'",
    "    '#home .spacer{flex:0 0 6px;min-height:6px}'",
    "    '#home .services{padding-top:18px}'",
    "    '#home .service-circle{width:52px;height:52px}'",
    "    '.app{position:relative;overflow-x:clip}'",
    "    '.screen.dime-enter{display:flex!important;animation:dimeIn .36s cubic-bezier(.22,.9,.28,1) both}'",
    "    '.screen.dime-enter-back{display:flex!important;animation:dimeInBack .36s cubic-bezier(.22,.9,.28,1) both}'",
    "    '.screen.dime-leave{display:flex!important;position:absolute;inset:0;width:100%;z-index:8;animation:dimeOut .30s ease both;pointer-events:none}'",
    "    '@keyframes dimeIn{from{opacity:0;transform:translateX(-28px)}to{opacity:1;transform:translateX(0)}}'",
    "    '@keyframes dimeInBack{from{opacity:0;transform:translateX(28px)}to{opacity:1;transform:translateX(0)}}'",
    "    '@keyframes dimeOut{from{opacity:1;transform:translateX(0)}to{opacity:.25;transform:translateX(16px)}}'",
    "    '@media (prefers-reduced-motion:reduce){.screen.dime-enter,.screen.dime-enter-back,.screen.dime-leave{animation:none!important}}'",
])
rep(old_media, new_media)

# 2) Animated screen switching inside bank navigation
rep(
    """    function showBank(id, push) {
      if (!valid[id]) return;
      origShow(id);""",
    """    var animTimer = null;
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
      animateTo(id, push ? 'forward' : 'back');"""
)
rep(
    "if (valid[id]) { origShow(id); current = id; if (id === 'accounts') loadDimeBalance(); }",
    "if (valid[id]) { animateTo(id, 'back'); current = id; if (id === 'accounts') loadDimeBalance(); }"
)
rep("else showBank(back.getAttribute('data-go') || 'accounts', false);", "else showBank(back.getAttribute('data-go') || 'accounts', false);")

# 3) Greeting text selector: the real markup has no .greeting-text class
rep(
    "var greet = home.querySelector('.greeting-text');",
    "var greet = home.querySelector('.greeting span');"
)

p.write_text(text, encoding='utf-8')
print('patched ok')
