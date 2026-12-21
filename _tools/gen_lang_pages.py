"""Build /dahliadex/<lang>/ pages from site_langs.py and link all language versions to each other.
Run with the site folder as argument: py gen_lang_pages.py C:/Users/Klaus/Documents/jensen2"""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_langs import L

SITE = sys.argv[1]
BASE = "https://www.jensen-innovation.com/dahliadex/"
PLAY = "https://play.google.com/store/apps/details?id=com.dahliadex.app"
IOS = "https://apps.apple.com/{}/app/id6832678904"
# every language version: (hreflang, path, native name)
ALL = [("en", "", "English"), ("da", "da/", "Dansk")] + [(d["hreflang"], d["path"] + "/", d["name"]) for d in L.values()]
CODES = ["en", "de", "fr", "es", "it", "nl", "pt", "pl", "ja", "da", "sv", "nb", "fi"]
ICONS = [["🌸", "🔎", "📋"], ["🌱", "📓", "📦", "🔄", "📊", "🧬", "⭐", "💾"], ["❄️", "📚", "🩺", "🔔"], ["🔒", "🌍", "📷"]]
PHOTOS = [
    ("https://commons.wikimedia.org/wiki/File:Dahlia_%27Cafe_au_Lait%27.jpg", "'Café au Lait'", "Cillas", "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 4.0"),
    ("https://commons.wikimedia.org/wiki/File:Dahlia_-_%22Thomas_Edison%22_cultivar.jpg", "'Thomas Edison'", "Mark Twyning", "https://creativecommons.org/licenses/by-sa/3.0/", "CC BY-SA 3.0"),
    ("https://commons.wikimedia.org/wiki/File:20230626_Dahlia_-_Eveline.jpg", "'Eveline'", "James Johnstone", "https://creativecommons.org/licenses/by/2.0/", "CC BY 2.0"),
    ("https://commons.wikimedia.org/wiki/File:Dahlia_%27Arabian_Night%27_-_Hampton_Court_Palace_-_London,_UK_-_DSC07151.jpg", "'Arabian Night'", "Daderot", None, "CC0"),
]
IMG_FILES = ["cafe-au-lait", "thomas-edison", "eveline", "arabian-night"]

def alternates():
    out = [f'  <link rel="alternate" hreflang="{h}" href="{BASE}{p}">' for h, p, _ in ALL]
    out.append(f'  <link rel="alternate" hreflang="x-default" href="{BASE}">')
    return "\n".join(out)

def lang_list(current, label):
    items = []
    for h, p, n in ALL:
        if h == current:
            items.append(f"<strong>{n}</strong>")
        else:
            items.append(f'<a href="/dahliadex/{p}" hreflang="{h}" lang="{h}">{n}</a>')
    return f'      <p class="note">🌍 {label}: ' + " · ".join(items) + "</p>"

def esc(s):
    return html.escape(s, quote=True)

