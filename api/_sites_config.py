# -*- coding: utf-8 -*-
"""Bendra saitų konfigūracija – VIENINTELĖ vieta, kur aprašomi scrape'inami saitai.
Naudoja: api/index.py (Vercel, RSS + HTTP) ir scraper/run_http.py (GitHub Actions, tik HTTP).

Saito dict raktai:
- rss               – RSS feed URL (WordPress beveik visada turi /feed/)
- method:"http"     – HTTP scrape (su selectors ARBA link_pattern/link_pattern_re)
- sportas_source    – sportas.lt straipsnio šaltinio ID ("" = automatinis fuzzy match)
- og_image_fallback – lankytis straipsnio puslapyje paveikslui rasti
- image_selector    – CSS selektorius herojiniam paveikslui (PIRMENYBĖ prieš og:image!)
- text_selector     – CSS selektorius tekstui
"""

SITES = [
    # ── RSS saitai (scrape'ina Vercel /api/cron-rss) ────────────────
    {"name":"FK Banga",          "sport":"futbolas",  "sportas_source":"276",  "rss":"https://www.fkbanga.lt/feed/", "og_image_fallback": True, "image_selector": ".single-feat img"},
    {"name":"FC Džiugas",        "sport":"futbolas",  "sportas_source":"1",    "method":"http",
     # 2026-12 nauja svetainė be RSS; straipsnio tekstas .prose
     "url":"https://www.fcdziugas.lt/naujienos",
     "selectors":{"articles":"a.nf, a.nc", "title":"b", "link":"self", "image":"img", "date":"time"},
     "img_ignore":["/img/dziugas.png"], "base_url":"https://www.fcdziugas.lt"},
    {"name":"FC Hegelmann",      "sport":"futbolas",  "sportas_source":"1",    "rss":"https://fchegelmann.com/feed/", "og_image_fallback": True},
    {"name":"FK Panevėžys",      "sport":"futbolas",  "sportas_source":"1029", "rss":"https://fk-panevezys.lt/feed/", "og_image_fallback": True},
    # wp_featured_api: fksuduva.lt HTML atsako per 3-4s (netelpa į rss 2s img
    # timeout – nuotraukos niekada neužsikraudavo); WP REST JSON ~1.5s
    {"name":"FK Sūduva",         "sport":"futbolas",  "sportas_source":"118",  "rss":"https://fksuduva.lt/feed/", "og_image_fallback": True, "wp_featured_api": True, "image_selector": ".post-featured-image img"},
    {"name":"FK TransINVEST",    "sport":"futbolas",  "sportas_source":"1",    "rss":"https://fktransinvest.lt/feed/"},
    {"name":"FA Šiauliai",       "sport":"futbolas",  "sportas_source":"1",    "rss":"https://siauliufa.lt/feed/", "og_image_fallback": True, "image_selector": ".elementor-post__thumbnail img"},
    # 2026-12 nauja tema: herojinė nuotrauka .fkzp-hero__media, o og:image dažnai
    # rodo tik klubo logotipą – jis ignoruojamas (img_ignore)
    {"name":"FK Žalgiris",       "sport":"futbolas",  "sportas_source":"302",  "rss":"https://fkzalgiris.lt/feed/", "og_image_fallback": True,
     "image_selector": ".fkzp-hero__media img", "img_ignore": ["social-horiz_Zalgiris_logo"]},
    {"name":"LFF",               "sport":"futbolas",  "sportas_source":"13",   "rss":"https://www.lff.lt/feed/", "og_image_fallback": True,
     # RSS kūne būna tik partnerių logotipai/lentelės – herojinė nuotrauka yra og:image
     "prefer_og": True, "img_ignore": ["SMSM_logo", "/2122.png"]},
    {"name":"BC Kibirkštis",     "sport":"krepšinis", "sportas_source":"54",   "rss":"https://bckibirkstis.lt/feed/", "og_image_fallback": True, "text_selector":".entry-summary"},
    {"name":"BC Neptūnas",       "sport":"krepšinis", "sportas_source":"131",  "rss":"https://bcneptunas.lt/feed/", "og_image_fallback": True, "image_selector": ".single-hero-img"},
    # 2026-08 nauja tema (lietkabelis-2026) neteko og:image – nuotrauka imama
    # per WP featured img klasę (RSS sraute nuotraukų nėra visai)
    {"name":"BC Lietkabelis",    "sport":"krepšinis", "sportas_source":"38",   "rss":"https://www.kklietkabelis.lt/feed/",
     "og_image_fallback": True, "image_selector": "img.wp-post-image"},
    {"name":"BC Šiauliai",       "sport":"krepšinis", "sportas_source":"143",  "rss":"https://bcsiauliai.lt/feed/", "og_image_fallback": True},
    # Feed'as be content:encoded (tik excerpt su "Skaityti toliau") ir be nuotraukų;
    # puslapis NETURI og:image, todėl nuotrauka tik per image_selector (+srcset max)
    {"name":"Utenos Juventus",   "sport":"krepšinis", "sportas_source":"138",  "rss":"https://utenosjuventus.lt/feed/",
     "og_image_fallback": True, "image_selector": ".entry-content img",
     "base_url":"https://utenosjuventus.lt"},
    {"name":"Lietuva Basketball","sport":"krepšinis", "sportas_source":"1034", "rss":"https://lietuva.basketball/feed/"},
    # base_url + text_selector: /api/article-text pagal juos randa turinio konteinerį
    # (puslapio class "single-post__content" neatitinka generinių [class*="post-content"]
    # paieškų, o straipsniai iš Word įkelti div.s3/div.s8 blokais – ne <p>)
    {"name":"BC Rytas",          "sport":"krepšinis", "sportas_source":"411",  "rss":"https://rytasvilnius.lt/feed/", "og_image_fallback": True, "image_selector": ".article .image img",
     "base_url":"https://rytasvilnius.lt", "text_selector":".single-post__content"},
    {"name":"Lengvoji atletika", "sport":"kitas sportas", "sportas_source":"17",   "rss":"https://lengvoji.lt/feed/", "og_image_fallback": True},
    {"name":"LTU Aquatics",      "sport":"kitas sportas", "sportas_source":"56",   "rss":"https://ltuaquatics.com/feed/", "og_image_fallback": True},
    # ── HTTP saitai (scrape'ina GitHub Actions run_http.py) ─────────
    # renotify_on_rename: toplyga.lt rungtynių kortelę "X – Y (GYVAI)" pasibaigus
    # rungtynėms PERVADINA į rezultatą tuo pačiu URL – pervadinimas čia yra nauja
    # naujiena, todėl seen_urls apsauga šiam saitui netaikoma
    # renotify_on_text: toplyga.lt turi anonsą prieš mačą ir ataskaitą po mačo.
    # Į id įtraukiamas teksto TURINIO parašas – turiniui pasikeitus (be teksto →
    # anonsas → ataskaita) suveikia naujas pranešimas tai pačiai naujienai.
    {"name":"Top Lyga", "sport":"futbolas", "sportas_source":"1056", "method":"http",
     "renotify_on_rename": True, "renotify_on_text": True,
     "url":"https://toplyga.lt/naujienos",
     "selectors":{"articles":"div.new","title":"a.title","link":"a.title","image":"img"},
     # sąrašo kortelė rodo -medium (pixeliuota, ~13KB); -featured ~5x didesnė, geresnė
     "img_replace":["-medium.jpg", "-featured.jpg"],
     "base_url":"https://toplyga.lt"},
    {"name":"Žalgiris futbolas", "sport":"futbolas", "sportas_source":"382", "method":"http",
     "url":"https://zalgiris.lt/naujienos?category=futbolas",
     "selectors":{"articles":"article",
                  "title":"div.font-semibold a",
                  "link":"div.font-semibold a",
                  "image":"figure img"},
     "base_url":"https://zalgiris.lt"},
    {"name":"Žalgiris", "sport":"krepšinis", "sportas_source":"8", "method":"http",
     "url":"https://zalgiris.lt/naujienos?category=zalgiris",
     "selectors":{"articles":"article",
                  "title":"div.font-semibold a",
                  "link":"div.font-semibold a",
                  "image":"figure img"},
     "base_url":"https://zalgiris.lt"},
    # via_proxy: lkl.lt nuo 2026-12-08 blokuoja ir GitHub Actions, ir Vercel IP –
    # einam per mūsų VPS. also_vercel – atsarginis kelias per /api/cron-rss.
    # article_date_re: sąraše datų nėra, tad naujam straipsniui data imama iš jo puslapio
    {"name":"LKL", "sport":"krepšinis", "sportas_source":"30", "method":"http", "also_vercel": True,
     "via_proxy": True, "article_date_re": r">\s*(20\d\d-\d\d-\d\d)\s*</div>",
     "url":"https://lkl.lt/straipsniai",
     "link_pattern_re": r"/straipsniai/\d+/",
     # Sąraše dalis thumb'ų maži (160x208) – keičiam į 1214x726 (og:image dydis,
     # serveris generuoja visoms nuotraukoms; patikrinta HEAD=200)
     "img_replace_re": [r"/media/articles/\d+x\d+/", "/media/articles/1214x726/"],
     "base_url":"https://lkl.lt"},
    {"name":"KK Nevėžis", "sport":"krepšinis", "sportas_source":"195",
     # 2026-12 nauja svetainė su RSS (HTML sąraše pavadinimas sulipdavo su data)
     "rss":"https://kknevezis.lt/feed/", "og_image_fallback": True, "base_url":"https://kknevezis.lt"},
    {"name":"BC Jonava", "sport":"krepšinis", "sportas_source":"1043", "method":"http",
     "url":"https://bcjonavahipocredit.lt/naujienos/",
     "selectors":{"articles":"div.news-list-post","title":"h4 a","link":"h4 a","image":"img"},
     "base_url":"https://bcjonavahipocredit.lt",
     # Straipsnio tekstas .post-txt bloke; bendri selektoriai (article/main/
     # post-content...) šioje temoje neegzistuoja – be šito publikavimas
     # grąžindavo „Straipsnis dar be teksto"
     "text_selector":".post-txt"},
    # ── Kiti ────────────────────────────────────────────────────────
    {"name":"Hockey Lietuva", "sport":"ledo ritulys", "sportas_source":"27", "method":"http",
     "url":"https://www.hockey.lt/index.php/naujienos/17",
     "link_pattern_re": r"/index\.php/naujienos/[^/]+/\d+",
     "base_url":"https://www.hockey.lt",
     "og_image_fallback": True, "image_selector":".news_item_img img",
     # Straipsnio puslapio img – _2.php (165x110), sąraše _3/_4; pilnas dydis (820x547)
     # yra _1 (tą patį rodo og:image). Be .php, nes publikuojant failo vardas
     # imamas iš URL ir „.php" jame sportas.lt įkėlimui netinka
     "img_replace_re": [r"_\d+(\.php)?$", "_1"],
     "text_selector":".short_text"},
    # LTOK – Cloudflare blokuoja Vercel/GitHub IP, todėl per mūsų VPS (via_proxy).
    # Sąrašas – Nuxt _payload.json (parser "ltok"): pavadinimas, data, nuotrauka.
    # Straipsnio tekstas – paprastame HTML ([class*="prose"]).
    {"name":"LTOK", "sport":"kitas sportas", "sportas_source":"33", "method":"http",
     "also_vercel": True, "via_proxy": True, "parser":"ltok",
     "url":"https://ltok.lt/naujienos/_payload.json", "base_url":"https://ltok.lt"},
]

