import json, os, urllib.request, html
BASE='https://raw.githubusercontent.com/settop-box/database/main/api/'
def load(n):
    with urllib.request.urlopen(BASE+n+'.json') as r: return json.load(r)
channels,feeds,logos,streams=load('channels'),load('feeds'),load('logos'),load('streams')
countries={x['code']:x['name'] for x in load('countries')}
categories={x['id']:x['name'] for x in load('categories')}
languages={x['code']:x['name'] for x in load('languages')}
CSS="""*{box-sizing:border-box}body{font-family:system-ui,Arial;margin:0;background:#f9fafb;color:#111;font-size:14px}
header{background:#fff;border-bottom:1px solid #e5e7eb;padding:10px 16px;display:flex;gap:16px;align-items:center}
header b{font-size:15px}header input{border:1px solid #ddd;border-radius:6px;padding:6px 10px;width:220px}
main{max-width:760px;margin:18px auto;padding:0 12px}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:18px;margin-bottom:16px}
.logo{display:block;margin:14px auto;max-width:220px;max-height:160px;object-fit:contain}
.row{display:grid;grid-template-columns:170px 1fr;padding:7px 0}
.k{color:#6b7280;font-size:13px}a{color:#111}
details{border:1px solid #e5e7eb;border-radius:8px;margin:10px 0;padding:12px}
summary{cursor:pointer;font-weight:600}.tag{background:#f3f4f6;border-radius:4px;padding:2px 8px;font-size:12px;margin-left:40%}"""
def rows(pairs):
    return ''.join(f"<div class='row'><div class='k'>{k}</div><div>{v}</div></div>" for k,v in pairs)
for c in channels:
    name,country=c['id'].split('.')[0],c['country'].lower()
    folder=f'channels/{country}/{name}';os.makedirs(folder,exist_ok=True)
    logo=next((l['url'] for l in logos if l['channel']==c['id']),'')
    myfeeds=[f for f in feeds if f['channel']==c['id']]
    langs=sorted({languages.get(x,x) for f in myfeeds for x in f['languages'].split(';') if x})
    areas=sorted({countries.get(x[2:],x) if x.startswith('c/') else x for f in myfeeds for x in f['broadcast_area'].split(';') if x})
    info=rows([('id',c['id']),('name',html.escape(c['name'])),('network',c['network'] or '-'),
    ('owners',c['owners'].replace(';',', ') or '-'),('country',countries.get(c['country'],c['country'])),
    ('broadcast_area',', '.join(areas)),('timezones',', '.join(sorted({f['timezones'] for f in myfeeds}))),
    ('languages',', '.join(langs)),('categories',', '.join(categories.get(x,x) for x in c['categories'].split(';'))),
    ('is_nsfw',c['is_nsfw'].lower()),('formats',', '.join(f['format'] for f in myfeeds)),
    ('launched',c['launched'] or '-'),('website',f"<a href='{c['website']}'>{c['website']}</a>" if c['website'] else '-')])
    feedhtml=''
    for i,f in enumerate(myfeeds):
        stream=next((s['url'] for s in streams if s['channel']==c['id'] and s['feed']==f['id']),'')
        feedhtml+=f"""<details {'open' if i==0 else ''}><summary>{f['id']}<span class='tag'>{f['id']}</span></summary>
        {rows([('id',f['id']),('name',f['name']),('is_main',f['is_main'].lower()),
        ('broadcast_area',', '.join(areas)),('timezones',f['timezones']),
        ('languages',', '.join(languages.get(x,x) for x in f['languages'].split(';'))),
        ('format',f['format']),('stream',f"<a href='{stream}'>Play</a>")])}</details>"""
    page=f"""<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>{html.escape(c['name'])} - settop-box</title><style>{CSS}</style></head><body>
<header><b>⬡ settop-box</b><input placeholder='Search'></header>
<main><div class='card'><div>{html.escape(c['name'])}</div><img class='logo' src='{logo}'>{info}</div>
<div class='card'><b>⑂ Feeds</b>{feedhtml}</div></main></body></html>"""
    open(folder+'/index.html','w',encoding='utf-8').write(page)
print('Done',len(channels))
