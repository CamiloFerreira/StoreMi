import json, os, re, urllib.request, urllib.error

USER = os.environ.get("STORE_USER", "CamiloFerreira")
TOKEN = os.environ.get("GITHUB_TOKEN")

def gh(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "storemi-build",
        **({"Authorization": "Bearer " + TOKEN} if TOKEN else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise

apps, seen = [], set()
for r in gh(f"/users/{USER}/repos?per_page=100&sort=pushed"):
    if r["archived"] or r["private"]:
        continue
    rel = gh(f"/repos/{USER}/{r['name']}/releases/latest")
    apks = [a for a in (rel or {}).get("assets", []) if a["name"].lower().endswith(".apk")]
    base = re.sub(r"-releases$", "", r["name"], flags=re.I)
    for apk in apks:
        # varios APK en un release: cada uno es una app, nombrada por el archivo sin versión
        name = base if len(apks) == 1 else re.sub(r"[-_ ]?v?\d[\w.]*$", "", apk["name"][:-4]) or base
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        apps.append({"name": name, "desc": r["description"] or "", "page": r["html_url"],
                     "icon": f"https://raw.githubusercontent.com/{USER}/{r['name']}/HEAD/icon.png",
                     "version": rel["tag_name"], "date": rel["published_at"],
                     "apk": apk["browser_download_url"], "size": apk["size"]})

apps.sort(key=lambda a: a["date"], reverse=True)
with open("apps.json", "w", encoding="utf-8") as f:
    json.dump(apps, f, ensure_ascii=False, indent=1)
print(len(apps), "apps")