RSS_SITES  = [s for s in SITES if "rss" in s]
HTTP_SITES = [s for s in SITES if s.get("method") == "http"]

# ── Reklaminio šlamšto filtras ──────────────────────────────────────
# fk-panevezys.lt RSS srautas užterštas vokiškais/angliškais kazino ir pokerio
# SEO tekstais (14 iš 24 straipsnių 2026-08-05). Filtras universalus – taikomas
# VISIEMS saitams abiejuose scraperiuose (api/index.py ir scraper/run_http.py).
_LT_CHARS = set("ąčęėįšųūžĄČĘĖĮŠŲŪŽ")
_DE_CHARS = set("äöüßÄÖÜ")            # vokiškos raidės, kurių lietuviškame tekste nėra
_SPAM_WORDS = ("casino", "kazino", "poker", "spielautomat", "wetten", "betting",
               "bookmaker", "gambling", "slots", "roulette", "blackjack",
               "glucksspiel", "echtgeld", "freispiele", "spielverhalten",
               "spieler", "gaming", "tabling", "bonus", "jackpot", "bet365",
               "link factory", "verification", "backlink", "seo ")
_FOREIGN_STOP = {"der", "die", "das", "und", "fur", "mit", "von", "beim", "zum",
                 "zur", "als", "des", "ein", "eine", "auf", "wie", "im", "den",
                 "the", "and", "for", "with", "of", "to", "how", "why", "best",
                 "online", "in", "is", "are", "your"}


