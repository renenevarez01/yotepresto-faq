import requests, html2text

BASE = "https://centrodeayuda.yotepresto.com/api/v2/help_center/es-419/articles.json?per_page=100"

h = html2text.HTML2Text()
h.body_width = 0
h.ignore_images = True

out, url = [], BASE
while url:
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    for a in data["articles"]:
        if a.get("draft"):
            continue
        out.append(
            f"# {a['title']}\n"
            f"Fuente: {a['html_url']}\n"
            f"Actualizado: {a['updated_at']}\n\n"
            f"{h.handle(a['body'] or '')}\n\n---\n"
        )
    url = data.get("next_page")

with open("docs/faq.md", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
