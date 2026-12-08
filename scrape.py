import glob, os, re, unicodedata, requests, html2text

API = "https://centrodeayuda.yotepresto.com/api/v2/help_center/es-419"

h = html2text.HTML2Text()
h.body_width = 0
h.ignore_images = True


def fetch(path, key):
    items, url = [], f"{API}/{path}.json?per_page=100"
    while url:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        data = r.json()
        items += data[key]
        url = data.get("next_page")
    return items


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


categories = fetch("categories", "categories")
sections = fetch("sections", "sections")
articles = [a for a in fetch("articles", "articles") if not a.get("draft")]

# Orden del centro de ayuda: posición y, en empate, orden de la API (estable)
categories.sort(key=lambda c: c["position"])
sections.sort(key=lambda s: s["position"])

# Un archivo por categoría: docs/<categoria>.md
files = {}
for c in categories:
    out = [f"# {c['name']}\n"]
    for s in (s for s in sections if s["category_id"] == c["id"]):
        out.append(f"## {s['name']}\n")
        arts = sorted(
            (a for a in articles if a["section_id"] == s["id"]),
            key=lambda a: (a["position"], a["title"]),
        )
        for a in arts:
            body = re.sub(r"^#+\s*", "#### ", h.handle(a["body"] or ""), flags=re.M)
            out.append(
                f"### {a['title']}\n"
                f"Fuente: {a['html_url']}\n"
                f"Actualizado: {a.get('edited_at') or a['updated_at']}\n\n"
                f"{body}\n\n---\n"
            )
    files[f"docs/{slug(c['name'])}.md"] = "\n".join(out)

# Quita archivos .md viejos (p. ej. faq.md o categorías que ya no existen)
for old in glob.glob("docs/*.md"):
    if old.replace(os.sep, "/") not in files:
        os.remove(old)

for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
