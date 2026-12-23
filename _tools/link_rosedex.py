"""Links RoseDex into the rest of the site. Run ONCE AT LAUNCH, when RoseDex is live in both stores and APPSTORE_ID
is set in gen_rose_pages.py (rerun that first):

    py link_rosedex.py C:/Users/Klaus/Documents/jensen2

- every page whose menu links TulipDex gets a RoseDex link after it (same language folder), and so do the menu
  templates in gen_peony_pages.py and gen_tulip_pages.py, so a rebuild keeps it
- the home page: description and a RoseDex card after TulipDex
- sitemap.xml: the RoseDex pages
- llms.txt and llms-full.txt: a RoseDex section
Safe to run twice: each step is skipped when RoseDex is already there. Written 2026-12-22, not yet run.
"""
import glob, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SITE = sys.argv[1]
TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(TOOLS, "gen_rose_pages.py"), encoding="utf-8").read()
APPSTORE_ID = re.search(r'APPSTORE_ID = "([^"]*)"', SRC).group(1)
if not APPSTORE_ID.isdigit():
    sys.exit("Set APPSTORE_ID in gen_rose_pages.py (and rerun it) before linking RoseDex into the site.")
IOS = f"https://apps.apple.com/app/id{APPSTORE_ID}"
PLAY = "https://play.google.com/store/apps/details?id=com.rosedex.app"
BASE = "https://www.jensen-innovation.com/rosedex/"
PATHS = ["da", "de", "fr", "es", "it", "nl", "pt", "pl", "ja", "sv", "no", "fi"]
NAMES = ["Dansk", "Deutsch", "Français", "Español", "Italiano", "Nederlands", "Português", "Polski", "日本語",
         "Svenska", "Norsk", "Suomi"]
TODAY = "2026-12-22"


def rw(path, fn):
    s = open(path, encoding="utf-8").read()
    t = fn(s)
    if t != s:
        open(path, "w", encoding="utf-8", newline="\n").write(t)
        print("updated", os.path.relpath(path, SITE))


# 1. menus: <a href="/tulipdex/xx/">TulipDex</a> → + <a href="/rosedex/xx/">RoseDex</a>
NAV = re.compile(r'(<a href="/tulipdex/((?:\{d\[\'path\'\]\}/|[a-z]{2}/)?)">TulipDex</a>)(?!<a href="/rosedex)')


def nav(s):
    return "\n".join(NAV.sub(lambda m: m.group(1) + f'<a href="/rosedex/{m.group(2)}">RoseDex</a>', line)
                     if "<nav>" in line else line for line in s.split("\n"))


for f in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    if os.sep + "rosedex" + os.sep not in f:
        rw(f, nav)
for g in ("gen_peony_pages.py", "gen_tulip_pages.py"):
    rw(os.path.join(TOOLS, g), nav)

# 2. home page
CARD = f"""

      <h2>RoseDex</h2>
      <a class="card app-card" href="/rosedex/">
        <img src="/assets/rosedex-icon.svg" alt="RoseDex app icon" width="64" height="64">
        <div>
          <h3>RoseDex</h3>
          <p>Nearly 3,400 rose varieties with code names and breeders, a garden journal and a care guide timed to your frost dates. Offline, no account.</p>
        </div>
      </a>
      <p class="platforms">On Google Play and the App Store · <a href="/rosedex/">Learn more</a></p>"""


def home(s):
    if 'href="/rosedex/"' in s.split("<main>")[-1]:
        return s
    s = s.replace("and TulipDex, the tulip variety catalog and garden journal.",
                  "TulipDex, the tulip variety catalog and garden journal, and RoseDex, the rose variety catalog and garden journal.")
    anchor = '<p class="platforms">On Google Play and the App Store · <a href="/tulipdex/">Learn more</a></p>'
    assert anchor in s, "home: TulipDex card not found"
    return s.replace(anchor, anchor + CARD, 1)


rw(os.path.join(SITE, "index.html"), home)

