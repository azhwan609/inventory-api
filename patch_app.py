import pathlib

def patch(path, pairs):
    p = pathlib.Path(path)
    text = p.read_text(encoding='utf-8')
    for old, new in pairs:
        assert text.count(old) == 1, f'{path}: expected 1 match, got {text.count(old)} for {old[:60]!r}'
        text = text.replace(old, new)
    p.write_text(text, encoding='utf-8')

patch('main.py', [
    (
        'def _html(name: str) -> FileResponse:\n    # no-cache: browsers must pick up new frontend builds right after a Render deploy.\n    return FileResponse(BASE_DIR / name, media_type="text/html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})',
        'def _html(name: str) -> HTMLResponse:\n    # no-cache: browsers must pick up new frontend builds right after a Render deploy.\n    html = (BASE_DIR / name).read_text(encoding="utf-8")\n    html = html.replace("</body>", \'<script src="/static/dime-app.js?v=1"></script></body>\')\n    return HTMLResponse(html, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})'
    ),
    (
        "html = html.replace(\"</body>\", '<script src=\"/static/bank-restore.js?v=4\"></script></body>')",
        "html = html.replace(\"</body>\", '<script src=\"/static/bank-restore.js?v=4\"></script><script src=\"/static/dime-app.js?v=1\"></script></body>')"
    ),
])

patch('dime-app.js', [
    (
        "window.openCards = function () { apply('cards'); history.pushState({ dimeApp: 'dime', screen: 'cards', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#cards'); };",
        "window.openCards = function () { var was = current; apply('cards'); if (was !== 'cards') history.pushState({ dimeApp: 'dime', screen: 'cards', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#cards'); };"
    ),
    (
        "window.openProfile = function () { apply('profile'); history.pushState({ dimeApp: 'dime', screen: 'profile', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#profile'); };",
        "window.openProfile = function () { var was = current; apply('profile'); if (was !== 'profile') history.pushState({ dimeApp: 'dime', screen: 'profile', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#profile'); };"
    ),
    (
        "window.goHome = function () {\n      if (history.state && history.state.idx > 0) history.back();\n      else { apply('home'); history.replaceState({ dimeApp: 'dime', screen: 'home', idx: 0 }, '', '#home'); }\n    };",
        "window.goHome = function () {\n      var was = current;\n      apply('home');\n      if (was !== 'home') history.pushState({ dimeApp: 'dime', screen: 'home', idx: ((history.state && history.state.idx) || 0) + 1 }, '', '#home');\n    };"
    ),
])
print('patched ok')