def is_spam(title):
    """True, jei antraštė – reklaminis SEO šlamštas svetima kalba.
    Lietuviška antraštė (bent viena ą/č/ę/ė/į/š/ų/ū/ž) VISADA praleidžiama,
    tad tikros naujienos nenukenčia."""
    t = (title or "").strip()
    if not t or any(ch in _LT_CHARS for ch in t):
        return False
    low = t.lower()
    if any(ch in _DE_CHARS for ch in t):     # vokiškos raidės be lietuviškų
        return True
    if any(w in low for w in _SPAM_WORDS):   # lošimų temos raktažodžiai
        return True
    import re as _re_sp
    words = set(_re_sp.findall(r"[a-z]+", low))
    return len(words & _FOREIGN_STOP) >= 2   # ≥2 svetimos kalbos tarnybiniai žodžiai


# ── Saitai per VPS proxy (via_proxy) ────────────────────────────────
# Tas pats proxy kaip sportas.lt (env SPORTAS_PROXY). Leidžiami domenai surašyti
# serveryje /etc/tinyproxy/filter – pridedant naują via_proxy saitą, papildyti ir ten.
import os as _os
from urllib.parse import urlparse as _urlparse
SITE_PROXY = _os.environ.get("SPORTAS_PROXY", "").strip()

