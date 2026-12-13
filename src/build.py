# Builds the static site of GameArtStudioTeam from src/ into the repo root (served by GitHub Pages).
# Usage: python src/build.py   (needs: pip install markdown)
# Games come from src/games.json; each game has src/games/<slug>/privacy.md and delete.md
# (+ optional terms.md -> /terms/<slug>/, + optional extra pages).
import markdown, os, re, html, json, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'src')
SITE = 'https://gameartstudioteam.pp.ua'
MAIL = 'support@gameartstudioteam.pp.ua'
STUDIO = 'GameArtStudioTeam'

CSS = """:root{--bg:#f7f9fc;--card:#ffffff;--fg:#1d2433;--muted:#5d6778;--acc:#0f9d58;--line:#e3e8f0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
header,main,footer{max-width:860px;margin:0 auto;padding:0 20px}
header{background:#fff;max-width:none;padding-left:max(20px,calc((100% - 820px)/2));padding-right:max(20px,calc((100% - 820px)/2));display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;padding-top:22px;padding-bottom:22px;border-bottom:1px solid var(--line)}
header a.brand{color:var(--fg);font-weight:800;font-size:20px;text-decoration:none;letter-spacing:.3px}
nav a{color:var(--muted);margin-left:18px;text-decoration:none;font-size:15px}nav a:hover{color:var(--fg)}
main{padding-top:28px;padding-bottom:40px}a{color:var(--acc)}h1{font-size:30px;line-height:1.25}h2{margin-top:32px;font-size:21px}
.card{box-shadow:0 2px 10px rgba(20,40,80,.06);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;margin:18px 0}
.game{display:flex;gap:18px;align-items:flex-start}.game img{width:96px;height:96px;border-radius:22px;flex:none}.game h3{margin:0 0 4px}
.btn{display:inline-block;background:var(--acc);color:#fff;font-weight:700;padding:10px 18px;border-radius:10px;text-decoration:none;margin:6px 8px 0 0}
.btn.alt{background:transparent;color:var(--acc);border:1px solid var(--acc)}
ul.list{padding-left:20px}ul.list li{margin:6px 0}
code{background:#eef2f7;padding:1px 6px;border-radius:5px}
footer{color:var(--muted);font-size:14px;padding-top:20px;padding-bottom:40px;border-top:1px solid var(--line)}
@media(max-width:560px){.game{flex-direction:column}nav a{margin:0 14px 0 0}}"""


def page(title, body, desc=''):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="/style.css"></head><body>
<header><a class="brand" href="/">{STUDIO}</a><nav><a href="/#games">Games</a><a href="/privacy/">Privacy</a><a href="/delete-data/">Delete data</a><a href="/#contact">Contact</a></nav></header>
<main>
{body}
</main>
<footer>&copy; 2026 {STUDIO} &middot; <a href="mailto:{MAIL}">{MAIL}</a> &middot; <a href="/privacy/">Privacy policies</a> &middot; <a href="/delete-data/">Delete data</a> &middot; <a href="/terms/">Terms of use</a></footer>
</body></html>
"""


def md_text(t):
    # Header lines "Key: value" keep their own line (markdown hard break).
    t = re.sub(r'(?m)^(Effective date|Last updated|Developer|Contact|Website|App):(.*)$', r'\1:\2  ', t)
    h = markdown.markdown(t, extensions=['extra', 'sane_lists'])
    h = re.sub(r'(?<!["=>/])(https://[^\s<),;]+[^\s<),;.])', r'<a href="\1">\1</a>', h)
    h = re.sub(r'(?<![\w.:/>"])(' + re.escape(MAIL) + ')', r'<a href="mailto:\1">\1</a>', h)
    return h


def md(rel):
    return md_text(open(os.path.join(src, rel), encoding='utf-8').read())


def write(rel, content):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(content)


def esc(s):
    return html.escape(s, quote=True)


games = json.load(open(os.path.join(src, 'games.json'), encoding='utf-8'))
errors = []
for g in games:
    for k in ('slug', 'name', 'package', 'short'):
        if not g.get(k):
            errors.append(f"{g.get('slug', '?')}: missing '{k}'")
    opt = ['terms.md'] if os.path.exists(os.path.join(src, 'games', g.get('slug', ''), 'terms.md')) else []
    for f in ['privacy.md', 'delete.md'] + opt + [x.get('md', '') for x in g.get('extra_pages', [])]:
        p = os.path.join(src, 'games', g.get('slug', ''), f)
        if not os.path.exists(p):
            errors.append(f"{g.get('slug')}: missing src/games/{g.get('slug')}/{f}")
        elif '{{' in open(p, encoding='utf-8').read() or 'TEMPLATE RULE' in open(p, encoding='utf-8').read():
            errors.append(f"{g.get('slug')}: src/games/{g.get('slug')}/{f} still has template placeholders ({{{{...}}}} or TEMPLATE RULES)")
    if g.get('icon') and not os.path.exists(os.path.join(root, g['icon'].lstrip('/'))):
        errors.append(f"{g['slug']}: icon file {g['icon']} not found")
if len({g['slug'] for g in games}) != len(games):
    errors.append('duplicate slug in games.json')
if errors:
    sys.exit('games.json errors:\n  ' + '\n  '.join(errors))

write('style.css', CSS + '\n')

cards, priv_items, del_items, terms_items = [], [], [], []
for g in games:
    s, name = g['slug'], g['name']
    play = g.get('store_url') or f"https://play.google.com/store/apps/details?id={g['package']}"
    # Per-game pages.
    write(f'privacy/{s}/index.html', page(g.get('privacy_title', f'Privacy Policy for {name}') + f' - {STUDIO}',
          md(f'games/{s}/privacy.md'), f'Privacy policy of the Android game {name} by {STUDIO}.'))
    write(f'delete-data/{s}/index.html', page(g.get('delete_title', f'Delete your data - {name}'),
          md(f'games/{s}/delete.md'), f'How to delete your {name} data.'))
    extra_btns = ''
    has_terms = os.path.exists(os.path.join(src, 'games', s, 'terms.md'))
    if has_terms:
        write(f'terms/{s}/index.html', page(g.get('terms_title', f'Terms of Use - {name}'),
              md(f'games/{s}/terms.md'), f'Terms of use of the Android game {name} by {STUDIO}.'))
        extra_btns += f'\n<a class="btn alt" href="/terms/{esc(s)}/">Terms of Use</a>'
        terms_items.append(f'<li><a href="/terms/{esc(s)}/">{esc(name)}</a></li>')
    for x in g.get('extra_pages', []):
        write(f"{x['path'].strip('/')}/index.html", page(x['title'], md(f"games/{s}/{x['md']}"), x.get('desc', x['title'])))
        extra_btns += f'\n<a class="btn alt" href="/{esc(x["path"].strip("/"))}/">{esc(x["label"])}</a>'
    icon = f'<img src="{esc(g["icon"])}" alt="{esc(name)} icon">' if g.get('icon') else ''
    cards.append(f"""<div class="card game" id="{esc(s)}">{icon}<div>