# 3. sitemap
def sitemap(s):
    if "/rosedex/" in s:
        return s
    urls = [BASE] + [BASE + p + "/" for p in PATHS] + [BASE + "privacy/"]
    add = "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
    return s.replace("</urlset>", add + "</urlset>")


rw(os.path.join(SITE, "sitemap.xml"), sitemap)

# 4. llms
DESC = (f"RoseDex is a free rose app for gardeners by Jensen Innovation: a rose variety catalog and garden journal, on "
        f"Google Play ({PLAY}) and the App Store for iPhone ({IOS}). It lists nearly 3,400 rose varieties (hybrid teas, "
        "floribundas, grandifloras, shrub and English roses, climbers, ramblers, ground cover, miniatures, polyanthas, old "
        "garden and species roses) with breeder and year, registered code name (search finds a rose by its code name, "
        "e.g. KORbin = Iceberg), flower form, colour, flowering, fragrance, height and other names, and has My Garden "
        "(photos, beds, notes, star ratings and a dated journal: planted, pruned, first bloom, fed, with a season report), "
        "own varieties, a Wishlist, a 22-article care guide (buying, planting, graft depth, pruning, feeding, black spot, "
        "mildew, pests, suckers, winter protection) with a problem finder, and reminders timed to your own frost dates in "
        "both hemispheres. Backup and restore to one file and CSV export. Camera identification is planned and not in the "
        "first version. Free; no account, no ads, no tracking; works offline; 13 languages, chosen in the app; "
        "centimetres or inches.")
LANG_LINKS = ", ".join(f"[{n}]({BASE}{p}/)" for n, p in zip(NAMES[1:], PATHS[1:]))


def llms(s):
    if "## RoseDex" in s:
        return s
    s = s.replace("and TulipDex (on Google Play and the App Store).",
                  "TulipDex (on Google Play and the App Store) and RoseDex (on Google Play and the App Store).")
    return s.rstrip("\n") + f"""

## RoseDex
{DESC}
- [RoseDex app page]({BASE})
- [RoseDex på dansk (rose-app)]({BASE}da/)
- RoseDex in other languages: {LANG_LINKS}
- [RoseDex privacy policy]({BASE}privacy/)
- Photo contributions and contact: info@jensen-innovation.com
"""


def llms_full(s):
    if "# RoseDex" in s:
        return s
    pages = ", ".join(f"{BASE}{p}/" for p in PATHS[1:])
    return s.rstrip("\n") + f"""

# RoseDex — complete description

{DESC}

In Danish, RoseDex is a "rose-app"; Danish page: {BASE}da/. Pages in the other app languages: {pages}

**Can RoseDex identify a rose from a photo?** Not yet. Camera identification needs many photos of every variety, and they are being collected now. Until then, filter the catalog by type, flower form and colour, or search a name or code name from the label.
**What is a rose's code name?** Breeders register every new rose under a code name (KORbin for Iceberg, MEIviolin for Pierre de Ronsard). The same rose is often sold under different names in different countries, but the code name stays the same; RoseDex searches code names with or without spaces and capitals.
**Where can I get RoseDex?** Free on the App Store for iPhone ({IOS}) and Google Play for Android ({PLAY}).
**Does RoseDex need internet or an account?** No. Everything works offline on the phone, with no account.
**How can I help?** Share a photo of a variety you grow from the app, or email it with the variety name to info@jensen-innovation.com. Approved photos are credited.
Page: {BASE} · Privacy: {BASE}privacy/
"""


# 5. the privacy page went live before launch with its links to the RoseDex page pointing home: point them back
def privacy(s):
    s = s.replace('<nav><a href="/">Jensen Innovation</a>', '<nav><a href="/rosedex/">RoseDex</a>', 1)
    return s.replace('· <a href="/">Jensen Innovation</a> ·', '· <a href="/rosedex/">RoseDex</a> ·', 1)


rw(os.path.join(SITE, "rosedex", "privacy", "index.html"), privacy)
rw(os.path.join(SITE, "llms.txt"), llms)
rw(os.path.join(SITE, "llms-full.txt"), llms_full)
