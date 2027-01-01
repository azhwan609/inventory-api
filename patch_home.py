import pathlib
p = pathlib.Path('main.py')
text = p.read_text(encoding='utf-8')
pairs = [
    (
        '    html = html.replace("</body>", \'<script src="/static/dime-app.js?v=3"></script></body>\')',
        '    html = html.replace("</body>", \'<script src="/static/dime-app.js?v=3"></script><script src="/static/dime-home.js?v=1"></script></body>\')'
    ),
    (
        '    html = html.replace("</body>", \'<script src="/static/bank-restore.js?v=4"></script><script src="/static/dime-app.js?v=3"></script></body>\')',
        '    html = html.replace("</body>", \'<script src="/static/bank-restore.js?v=4"></script><script src="/static/dime-app.js?v=3"></script><script src="/static/dime-home.js?v=1"></script></body>\')'
    ),
]
for old, new in pairs:
    assert text.count(old) == 1, f'expected 1 match got {text.count(old)}'
    text = text.replace(old, new)
p.write_text(text, encoding='utf-8')
print('patched ok')