<h3>{esc(name)}</h3>
<p>{esc(g['short'])}</p>
<a class="btn" href="{esc(play)}">Get it on Google Play</a>
<a class="btn alt" href="/privacy/{esc(s)}/">Privacy Policy</a>
<a class="btn alt" href="/delete-data/{esc(s)}/">Delete my data</a>{extra_btns}
</div></div>""")
    priv_items.append(f'<li><a href="/privacy/{esc(s)}/">{esc(name)}</a> <span style="color:var(--muted)">(<code>{esc(g["package"])}</code>)</span></li>')
    del_items.append(f'<li><a href="/delete-data/{esc(s)}/">{esc(name)}</a></li>')

home = open(os.path.join(src, 'site', 'home.html'), encoding='utf-8').read().replace('{{GAMES}}', '\n'.join(cards))
write('index.html', page(f'{STUDIO} - mobile games', home, f'{STUDIO} is an independent studio making casual mobile games for Android.'))

write('privacy/index.html', page(f'Privacy policies - {STUDIO}', f"""<h1>Privacy policies</h1>
<p>Every game by {STUDIO} has its own privacy policy, because each game uses its own set of services (ads, analytics, purchases).</p>
<div class="card"><ul class="list">
{chr(10).join(priv_items)}
</ul></div>
<p>Questions about privacy: <a href="mailto:{MAIL}">{MAIL}</a>. To delete your data, see <a href="/delete-data/">Delete your data</a>.</p>""",
      f'Privacy policies of the games by {STUDIO}.'))

write('delete-data/index.html', page(f'Delete your data - {STUDIO}', f"""<h1>Delete your data</h1>
<p>Our games have no accounts and no server of our own, so most of your data is stored only on your device. Choose your game for the exact steps:</p>
<div class="card"><ul class="list">
{chr(10).join(del_items)}
</ul></div>
<h2>Request deletion by e-mail</h2>
<p>For any of our games you can write to <a href="mailto:{MAIL}">{MAIL}</a> with the subject "Delete my data - &lt;game name&gt;". Tell us the approximate date you played and, if you can, your device model. We reply within 30 days and ask our service providers (for example Google) to delete data linked to your device where they allow it.</p>
<p>You can also reset or delete your Android advertising ID in Android Settings &gt; Google &gt; Ads. Uninstalling a game deletes its local save.</p>""",
      f'How to delete your data in the games by {STUDIO}.'))

write('terms/index.html', page(f'Terms of use - {STUDIO}', f"""<h1>Terms of use</h1>
<p>Terms of use of the games by {STUDIO}:</p>
<div class="card"><ul class="list">
{chr(10).join(terms_items) or '<li>No game has separate terms yet.</li>'}
</ul></div>
<p>Questions: <a href="mailto:{MAIL}">{MAIL}</a>.</p>""", f'Terms of use of the games by {STUDIO}.'))

write('404.html', page(f'Page not found - {STUDIO}', '<h1>Page not found</h1><p><a href="/">Go to the home page</a></p>'))

urls = ['/', '/privacy/', '/delete-data/', '/terms/'] + [f'/privacy/{g["slug"]}/' for g in games] + [f'/delete-data/{g["slug"]}/' for g in games] \
    + [f'/terms/{g["slug"]}/' for g in games if os.path.exists(os.path.join(src, 'games', g['slug'], 'terms.md'))] \
    + [f'/{x["path"].strip("/")}/' for g in games for x in g.get('extra_pages', [])]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
print('ok:', len(games), 'game(s),', len(urls), 'pages')
