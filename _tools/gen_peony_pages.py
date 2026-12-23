"""Build /peonydex/<lang>/ pages from peony_langs.py and link all language versions to each other.
Same approach as gen_lang_pages.py (DahliaDex). Run with the site folder as argument:
    py gen_peony_pages.py C:/Users/Klaus/Documents/jensen2"""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_langs import L as DAHLIA   # shared per-language words (privacy, contact, "by", ...)
from peony_langs import T

SITE = sys.argv[1]
BASE = "https://www.jensen-innovation.com/peonydex/"
PLAY = "https://play.google.com/store/apps/details?id=com.peonydex.app"
IOS = "https://apps.apple.com/{}/app/id6840466784"
SHARED = ("name", "path", "hreflang", "og", "cur", "privacy", "privacy_foot", "contact", "langs_label", "photos_word",
          "by", "cropped", "store", "play", "btn_play", "btn_ios")
for code, d in T.items():
    if code in DAHLIA:
        for k in SHARED:
            d.setdefault(k, DAHLIA[code][k])
ORDER = ["da", "de", "fr", "es", "it", "nl", "pt", "pl", "ja", "sv", "nb", "fi"]
ALL = [("en", "", "English")] + [(T[c]["hreflang"], T[c]["path"] + "/", T[c]["name"]) for c in ORDER]
ICONS = ["🌸", "🔎", "🌱", "🧬", "📖", "📅", "🩺", "⭐", "💾", "🔒", "🌍"]
PHOTOS = [
    ("https://commons.wikimedia.org/wiki/File:Paeonia_%27Sarah_Bernhardt%27_-_geograph.org.uk_-_5814198.jpg", "'Sarah Bernhardt'", "Jonathan Billinger", "https://creativecommons.org/licenses/by-sa/2.0/", "CC BY-SA 2.0"),
    ("https://commons.wikimedia.org/wiki/File:Pfingstrose_%27Coral_Charm%27_im_botanischen_Garten_M%C3%BCnchen-Nymphenburg_01.jpg", "'Coral Charm'", "Kritzolina", "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 4.0"),
    ("https://commons.wikimedia.org/wiki/File:Paeonia_%27Bartzella%27_1.jpg", "'Bartzella'", "Captain-tucker", "https://creativecommons.org/licenses/by-sa/3.0/", "CC BY-SA 3.0"),
    ("https://commons.wikimedia.org/wiki/File:Paeonia_%27Red_Charm%27.jpg", "'Red Charm'", "Claire Houck", "https://creativecommons.org/licenses/by-sa/2.0/", "CC BY-SA 2.0"),
]
IMG_FILES = ["sarah-bernhardt", "coral-charm", "bartzella", "red-charm"]


def alternates():
    out = [f'  <link rel="alternate" hreflang="{h}" href="{BASE}{p}">' for h, p, _ in ALL]
    out.append(f'  <link rel="alternate" hreflang="x-default" href="{BASE}">')
    return "\n".join(out)


def lang_list(current, label):
    items = [f"<strong>{n}</strong>" if h == current else f'<a href="/peonydex/{p}" hreflang="{h}" lang="{h}">{n}</a>'
             for h, p, n in ALL]
    return f'      <p class="note">🌍 {label}: ' + " · ".join(items) + "</p>"


def credits(by):
    out = []
    for link, name, author, lic_url, lic in PHOTOS:
        out.append(f'<a href="{link}">{name}</a> {by} {author}, <a href="{lic_url}">{lic}</a>')
    return "; ".join(out)


def esc(s):
    return html.escape(s, quote=True)


