import json, os, urllib.request, html

BASE = 'https://raw.githubusercontent.com/settop-box/database/main/api/'
def load(name):
    with urllib.request.urlopen(BASE + name + '.json') as r:
        return json.load(r)

channels = load('channels')
feeds = load('feeds')
logos = load('logos')
streams = load('streams')

for c in channels:
    name = c['id'].split('.')[0]
    country = c['country'].lower()
    folder = f'channels/{country}/{name}'
    os.makedirs(folder, exist_ok=True)

    rows = ''
    for f in [x for x in feeds if x['channel'] == c['id']]:
        logo = next((l['url'] for l in logos if l['channel'] == c['id'] and l['feed'] == f['id']), '')
        stream = next((s['url'] for s in streams if s['channel'] == c['id'] and s['feed'] == f['id']), '')
        rows += f"<tr><td>{f['id']}</td><td>{f['languages']}</td><td>{f['format']}</td><td><a href='{stream}'>Play</a></td></tr>"
        if logo and 'logo' not in locals():
            pass
    logo = next((l['url'] for l in logos if l['channel'] == c['id']), '')

    page = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>{html.escape(c['name'])} - SetTop Box</title></head><body>
<img src='{logo}' width='128'>
<h1>{html.escape(c['name'])}</h1>
<p>ID: {c['id']}<br>Country: {c['country']}<br>Category: {c['categories']}<br>
Network: {c['network']}<br>Owner: {c['owners']}<br>
Launched: {c['launched'] or '-'}<br>Website: {c['website'] or '-'}</p>
<table border='1'><tr><th>Feed</th><th>Language</th><th>Format</th><th>Stream</th></tr>{rows}</table>
</body></html>"""
    with open(folder + '/index.html', 'w', encoding='utf-8') as out:
        out.write(page)

print('Done', len(channels), 'channels')
