"""Writes index.html. The folds repeat, so they are drawn here; everything else is plain text.
    py -3 website/build.py"""
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
HOME = "https://nisulrocks.github.io/nsr/"
GOOGLE = "hmaT1w9IRdoD-4yM02n4oxquNrJyA7nho0cVwvcL0II"   # shows Google that the page is ours; has to stay
# The upper edge of a fold, 1440 wide and 260 high, stretched to the width of the window.
CURVES = ["M0 226C230 204 410 60 720 74S1180 176 1440 28", "M0 58C260 20 430 196 760 188S1200 26 1440 92",
          "M0 204C210 226 420 92 700 66S1240 98 1440 190", "M0 40C330 24 470 214 800 206S1230 90 1440 44",
          "M0 210C300 230 520 44 830 52S1290 190 1440 150", "M0 70C240 128 470 236 790 176S1230 18 1440 60"]


def fold(i, colour, name, inside, label=None):
    c = CURVES[i]
    # Past both sides, so that no soft edge ends inside the window.
    start, rest = c[1:].split("C", 1)
    long = f"M-160 {start.split()[1]}H0C{rest}H1600"
    return f"""
<section class="fold {colour}" id="{name}" aria-labelledby="{name}-h">
<svg class="edge" viewBox="0 0 1440 260" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="0" y1="20" x2="0" y2="260"><stop offset="0" stop-color="var(--crest)"/><stop offset="1" stop-color="var(--mid)"/></linearGradient><linearGradient id="f{i}" gradientUnits="userSpaceOnUse" x1="0" y1="190" x2="0" y2="256"><stop stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="m{i}" maskUnits="userSpaceOnUse" x="-160" y="-60" width="1760" height="330"><path d="M-160-60H1600V270H-160Z" fill="url(#f{i})"/></mask><clipPath id="c{i}"><path d="{c}V260H0Z"/></clipPath></defs><path class="shade" d="{long}V300H-160Z"/><path class="body" d="{c}V260H0Z" style="fill:url(#g{i})"/><g clip-path="url(#c{i})"><g mask="url(#m{i})"><path class="glow" d="{long}"/></g><path class="rim" d="{long}"/></g></svg>
<div class="inside">
{inside.strip()}
</div>
</section>"""


N = '<svg viewBox="70 60 372 392" aria-hidden="true"><path d="M116 410V162A60 60 0 0 1 234.83 150.23L277.17 361.77A60 60 0 0 0 396 350V102" fill="none" stroke="currentColor" stroke-width="70" stroke-linecap="round" stroke-linejoin="round"/></svg>'
APPS = [("Files", "Files"), ("TextEditor", "Text Editor"), ("Terminal", "Terminal"), ("Monitor", "System Monitor"), ("Devices", "Device Manager"), ("Disks", "Disk Utility"),
        ("Player", "Player"), ("Preview", "Preview"), ("Weather", "Weather"), ("Calculator", "Calculator"), ("Screenshot", "Screenshot"), ("Keyboard", "Keyboard"), ("Store", "App Store"), ("Settings", "Settings")]
RACE = [("NSR 1", "1.9", "ours"), ("Linux Mint 27, Cinnamon", "5.0", ""), ("Linux Mint 27, Xfce", "8.1", "")]
ASKED = [
    ("When can I download it?", "We expect mid 2027. The download will be right here on this page: one ISO file that you write to a USB stick and start your computer from, as with any other Linux."),
    ("What does NSR stand for?", "NSR 1 is short for NS-Rocks 1. NS is our studio, Nisulrocks Studios, and Rocks is the name of this version. If you see NSR1 or NSR OS somewhere, that is the same operating system."),
    ("How much memory does it need?", "2 GB is the least we would use. We tried it with 1 GB: it starts and our own apps run, but websites get slow."),
    ("Is it a Linux of its own?", "No. NSR 1 is based on Fedora Linux. What we build is on top of that: the desktop, the look and the apps."),
    ("Is NSR 1 open source?", "Partly. The open source programs in it stay open source, and their code is on GitHub together with everything we changed in them. Our own desktop and apps are not open source."),
    ("Can I install normal Linux apps?", "Yes. The App Store has the apps from Flathub. Firefox and LibreOffice are there from the start, and Google Chrome is one click in the Welcome."),
    ("Do my Windows programs run?", "Many do not have to: type the name of an app into the App Store, and you get its version for NSR or its website as an app. If there is none, double-click the Windows program and NSR tries to run it, sealed off from your files. It uses Wine for that: many programs run, others do not. Microsoft Office, Adobe programs and games with strict cheat protection do not."),
    ("What about games?", "Steam is in the App Store. We have not tested games properly yet, so we promise nothing until we have."),
    ("Does it run on a Raspberry Pi?", "No. It needs a 64-bit Intel or AMD processor, the kind in most laptops and PCs."),
]