def page(code, d):
    url = BASE + d["path"] + "/"
    app = {
        "@context": "https://schema.org", "@type": "MobileApplication", "name": "DahliaDex",
        "alternateName": d["alt"], "url": url, "inLanguage": d["hreflang"], "description": d["ld_desc"],
        "applicationCategory": "LifestyleApplication", "operatingSystem": "Android, iOS",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": d["cur"]},
        "sameAs": [PLAY, IOS.format(d["store"])], "keywords": d["keywords"],
        "author": {"@type": "Organization", "name": "Jensen Innovation", "url": "https://www.jensen-innovation.com/"},
    }
    faq = {
        "@context": "https://schema.org", "@type": "FAQPage", "inLanguage": d["hreflang"],
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]],
    }
    groups, i = [], 0
    for g, icons in enumerate(ICONS):
        cards = []
        for ic in icons:
            t, p = d["cards"][i]; i += 1
            cards.append(f'        <div class="card feature"><h3><span aria-hidden="true">{ic}</span> {esc(t)}</h3><p>{esc(p)}</p></div>')
        groups.append(f'      <h3>{esc(d["h3"][g])}</h3>\n      <div class="grid">\n' + "\n".join(cards) + "\n      </div>")
    assert i == len(d["cards"]) == 18, (code, len(d["cards"]))
    credits = []
    for link, name, author, lic_url, lic in PHOTOS:
        lic_html = f'<a href="{lic_url}">{lic}</a>' if lic_url else lic
        credits.append(f'<a href="{link}">{name}</a> {d["by"]} {author}, {lic_html}')
    imgs = "\n".join(f'        <img src="/assets/dahlias/{f}.jpg" alt="{esc(a)}" width="640" height="640" loading="lazy">' for f, a in zip(IMG_FILES, d["imgs"]))
    faq_html = "\n".join(f"      <h3>{esc(q)}</h3>\n      <p>{esc(a)}</p>" for q, a in d["faq"])
    play = f'{PLAY}&amp;hl={d["play"]}'
    return f"""<!doctype html>
<html lang="{d['hreflang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(d['title'])}</title>
  <meta name="description" content="{esc(d['desc'])}">
  <link rel="canonical" href="{url}">
{alternates()}
  <link rel="icon" href="/assets/dahliadex-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/style.css">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{d['og']}">
  <meta property="og:title" content="{esc(d['og_title'])}">
  <meta property="og:description" content="{esc(d['og_desc'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="https://www.jensen-innovation.com/assets/dahlias/cafe-au-lait.jpg">
  <script type="application/ld+json">
{json.dumps(app, ensure_ascii=False, indent=2)}
  </script>
  <script type="application/ld+json">
{json.dumps(faq, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  <header class="site">
    <div class="wrap">
      <a class="brand" href="/">Jensen Innovation</a>
      <nav><a href="/portaldex/">PortalDex</a><a href="/dahliadex/{d['path']}/">DahliaDex</a><a href="/dahliadex/privacy/">{esc(d['privacy'])}</a></nav>
    </div>
  </header>

  <main>
    <div class="wrap">
      <div class="hero">
        <img class="icon" src="/assets/dahliadex-icon.svg" alt="{esc(d['icon_alt'])}" width="112" height="112">
        <div class="text">
          <h1>{esc(d['h1'])}</h1>
          <p class="lead">{esc(d['lead'])}</p>
          <div class="stores">
            <a class="btn" href="{play}">{esc(d['btn_play'])}</a>
            <a class="btn" href="{IOS.format(d['store'])}">{esc(d['btn_ios'])}</a>
          </div>
          <p class="platforms"><strong>{esc(d['plat'])}</strong> · {esc(d['plat2'])} · <a href="/dahliadex/" hreflang="en" lang="en">English</a></p>
        </div>
      </div>

      <div class="figures">
{imgs}
      </div>

      <h2>{esc(d['h2_feat'])}</h2>
      <p>{esc(d['feat_intro'])}</p>

{chr(10).join(groups)}

      <h2>{esc(d['h2_faq'])}</h2>
{faq_html}

      <h2>{esc(d['h2_photos'])}</h2>
      <p>{d['photos_p']}</p>

      <h2>{esc(d['h2_contact'])}</h2>
      <p>{d['contact_p']}</p>

      <p class="note">{esc(d['photos_word'])}: {'; '.join(credits)}. {esc(d['cropped'])}</p>
{lang_list(d['hreflang'], esc(d['langs_label']))}
    </div>
  </main>

  <footer class="site">
    <div class="wrap">
      © 2026 Jensen Innovation · <a href="/dahliadex/privacy/">{esc(d['privacy_foot'])}</a> · <a href="mailto:dahlia@jensen-innovation.com">{esc(d['contact'])}</a>
    </div>
  </footer>
</body>
</html>
"""

for code, d in L.items():
    out = os.path.join(SITE, "dahliadex", d["path"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\n").write(page(code, d))
    print("wrote", out)

# English and Danish pages: full hreflang set and the language list
for rel, cur, label in (("dahliadex/index.html", "en", "Languages"), ("dahliadex/da/index.html", "da", "Sprog")):
    p = os.path.join(SITE, rel); s = open(p, encoding="utf-8").read()
    s = re.sub(r'(  <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n)+', alternates() + "\n", s, count=1)
    s = re.sub(r'      <p class="note">🌍 .*?</p>\n', "", s)
    s = s.replace("    </div>\n  </main>", lang_list(cur, label) + "\n    </div>\n  </main>", 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("linked", rel)