def _bare_host(u):
    h = (_urlparse(u).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h

_PROXY_HOSTS = {_bare_host(s["base_url"]) for s in SITES if s.get("via_proxy")}

def proxies_for(url):
    """requests proxies= reikšmė: proxy tik via_proxy saitų domenams, kitiems None."""
    if SITE_PROXY and _bare_host(url) in _PROXY_HOSTS:
        return {"http": SITE_PROXY, "https": SITE_PROXY}
    return None

def lt_iso(local):
    """Lietuvos laikas be zonos ("2026-12-14T18:19") → ISO UTC. Kitokį palieka."""
    from datetime import datetime, timezone
    try:
        d = datetime.fromisoformat(local)
        if d.tzinfo is None:
            from zoneinfo import ZoneInfo
            d = d.replace(tzinfo=ZoneInfo("Europe/Vilnius"))
        return d.astimezone(timezone.utc).isoformat()
    except Exception:
        return local or ""

def parse_ltok(site, text):
    """ltok.lt naujienų sąrašas iš Nuxt payload'o („devalue": objektų reikšmės –
    indeksai į bendrą masyvą). Grąžina [(title, url, date, image)]."""
    import json
    data = json.loads(text)
    out, seen = [], set()
    for v in data:
        if not (isinstance(v, dict) and {"title", "slug", "date_created", "image"} <= set(v)):
            continue
        title, slug, date, img = (data[v[k]] for k in ("title", "slug", "date_created", "image"))
        if not title or not slug or slug in seen:
            continue   # pirmas straipsnis payload'e kartojasi
        seen.add(slug)
        img_id = data[img["id"]] if isinstance(img, dict) and "id" in img else ""
        out.append((str(title).strip(), f"{site['base_url']}/naujienos/{slug}", lt_iso(date),
                    f"{site['base_url']}/api/assets/{img_id}" if img_id else None))
    return out

def fix_img(site, image):
    """Per-saito nuotraukos URL korekcijos, taikomos ABIEJUOSE scraperiuose:
    img_replace = [kas, kuo] (paprastas replace), img_replace_re = [regex, kuo].
    LKL atvejis: sąrašo 160x208 thumb'ai → 1214x726 originalai.
    img_ignore = URL dalių sąrašas: toks paveikslas (pvz. klubo logotipas) laikomas nebuvusiu."""
    if not image:
        return image
    if any(x in image for x in site.get("img_ignore", ())):
        return None
    rep = site.get("img_replace")
    if rep:
        image = image.replace(rep[0], rep[1])
    rre = site.get("img_replace_re")
    if rre:
        import re as _re_fx
        image = _re_fx.sub(rre[0], rre[1], image)
    return image

def norm_url(u):
    """URL normalizavimas dedup'ui. toplyga.lt gyvų rungtynių puslapis
    /rungtynes-gyvai/... pasibaigus mačui tampa /rungtynes/... (tas pats ID gale) –
    tai TAS PATS straipsnis: ataskaita turi PAKEISTI seną GYVAI įrašą, kurio
    nuotrauką toplyga.lt po mačo ištrina (liktų kortelė be foto + dublikatas).
    lkl.lt pataisius antraštę keičiasi ir nuoroda (/straipsniai/9127/<slug>), bet
    numeris lieka – straipsnį atpažįstam pagal jį."""
    import re
    u = (u or "").replace("/rungtynes-gyvai/", "/rungtynes/")
    return re.sub(r"^(https?://)(?:www\.)?(lkl\.lt/straipsniai/\d+)/.*$", r"\1\2", u)

# Laukai, kurie saugomi KV "articles" sąraše (slim – be html_content/text,
# kad /api/articles atsakymas ir KV srautas būtų maži)
SLIM_FIELDS = ("site", "sport", "title", "url", "date", "image", "source", "id", "text_selector")

def slim_art(a):
    return {k: a[k] for k in SLIM_FIELDS if a.get(k)}