def page(d):
    url = BASE + d["path"] + "/"
    app = {
        "@context": "https://schema.org", "@type": "MobileApplication", "name": "PeonyDex",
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
    assert len(d["cards"]) == len(ICONS), d["path"]
    cards = "\n".join(f'        <div class="card feature"><h3><span aria-hidden="true">{ic}</span> {esc(t)}</h3><p>{esc(p)}</p></div>'
                      for ic, (t, p) in zip(ICONS, d["cards"]))
    imgs = "\n".join(f'        <img src="/assets/peonies/{f}.jpg" alt="{esc(a)}" width="640" height="640" loading="lazy">'
                     for f, a in zip(IMG_FILES, d["imgs"]))
    faq_html = "\n".join(f"      <h3>{esc(q)}</h3>\n      <p>{esc(a)}</p>" for q, a in d["faq"])
    return f"""<!doctype html>
<html lang="{d['hreflang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(d['title'])}</title>
  <meta name="description" content="{esc(d['desc'])}">
  <link rel="canonical" href="{url}">
{alternates()}
  <link rel="icon" href="/assets/peonydex-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/style.css">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{d['og']}">
  <meta property="og:title" content="{esc(d['og_title'])}">
  <meta property="og:description" content="{esc(d['og_desc'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="https://www.jensen-innovation.com/assets/peonies/sarah-bernhardt.jpg">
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
      <nav><a href="/portaldex/">PortalDex</a><a href="/dahliadex/{d['path']}/">DahliaDex</a><a href="/peonydex/{d['path']}/">PeonyDex</a><a href="/tulipdex/{d['path']}/">TulipDex</a><a href="/rosedex/{d['path']}/">RoseDex</a><a href="/peonydex/privacy/">{esc(d['privacy'])}</a></nav>
    </div>
  </header>

  <main>
    <div class="wrap">
      <div class="hero">
        <img class="icon" src="/assets/peonydex-icon.svg" alt="{esc(d['icon_alt'])}" width="112" height="112">
        <div class="text">
          <h1>{esc(d['h1'])}</h1>
          <p class="lead">{esc(d['lead'])}</p>
          <div class="stores">
            <a class="btn" href="{PLAY}&amp;hl={d['play']}">{esc(d['btn_play'])}</a>
            <a class="btn" href="{IOS.format(d['store'])}">{esc(d['btn_ios'])}</a>
          </div>
          <p class="platforms"><strong>{esc(d['plat'])}</strong> · {esc(d['plat2'])} · <a href="/peonydex/" hreflang="en" lang="en">English</a></p>
        </div>
      </div>

      <div class="figures">
{imgs}
      </div>

      <h2>{esc(d['h2_feat'])}</h2>
      <p>{esc(d['feat_intro'])}</p>
      <div class="grid">
{cards}
      </div>

      <h2>{esc(d['h2_faq'])}</h2>
{faq_html}

      <h2>{esc(d['h2_photos'])}</h2>
      <p>{d['photos_p']}</p>

      <h2>{esc(d['h2_contact'])}</h2>
      <p>{d['contact_p']}</p>

      <p class="note">{esc(d['photos_word'])}: {credits(esc(d['by']))}. {esc(d['cropped'])}</p>
{lang_list(d['hreflang'], esc(d['langs_label']))}
    </div>
  </main>

  <footer class="site">
    <div class="wrap">
      © 2026 Jensen Innovation · <a href="/peonydex/privacy/">{esc(d['privacy_foot'])}</a> · <a href="mailto:peony@jensen-innovation.com">{esc(d['contact'])}</a>
    </div>
  </footer>
</body>
</html>
"""


for code in ORDER:
    d = T[code]
    out = os.path.join(SITE, "peonydex", d["path"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\n").write(page(d))
    print("wrote", out)

# English page: full hreflang set and the language list (rerunnable)
p = os.path.join(SITE, "peonydex", "index.html")
s = open(p, encoding="utf-8").read()
s = re.sub(r'(  <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n)+', "", s)
s = s.replace('  <link rel="canonical" href="https://www.jensen-innovation.com/peonydex/">\n',
              '  <link rel="canonical" href="https://www.jensen-innovation.com/peonydex/">\n' + alternates() + "\n", 1)
s = re.sub(r'      <p class="note">🌍 .*?</p>\n', "", s)
s = s.replace("    </div>\n  </main>", lang_list("en", "Languages") + "\n    </div>\n  </main>", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("linked peonydex/index.html")
