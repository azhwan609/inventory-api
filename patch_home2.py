import pathlib
p = pathlib.Path('dime-app.js')
text = p.read_text(encoding='utf-8')
old = "'#home .see-all{margin-top:26px}'"
new = ("'#home .see-all{margin-top:64px}',\n"
       "    '#home .services{padding-top:36px}',\n"
       "    '#home .home-head{padding:10px 16px 16px}',\n"
       "    '#home .quick-circle{width:68px;height:68px}'")
assert text.count(old) == 1, text.count(old)
p.write_text(text.replace(old, new), encoding='utf-8')
print('spacing refined')