look = fold(0, "cobalt", "look", """
<h2 id="look-h">Glass that bends the light</h2>
<p class="lead">Bars, dock and widgets are made of glass that bends what is behind it. This is a picture of the running system, not a drawing.</p>
<input class="pick" type="radio" name="mode" id="dark" checked><input class="pick" type="radio" name="mode" id="light">
<div class="switch" aria-hidden="true"><label for="dark">Dark</label><label for="light">Light</label></div>
<div class="shot"><img src="img/desktop-dark.webp" width="1920" height="1080" alt="The NSR 1 desktop in dark colours: Files and Calculator as glass windows, widgets on the right, the dock below" loading="lazy"><img class="day" src="img/desktop-light.webp" width="1920" height="1080" alt="The same desktop in light colours" loading="lazy"></div>
""")
speed = fold(1, "violet", "speed", f"""
<h2 id="speed-h">Password in, desktop there</h2>
<p class="lead">The time from pressing Enter on the login screen to a desktop you can use.</p>
<dl class="race" id="race">
{chr(10).join(f'<div class="{c}" style="--t:{t}"><dt>{n}</dt><dd data-t="{t}">{t} s</dd><i></i></div>' for n, t, c in RACE)}
</dl>
<button id="run" type="button" hidden>Run it in real time</button>
<p class="small">Our own measurement on 26 December 2026: cold start, the same virtual machine for all three, 2 processor cores, 2 GB of memory, no graphics card. Reaching the login screen takes about as long on all of them. With six apps open, NSR 1 used 730 MB of memory, Mint Cinnamon 1,282 MB and Mint Xfce 1,028 MB.</p>
""")
apps = fold(2, "magenta", "apps", f"""
<h2 id="apps-h">Fourteen apps of our own</h2>
<p class="lead">Written in Rust and made for this desktop. We timed six of them: opened a second time, the window was finished after 0.17 seconds on average.</p>
<ul class="apps">
{chr(10).join(f'<li><img src="img/apps/{f}.svg" width="98" height="98" alt="" loading="lazy">{n}</li>' for f, n in APPS)}
</ul>
<p class="lead">Firefox is there too, and the App Store has thousands more from Flathub.</p>
""")
office = fold(3, "coral", "office", """
<h2 id="office-h">Ready for school and work</h2>
<p class="lead">Letters, spreadsheets and presentations from the first minute, also without internet. LibreOffice is part of the system and opens Word, Excel and PowerPoint files.</p>
<div class="shot"><img src="img/office.webp" width="1920" height="1080" alt="A Word letter open in LibreOffice Writer on the NSR 1 desktop" loading="lazy"></div>
""")
ask = fold(4, "cobalt", "questions", f"""
<h2 id="questions-h">What people ask us</h2>
<div class="ask">
{chr(10).join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(ASKED))}
</div>
""")
end = fold(5, "dawn", "download", """
<h2 id="download-h">Coming 2027</h2>
<p class="lead">Expected mid 2027. The download will be on this page. Until then we show how it grows on Instagram.</p>
<a class="follow" href="https://www.instagram.com/nisulrocks_studios/" rel="noopener">Follow on Instagram</a>
<footer>
<p>NSR 1 “Rocks” is developed by NS, Nisulrocks Studios. It is based on Fedora Linux, and neither made nor endorsed by the Fedora Project.</p>
<p>Fedora, Linux, Linux Mint, Firefox, LibreOffice, Flathub, Steam, Windows, Word, Excel, PowerPoint and Raspberry Pi are names that belong to their owners.</p>
<p><a href="https://github.com/Nisulrocks/nsr-source">Source code of the open source parts</a></p>
</footer>
""")
DOCK = [("look", "Preview", "Look"), ("speed", "Monitor", "Speed"), ("apps", "Apps", "Apps"), ("office", "Office", "Office"), ("questions", "Welcome", "Questions"), ("download", "Store", "Download")]
TITLE = "NSR 1 by Nisulrocks Studios, coming 2027"
ABOUT = "NSR 1 (NSR1, NS-Rocks 1) is an operating system for your PC by Nisulrocks Studios. Quick on modest hardware and nice to look at. Expected mid 2027."
# For search engines: who we are, and all the ways to write the name. Only what the page itself says.
FACTS = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": HOME + "#studio", "name": "Nisulrocks Studios", "alternateName": ["NS", "Nisulrocks"], "url": HOME,
     "logo": HOME + "img/icon-180.png", "sameAs": ["https://www.instagram.com/nisulrocks_studios/"]},
    {"@type": "WebSite", "@id": HOME + "#site", "name": "NSR 1", "alternateName": ["NSR1", "NS-Rocks 1", "NSR OS"], "url": HOME, "inLanguage": "en", "publisher": {"@id": HOME + "#studio"}},
    {"@type": "WebPage", "@id": HOME, "url": HOME, "name": TITLE, "description": ABOUT, "isPartOf": {"@id": HOME + "#site"}, "primaryImageOfPage": HOME + "img/card.jpg",
     "about": {"@type": "Thing", "name": "NSR 1", "alternateName": ["NSR1", "NS-Rocks 1", "NSR OS"], "description": "An operating system for PCs, based on Fedora Linux"}},
]}
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITLE}</title>
<meta name="description" content="{ABOUT}">
<link rel="canonical" href="{HOME}">
<meta name="robots" content="max-image-preview:large">
<meta name="google-site-verification" content="{GOOGLE}">
<meta name="theme-color" content="#0d1033">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{ABOUT}">
<meta property="og:site_name" content="NSR 1">
<meta property="og:type" content="website">
<meta property="og:url" content="{HOME}">
<meta property="og:image" content="{HOME}img/card.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/icon.svg" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="img/icon-180.png">
<link rel="preload" href="fonts/InterDisplay-SemiBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
<script type="application/ld+json">{json.dumps(FACTS, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
<a class="skip" href="#look">Skip to the content</a>
<main>
<section class="hero" id="top">
<canvas aria-hidden="true"></canvas>
<header class="bar">{N}<span>NSR 1</span><time id="clock"></time></header>
<div class="words">
<h1>Your old laptop, like new.</h1>
<p>NSR 1 by Nisulrocks Studios is a desktop system for your PC. Quick on modest hardware, and nice to look at.</p>
</div>
<div class="glass" tabindex="0" role="group" aria-label="Coming 2027. A piece of glass: move it with the mouse or the arrow keys.">{N}<div><strong>Coming 2027</strong><span>Expected mid 2027</span></div></div>
</section>
{look}{speed}{apps}{office}{ask}{end}
</main>
<nav class="dock" aria-label="Page">
{chr(10).join(f'<a href="#{i}"><img src="img/apps/{f}.svg" width="46" height="46" alt="">{n}</a>' for i, f, n in DOCK)}
</nav>
<script src="page.js" defer></script>
</body>
</html>
"""
index, sitemap = HERE / "index.html", HERE / "sitemap.xml"
# The date tells search engines that something changed, so it only moves when something did.
if not sitemap.exists() or index.read_text(encoding="utf-8") != page:
    sitemap.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>{HOME}</loc><lastmod>{date.today()}</lastmod></url>
</urlset>
""", encoding="utf-8", newline="\n")
index.write_text(page, encoding="utf-8", newline="\n")
print("index.html", len(page), "characters")
