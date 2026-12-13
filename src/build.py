import markdown, os, re, html, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'src')
CSS = """:root{--bg:#f7f9fc;--card:#ffffff;--fg:#1d2433;--muted:#5d6778;--acc:#0f9d58;--line:#e3e8f0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
header,main,footer{max-width:860px;margin:0 auto;padding:0 20px}
header{background:#fff;max-width:none;padding-left:max(20px,calc((100% - 820px)/2));padding-right:max(20px,calc((100% - 820px)/2));display:flex;align-items:center;justify-content:space-between;padding-top:22px;padding-bottom:22px;border-bottom:1px solid var(--line)}
header a.brand{color:var(--fg);font-weight:800;font-size:20px;text-decoration:none;letter-spacing:.3px}
nav a{color:var(--muted);margin-left:18px;text-decoration:none;font-size:15px}nav a:hover{color:var(--fg)}
main{padding-top:28px;padding-bottom:40px}a{color:var(--acc)}h1{font-size:30px;line-height:1.25}h2{margin-top:32px;font-size:21px}
.card{box-shadow:0 2px 10px rgba(20,40,80,.06);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;margin:18px 0}
.btn{display:inline-block;background:var(--acc);color:#fff;font-weight:700;padding:10px 18px;border-radius:10px;text-decoration:none;margin:6px 8px 0 0}
.btn.alt{background:transparent;color:var(--acc);border:1px solid var(--acc)}
code{background:#eef2f7;padding:1px 6px;border-radius:5px}
footer{color:var(--muted);font-size:14px;padding-top:20px;padding-bottom:40px;border-top:1px solid var(--line)}"""
def page(title, body, desc=''):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="/style.css"></head><body>
<header><a class="brand" href="/">GameArtStudioTeam</a><nav><a href="/#games">Games</a><a href="/privacy/viberacer/">Privacy</a><a href="/delete-data/">Delete data</a><a href="/#contact">Contact</a></nav></header>
<main>
{body}
</main>
<footer>&copy; 2026 GameArtStudioTeam &middot; <a href="mailto:support@gameartstudioteam.pp.ua">support@gameartstudioteam.pp.ua</a> &middot; <a href="/privacy/viberacer/">Privacy Policy</a> &middot; <a href="/delete-data/">Delete data</a></footer>
</body></html>
"""
def md(name):
    t = open(os.path.join(src, name), encoding='utf-8').read()
    t = re.sub(r'(?m)^(Effective date|Дата вступления|Developer|Contact|Website|App):(.*)$', r'\1:\2  ', t)
    h = markdown.markdown(t, extensions=['extra', 'sane_lists'])
    h = re.sub(r'(?<!["=>/])(https://[^\s<),;]+[^\s<),;.])', r'<a href="\1">\1</a>', h)
    h = re.sub(r'(?<![\w.:/>"])(support@gameartstudioteam\.pp\.ua)', r'<a href="mailto:\1">\1</a>', h)
    return h
def write(rel, content):
    p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(content)
write('style.css', CSS + '\n')
write('privacy/viberacer/index.html', page('Privacy Policy - Vibe Racer - GameArtStudioTeam', md('privacy-viberacer.md'), 'Privacy policy of the Android game Vibe Racer by GameArtStudioTeam.'))
write('reward-terms/index.html', page('Pre-registration reward terms - Vibe Racer', md('reward-terms.md'), 'Vibe Racer pre-registration reward terms.'))
write('delete-data/index.html', page('Delete your data - Vibe Racer', md('delete-data.md'), 'How to delete your Vibe Racer data.'))
idx = open(os.path.join(src, 'index.body.html'), encoding='utf-8').read()
write('index.html', page('GameArtStudioTeam - mobile games', idx, 'GameArtStudioTeam is an independent studio making casual mobile games for Android.'))
write('404.html', page('Page not found - GameArtStudioTeam', '<h1>Page not found</h1><p><a href="/">Go to the home page</a></p>'))
print('ok')
