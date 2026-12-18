import json, os, urllib.request, html
BASE = 'https://raw.githubusercontent.com/settop-box/database/main/api/'
def load(name):
    with urllib.request.urlopen(BASE + name + '.json') as r:
        return json.load(r)
channels, feeds, logos, streams = load('channels'), load('feeds'), load('logos'), load('streams')
countries = {x['code']: x for x in load('countries')}
categories = {x['id']: x['name'] for x in load('categories')}
languages = {x['code']: x['name'] for x in load('languages')}
CSS = """body{font-family:system-ui,Arial;margin:0;background:#f6f7f9;color:#111}
main{max-width:900px;margin:auto;padding:20px}
.card{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 4px #0002}
.logo{width:128px;height:128px;object-fit:contain}
table{width:100%;border-collapse:collapse;margin-top:16px}
th,td{border-bottom:1px solid #ddd;padding:10px;text-align:left}
a{color:#0969da;text-decoration:none;font-weight:600}
.label{color:#666;width:140px}"""
for c in channels:
    name, country = c['id'].split('.')[0], c['country'].lower()
    folder = f'channels/{country}/{name}'
    os.makedirs(folder, exist_ok=True)
    logo = next((l['url'] for l in logos if l['channel'] == c['id']), '')
    co = countries.get(c['country'], {})
    rows = ''
    for f in [x for x in feeds if x['channel'] == c['id']]:
        stream = next((s['url'] for s in streams if s['channel'] == c['id'] and s['feed'] == f['id']), '')
        lang = ', '.join(languages.get(x, x) for x in f['languages'].split(';') if x)
        rows += f"<tr><td>{f['id']}</td><td>{lang}</td><td>{f['format']}</td><td><a href='{stream}'>▶ Play</a></td></tr>"
    cats = ', '.join(categories.get(x, x) for x in c['categories'].split(';') if x)
    page = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>{html.escape(c['name'])} - SetTop Box</title><style>{CSS}</style></head>
<body><main><div class='card'>
<img class='logo' src='{logo}'><h1>{html.escape(c['name'])}</h1>
<table>
<tr><td class='label'>ID</td><td>{c['id']}</td></tr>
<tr><td class='label'>Country</td><td>{co.get('flag','')} {co.get('name',c['country'])}</td></tr>
<tr><td class='label'>Category</td><td>{cats}</td></tr>
<tr><td class='label'>Network</td><td>{c['network'] or '-'}</td></tr>
<tr><td class='label'>Owner</td><td>{c['owners'] or '-'}</td></tr>
<tr><td class='label'>Launched</td><td>{c['launched'] or '-'}</td></tr>
<tr><td class='label'>Website</td><td>{c['website'] or '-'}</td></tr>
</table>
<h2>Feeds</h2>
<table><tr><th>Feed</th><th>Language</th><th>Format</th><th>Stream</th></tr>{rows}</table>
</div></main></body></html>"""
    open(folder + '/index.html', 'w', encoding='utf-8').write(page)
print('Done', len(channels))
