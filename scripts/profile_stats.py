import os,json,urllib.request,html
from collections import Counter
from pathlib import Path
user=os.environ["OWNER"]
def api(path):
    req=urllib.request.Request("https://api.github.com"+path,headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","User-Agent":"profile-stats"})
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
repos=[]
page=1
while True:
    batch=api(f"/users/{user}/repos?per_page=100&page={page}&type=owner")
    repos.extend(batch)
    if len(batch)<100:break
    page+=1
repos=[r for r in repos if not r["fork"] and not r["private"]]
langs=Counter()
for r in repos:langs.update(api("/repos/"+r["full_name"]+"/languages"))
def svg(title,body,height):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="460" height="{height}" viewBox="0 0 460 {height}"><rect x="1" y="1" width="458" height="{height-2}" rx="14" fill="#161b22" stroke="#514274"/><g font-family="Arial,sans-serif" fill="#e6edf3" font-size="15"><text x="24" y="33" fill="#b8a6ff" font-size="20" font-weight="bold">{title}</text>{body}</g></svg>'
out=Path("dist");out.mkdir(exist_ok=True)
rows=[("Repositorios públicos propios",len(repos)),("Estrellas recibidas",sum(r["stargazers_count"] for r in repos)),("Forks recibidos",sum(r["forks_count"] for r in repos)),("Lenguajes detectados",len(langs))]
body="".join(f'<text x="24" y="{65+i*29}">{k}</text><text x="435" y="{65+i*29}" text-anchor="end" fill="#b8a6ff">{v}</text>' for i,(k,v) in enumerate(rows))
(out/"stats.svg").write_text(svg("Estadísticas de GitHub",body,180))
total=sum(langs.values())
colors=["#b8a6ff","#e34f26","#f1e05a","#563d7c","#58a6ff","#8b949e"]
body=""
for i,(name,n) in enumerate(langs.most_common(6)):
    pct=n/total*100
    y=58+i*32
    body+=f'<text x="24" y="{y}">{html.escape(name)}</text><text x="435" y="{y}" text-anchor="end">{pct:.1f}%</text><rect x="24" y="{y+7}" width="412" height="5" rx="2" fill="#30363d"/><rect x="24" y="{y+7}" width="{412*pct/100:.1f}" height="5" rx="2" fill="{colors[i]}"/>'
body+=f'<text x="24" y="{70+32*min(6,len(langs))}" font-size="11" fill="#a1a1aa">Por bytes de código en repositorios públicos propios</text>'
(out/"languages.svg").write_text(svg("Lenguajes más utilizados",body,85+32*min(6,len(langs))))
