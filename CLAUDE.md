# CLAUDE.md

Šis failas – išsamus projekto manualas Claude Code ateities sesijoms.
Atsakinėk vartotojui lietuvių kalba.

## Kas tai

Lietuvos sporto naujienų agregatorius. Scrape'ina LT sporto klubų/federacijų
svetaines, deduplikuoja, rodo dashboard'ą, siunčia Telegram + naršyklės
notificationus ir leidžia vienu paspaudimu publikuoti straipsnius į sportas.lt adminą.

- **Gyvas URL**: **https://fules-online-ivory.vercel.app** (nuo 2026-10-31; Vercel projektas `fules-online` naujame account'e). Nustatomas env kintamuoju `PUBLIC_URL` (Vercel env + GitHub repo
  variable). Kode užkoduoto domeno NĖRA – Service Worker naudoja `self.location.origin`.
  ⚠️ 2026-10-31 `fules-online2` Vercel išjungė (402 `DEPLOYMENT_DISABLED`) pasiekus
  Hobby **Fluid Active CPU 4h/mėn** limitą; prieš tai taip pat buvo keltas iš
  `fules-online`. Persikėlimo žingsniai – skyriuje „Perkėlimas į kitą Vercel account'ą".
  Deploy statusą GitHube turi kiekvienas prikabintas account'as – žiūrėti dabartinio
  projekto kontekstą (seni visada „failure").
- **GitHub repo**: https://github.com/ltutitasas/fules-online (deploy automatinis per Vercel push'inus į main)
- **Hostingas**: Vercel Hobby planas (⚠️ 10s serverless timeout limitas!)
- **Saugykla**: Vercel KV (Upstash Redis, REST API)

## Failų struktūra

| Failas | Paskirtis |
|---|---|
| `api/_sites_config.py` | **VIENINTELĖ saitų konfigūracijos vieta** (SITES, HTTP_SITES, slim_art). Importuoja api/index.py, run_http.py ir run_all.py. ⚠️ Pabraukimas pavadinime BŪTINAS – be jo Vercel bandytų failą paversti atskira funkcija; šakninių failų Vercel į bundle neįtraukia (buvo FUNCTION_INVOCATION_FAILED) |
| `api/index.py` | Flask app, RSS+HTTP scraperiai, frontend HTML/JS, Service Worker, sportas.lt publikavimas. Vienas didelis failas. |
| `scraper/run_all.py` | **Pagrindinis scraperis** (GitHub Actions): RSS + HTTP saitai VIENU KV ciklu, 2 ciklai per runą kas 60 s |
| `scraper/run_http.py` | HTTP parsiuntimo biblioteka (`fetch_http`, Top Lyga `fetch_text_sig`) – ją naudoja run_all.py. `main()` tik rankiniam atsarginiam paleidimui |
| `.github/workflows/scrape-http.yml` | Scraperio workflow (workflow_dispatch, `cycles` input). ⚠️ Failo vardo NEKEISTI – jį kviečia cron-job.org Job 2 |

⚠️ 2026-08-05 ištrinti seni dublikatai – **negrąžinti**: `scraper/run.py` +
`.github/workflows/scrape.yml` (turėjo SAVO pasenusią saitų kopiją) ir
`scraper/ltok.py` + `.github/workflows/ltok.yml`; 2026-12-17 ištrintas ir Mac'o LTOK
scraperis (`run_ltok_local.py`, launchd) – LTOK eina per VPS bendrame cikle (LTOK per Actions = Cloudflare
403; tas workflow dar sukosi 12–17 k./parą ir KAS RUNĄ besąlygiškai perrašinėjo
`articles` raktą – tiesiai prieš KV dietą). Taip pat ištrintas `public/index.html`
(žr. spąstą #15).

## Perkėlimas į kitą Vercel account'ą

Kartodavosi, nes Hobby planas duoda tik **4 val. Fluid Active CPU/mėn**, o vien RSS
scrape'as prie 2 min ritmo suvartodavo ~4 val. (išmatuota: 0,67 s CPU per runą
× 21 600 runų). Pasiekus limitą VISKAS grąžina 402 `DEPLOYMENT_DISABLED`.
**Nuo 2026-10-31 RSS rinkimas perkeltas į GitHub Actions** (žr. Architektūra) –
Vercel'yje liko tik dashboard'as, publikavimas ir retas atsarginis RSS runas, tad
limitas neturėtų būti pasiektas. Žingsniai žemiau – jei vis dėlto prireiktų.

1. Naujas Vercel account'as (kitas el. paštas; Gmail +aliasas tinka) → **Add New
   Project** → importuoti `ltutitasas/fules-online`. Tą patį repo gali naudoti keli
   account'ai vienu metu.
2. Naujo projekto **Environment Variables** (Settings → Environment Variables):
   `KV_REST_API_URL`, `KV_REST_API_TOKEN`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`,
   `APP_TOKEN`, `SPORTAS_USER`, `SPORTAS_PASS` ir **`PUBLIC_URL`** = naujas adresas
   (pvz. `https://fules-online3.vercel.app`). Po to – **Redeploy**.
3. **GitHub** → Settings → Secrets and variables → Actions → **Variables** →
   `PUBLIC_URL` = tas pats naujas adresas (Telegram nuoroda iš Actions). Nebūtina –
   kode yra atsarginė reikšmė, bet ją tada reikia pakeisti kode.
4. **cron-job.org Job 1** → pakeisti URL į `https://<naujas>/api/cron-rss`
   (Job 2 nekeisti – jis kreipiasi į GitHub API).
5. Patikra: `/api/health` (turi rodyti `"pillow": true`), `/api/version` (`count` > 0
   po poros minučių), tada publikavimas.
6. Seną projektą Vercel'yje galima ištrinti, kad nesimaišytų jo „failure" deploy statusas.

KV duomenys nekeičiami – naujas projektas rašo į tą pačią Upstash bazę, tad straipsniai
ir `seen_ids` lieka (jokio Telegram spam'o).

## Atsarginė kopija / rollback

**Prieš LTOK/LKL perkėlimą į VPS**: tag `stabili-2026-12-17` (senas Mac'o LTOK scraperis – ten).

**Stabili versija prieš RSS perkėlimą į GitHub Actions (2026-10-31):**
- **Git tag**: `stabili-2026-10-31` · **šaka**: `backup-2026-10-31` (commit `05ae220`)
- Grįžus atgal reikia ir **cron-job.org Job 1 grąžinti į kas 2 min** (senoje versijoje
  RSS renka tik Vercel), o Vercel CPU limitas vėl bus pasiektas per ~mėnesį.
```bash
git checkout main
git reset --hard stabili-2026-10-31
git push --force origin main
```

Senesni: tag `stabili-2026-07-18`, tag `stabili-2026-06-11` + šaka `backup-stabili`.

Grįžimas nelaimės atveju:
```bash
git checkout main
git reset --hard <tag>
git push --force origin main        # Vercel automatiškai deploy'ins seną versiją
```
Arba be force (saugiau, istorija išlieka):
```bash
git revert --no-edit <blogo_commito_hash>..HEAD && git push origin main
```
KV suderinamumas grįžtant: senas kodas naujus raktus ignoruoja, o `recent_ids`
per 1–2 min (kitas cron runas) perrašys į savo seną formatą. Straipsniai be
`html_content` publikuojami per URL fallback – veikia abiejose versijose.

## Architektūra (nuo 2026-10-31)

```
cron-job.org Job 2 (kas 2 min) — PAGRINDINIS
  → POST https://api.github.com/repos/ltutitasas/fules-online/actions/workflows/scrape-http.yml/dispatches
     Headers: Authorization: token ghp_xxx (GitHub PAT su repo+workflow teisėm)
     Body: {"ref":"main"}
  → GitHub Actions: scraper/run_all.py – RSS + HTTP VIENU KV ciklu,
    2 ciklai per runą kas 60 s → visi saitai tikrinami ~kas minutę

cron-job.org Job 1 (kas 10 min) — ATSARGINIS
  → POST https://<PUBLIC_URL>/api/cron-rss → run_scraper(mode="rss") Vercel'yje
  → RSS + LKL; veikia, kai GitHub Actions sugriuvęs ar lkl.lt blokuoja Actions IP
```

**Kodėl taip**: anksčiau RSS rinko Vercel kas 2 min ir suvartodavo visą Hobby
4 val./mėn CPU limitą (du kartus 402 DEPLOYMENT_DISABLED). Viešam repo GitHub
Actions be limitų. Vienas KV ciklas visiems saitams kainuoja tiek pat komandų,
kiek anksčiau vienas RSS arba vienas HTTP ciklas – todėl 2 ciklai/runą = ta pati
Upstash kaina kaip seniau, bet dvigubai dažnesnis tikrinimas.

**ID suderinamumas (KRITIŠKA)**: run_all.py HTTP saitus parsiunčia `run_http.fetch_http`
(+ Top Lyga `fetch_text_sig`), RSS – `index._fetch_rss`, t. y. TIKSLIAI tais pačiais
kodais kaip anksčiau. `index._fetch_http` pavadinimus traukia šiek tiek kitaip
(papildomi h2/img alt fallback'ai) – jį naudojant HTTP straipsnių ID pasikeistų ir
visi seni straipsniai atrodytų nauji (Telegram spam'as). Patikrinta 2026-10-31:
190/190 srautų straipsnių ID sutampa su production KV, LKL Vercel vs Actions – 0 skirtumų.

**Ciklų skaičius ir Upstash kvota**: ~4 KV komandos per ciklą. 2 ciklai × 21 600
runų/mėn ≈ 173K + dashboard polling'as (iki ~260K, jei kortelė atidaryta parą) ≤ 500K.
3 ciklai (~kas 40 s) duotų ~260K + polling'as → gali viršyti kvotą. Didinti tik
sumažinus dashboard polling'ą.

**Deterministinė tvarka**: `merged.sort` turi tie-break `(data, ar_parsiųstas, id)`.
Be jo vienodos datos straipsniai likdavo gijų užsibaigimo tvarka → articles_hash
keisdavosi kas runą → ~100KB `articles` perrašomas be jokio pokyčio.

**SVARBU – merge strategija**: abu scraperiai rašo į tą patį KV raktą `articles`.
Niekada ne-overwrite'ina: `merged = nauji + [seni kurių id nesikartoja]`, tada
`merged.sort(key=_sort_key, reverse=True)` ir saugoma `merged[:300]`.
Be šito vienas scraperis ištrintų kito straipsnius.

⚠️ **cron-job.org Job 1 po mūsų svetainės gedimų automatiškai išsijungia**
(2026-08-05, 2026-10-26). Dabar tai tik atsarginis kelias – RSS nesustoja.

**Kodėl ne GitHub Actions schedule**: free repo scheduled workflows GitHub
throttlina (vietoj kas 20 min realiai kas 8-12h). workflow_dispatch per API – patikimas.

## Vercel KV raktai

| Raktas | Tipas | TTL | Paskirtis |
|---|---|---|---|
| `articles` | JSON list | 2 d. | Visi straipsniai (max 300), **SLIM** – be html_content/text, surūšiuoti pagal datą |
| `html:{id}` | JSON string | 2 d. | RSS straipsnio HTML turinys publikavimui (atskirai, kad articles būtų mažas) |
| `articles_meta` | JSON dict | 2 d. | {count, first, ts} – `/api/version` polling'ui |
| `seen_ids` | SET | 30 d. | Matytų straipsnių ID (md5(url+title)) – deduplication (tikrinama per SMISMEMBER) |
| `seen_urls` | SET | 30 d. | Matyti URL (apsauga nuo redaguotų pavadinimų) |
| `dates_cache` | JSON dict | 30 d. | {id: iso_data} – straipsniams be datos |
| `first_seen` | JSON dict | 30 d. | {id: iso} – kada MES pirmą kartą pamatėme |
| `recent_ids` | JSON **dict** | 3 h | {id: iso} – KAUPIAMAS (ne perrašomas!), įrašai senesni nei 3h išmetami kiekvieno runo metu |
| `scrape_status` | JSON dict | 7 d. | {site: {ok, n}} – kada saitas paskutinį kartą grąžino straipsnių (`/api/scrape-status`). „ok" atnaujinamas tik kas ~10 min (KV komandų taupymas) |
| `html_ids` | JSON dict | 2 d. | {id: iso kada įrašytas html:{id}} – indeksas vietoj EXISTS lavinos (buvo ~200 EXISTS/runą = 93% kvotos!). Įrašas galioja 46h, tada html perrašomas |
| `tl_hist` | JSON dict | 7 d. | {url: {title, full:[sakiniai], versions:[{ts,title,added,removed,title_from}]}} – Top Lyga (renotify_on_text saitų) versijų istorija „kas pasikeitė". Rašo `run_all.py` (`tl_hist_writes`) TIK kai straipsnis pakito (id ∈ new_ids); rodo `/api/tl-history`. Max 25 URL / 15 versijų |

Visi KV skaitymai/rašymai scraperiuose eina per **pipeline** (`_kv_pipeline` /
`kv_pipeline`) – vienas HTTP request'as vietoj 5-6 round-trip'ų.

### ⚠️ KV komandų taupymo režimas (2026-07-18, Upstash Free 500K kom./mėn!)

Upstash Free planas – **500 000 komandų/mėn**; pipeline NETAUPO (kiekviena komanda
skaičiuojama atskirai), bet **MGET su N raktų = 1 komanda**. Kvota buvo išnaudota
3 kartus (06-19, 07-09, 07-18), todėl abu scraperiai optimizuoti – tipinis runas
be naujienų = **4 komandos** (MGET + SCARD + 2 SMISMEMBER, 0 rašymų):
- Visi GET sujungti į vieną MGET (skaitymas PO fetch'o, vienu pipeline su SMISMEMBER).
- `recent_ids`/`scrape_status` rašomi TIK pasikeitus (scrape_status „ok" – 10 min tikslumu).
- `EXPIRE` TTL pratęsimai – tik ~kas 30-tą runą (`random() < 0.033`), ne kas runą.
- `EXISTS html:{id}` lavina (~200 kom./runą!) pakeista `html_ids` indeksu (žr. lentelę).
- `/api/version` ir `/api/articles` – 1 MGET vietoj 2 GET.
NEGRĄŽINTI besąlyginių SET/EXPIRE kas runą ir nepridėti naujų per-straipsnį KV
komandų – kvota vėl baigsis per 1-2 savaites.

⚠️ `seen_ids` TTL buvo 7 d. – seni straipsniai "atgydavo" ir lipdavo į viršų.
Dabar 30 d. + merged sort pagal datą sprendžia šią problemą.

## Saitų konfigūracija (`api/_sites_config.py`)

### RSS saitai (GitHub Actions run_all.py ~kas minutę; atsarginis – Vercel kas 10 min)
⚽ FK Banga, FC Hegelmann, FK Panevėžys, FK Sūduva, FK TransINVEST,
FA Šiauliai, FK Žalgiris, LFF
🏀 BC Kibirkštis, BC Neptūnas, BC Lietkabelis, BC Šiauliai, Utenos Juventus,
Lietuva Basketball, BC Rytas, KK Nevėžis (nuo 2026-12 nauja svetainė su RSS)
🏅 Lengvoji atletika (lengvoji.lt), LTU Aquatics (ltuaquatics.com)

### HTTP saitai (GitHub Actions run_all.py ~kas minutę)
⚽ Top Lyga (toplyga.lt), Žalgiris futbolas (zalgiris.lt), FC Džiugas (nuo 2026-12 be RSS)
🏅 **LTOK (ltok.lt)** – per VPS proxy; sąrašas iš Nuxt `_payload.json` (`parser:"ltok"`)
🏀 LKL (lkl.lt, per VPS proxy), Žalgiris (zalgiris.lt), BC Jonava
🏒 Hockey Lietuva (hockey.lt)

### Saitai per VPS proxy (`via_proxy: True`) – LTOK, LKL
ltok.lt ir (nuo 2026-12-08) lkl.lt Cloudflare neįleidžia nei Vercel, nei GitHub Actions
IP, o mūsų VPS (Lietuva) praleidžia be jokios patikros. `proxies_for(url)` faile
`_sites_config.py` proxy įjungia TIK šių saitų domenams: sąrašui, straipsnio tekstui
ir nuotraukai (`_site_get` faile index.py). Reikia `SPORTAS_PROXY` **ir Vercel env, ir
GitHub secret** – be GitHub secret'o abu saitus renka tik atsarginis Vercel runas
(`also_vercel`, kas 10 min).
Naujam via_proxy saitui domeną įrašyti ir serveryje: `/etc/tinyproxy/filter` →
`systemctl restart tinyproxy`.

### Site dict raktai
- `rss` – RSS feed URL (WordPress `/feed/`)
- `method: "http"` + `url` + `selectors` ARBA `link_pattern`/`link_pattern_re` – HTTP scrape
- `sportas_source` – sportas.lt straipsnio šaltinio ID (dropdown "Šaltinis" admine)
- `og_image_fallback: True` – lankytis straipsnio puslapyje paveikslui rasti
- `image_selector` – CSS selektorius herojiniam paveikslui. **PIRMENYBĖ prieš og:image!**
  Saitams su image_selector paveikslas VISADA imamas iš selektoriaus (RSS kūno
  pirma <img> nepatikima – ilguose straipsniuose paima vidinę nuotrauką)
- `prefer_og: True` – og:image pirmiau už RSS kūno paveikslą (LFF). Be to, visiems
  `og_image_fallback` saitams kartą parinkta nuotrauka vėliau nebekeičiama
- `img_ignore` – URL dalis paveikslo, kuris niekada nėra straipsnio nuotrauka (FK Žalgiris:
  og:image dažnai = klubo logotipas). `fix_img` tokį paverčia None, įrašyti KV išsitaiso patys
- `wp_featured_api: True` – nuotrauka per WP REST (`/wp-json/wp/v2/posts?slug=X&_embed`)
  vietoj HTML scrape. Lėtiems WP saitams (fksuduva.lt HTML ~3-4s netelpa į rss 2s
  timeout, REST ~1.5s); grąžina originalaus dydžio featured nuotrauką
- `text_selector` – CSS selektorius tekstui (pvz. BC Kibirkštis `.entry-summary`
  kad nedubliuotų title/autoriaus)
- `via_proxy: True` – visos saito užklausos per VPS (žr. aukščiau)
- `article_date_re` – data iš straipsnio puslapio NAUJIEMS straipsniams, kai sąraše jos
  nėra (LKL): po prastovos seni straipsniai neapsimeta šiandienos naujienomis
- `selectors.link: "self"` – pats konteineris yra `<a>`; `selectors.date` – `<time datetime>`
- `also_vercel: True` – HTTP saitą scrape'ina IR Vercel /api/cron-rss (LKL atvejis –
  lkl.lt blokuoja GitHub Actions IP)
- `renotify_on_rename: True` – pervadintas straipsnis (tas pats URL, naujas title)
  laikomas NAUJA naujiena (Top Lyga: "X – Y (GYVAI)" → rezultatas tuo pačiu URL).
  Be šio flag'o seen_urls apsauga pervadinimus nutyli. Merge visada dedup'ina pagal
  URL – pervadinimas pakeičia seną įrašą, dublikato nelieka.

### Naujo saito pridėjimas (dažniausias darbas!)
1. Į `SITES` (failas `api/_sites_config.py`) pridėti dict su `rss` (jei WordPress – beveik visada yra `/feed/`)
2. Vartotojas pateiks sportas.lt **šaltinio ID** (`<option value="X">pavadinimas</option>`) → `sportas_source`
3. Jei reikia specialių kategorijų → `_SITE_CATS_OVERRIDE` (žr. žemiau)
4. Jei vartotojas pateiks **foto šaltinio ID** → `_SOURCE_MAP` (funkcijoje `upload_photo`)
5. Commit + push → Vercel autodeploy

## sportas.lt integracija

⚠️ Nuo 2026-07 adminas pasiekiamas tik su `?ileisk=1` (be jo `/Admin/login` – 404).
`_session()` prideda `sess.params = {"ileisk": "1"}` prie visų admin užklausų.

⚠️ **Nuo 2026-12 sportas.lt Cloudflare** užsienio duomenų centrams (Vercel – JAV)
rodo „Just a moment..." patikrą (403) → publikavimas krisdavo „Netikėtas atsakymas
(HTTP 403)". Lietuviško IP neblokuoja. Todėl **visa sportas.lt sesija eina per mūsų
VPS proxy**: Cherry Servers Cloud VPS (Šiauliai, `88.216.90.235`, Ubuntu 26.04,
3,63 €/mėn), **tinyproxy** portas 47128, BasicAuth, `FilterDefaultDeny` – leidžia
TIK sportas.lt, ltok.lt ir lkl.lt (ne atviras proxy). Vercel env `SPORTAS_PROXY=http://user:pass@88.216.90.235:47128`;
`_session()` jį deda į `sess.proxies` – KV, Telegram ir saitai eina tiesiogiai.
- SSH: `ssh -i ~/.ssh/fules_vps root@88.216.90.235` (raktas tik vartotojo Mac'e).
- Konfigas `/etc/tinyproxy/tinyproxy.conf`, domenų sąrašas `/etc/tinyproxy/filter`;
  AppArmor leidimas filtrui – `/etc/apparmor.d/local/tinyproxy`. Firewall: ufw 22 + 47128.
- Proxy kredencialai lokaliai `.env.proxy` (gitignore). Jei VPS neveikia – publikavimas
  vėl gaus 403; patikra: `curl -x "$SPORTAS_PROXY" https://www.sportas.lt/Admin/login?ileisk=1`.

### Kategorijos (`_SPORT_CATS` + `_SITE_CATS_OVERRIDE`)
```python
_SPORT_CATS = {"krepšinis": [22, 6], "futbolas": [103, 7],
               "ledo ritulys": [10, 99], "kitas sportas": [72, 89]}
_SITE_CATS_OVERRIDE = {
    "BC Kibirkštis":      [6, 49],    # Krepšinis + Moterų krepšinis
    "Lengvoji atletika":  [72, 88],   # Kitas sportas + Lengvoji atletika
    "Lietuva Basketball": [6, 137],   # Krepšinis + Lietuvos rinktinės
    "LTU Aquatics":       [15, 16],   # Vandens sportas + Plaukimas
}
```
Override turi pirmenybę: `cat_ids = _SITE_CATS_OVERRIDE.get(site) or _SPORT_CATS.get(sport, [])`

### Foto šaltiniai (`_SOURCE_MAP` funkcijoje `upload_photo`)
`{"saito vardas": ("foto_šaltinio_id", "parašas nuotr.")}`. Default: `("3", "Organizatorių nuotr.")`

### Nuotraukų formatai
- **Publikuojant imamas ORIGINALAS**: WordPress URL su dydžio priesaga
  (`IMG_2514-768x512.jpg`) `upload_photo` pakeičiamas į `IMG_2514.jpg`, jei HEAD
  grąžina 200 ir <8MB. Kortelėje dashboard'e lieka mažas variantas (greitis),
  o į sportas.lt keliauja pilna kokybė.
- sportas.lt galerija priima tik **jpg/png/gif**. WEBP/AVIF konvertuojami į JPEG
  per **Pillow** (`upload_photo`), failo vardas irgi keičiamas į `.jpg`.
  lietuva.basketball nuotraukas laiko TIK `.webp` (jpg varianto serveryje nėra,
  net og:image rodo webp) – be konvertavimo tokie straipsniai nepasipublikuodavo
  („❌ Netikėtas atsakymas" su tuščiu tekstu).
- ⚠️ Pillow turi būti **pyproject.toml** dependencies – Vercel diegia iš ten,
  ne iš requirements.txt (todėl ir lxml Vercel'yje neveikia, žr. spąstą #13).
  Patikra: `/api/health` rodo `"pillow": true`.

### Dublikatai: tas pats straipsnis dviem URL
Šaltiniai pervadina slug'us (WordPress `/127725-2/` → `/svarbia-pergale.../`,
zalgiris.lt `https-www-youtube-com-watch-v-...` → `futbolas-vs-regbis`), o
lengvoji.lt tą patį įrašą rodo per dvi kategorijas. Merge metu daromas **dedup
pagal (saitas, pavadinimas)** – sort stabilus, tad lieka ką tik parsiųstas įrašas
su dabartiniu URL. Telegram `notified_ids` raktas irgi pagal saitą+pavadinimą
(ne id), kad pervadintas straipsnis nesiųstų antro pranešimo.
Patikrinta su 300 KV straipsnių: pašalinti 4, visi tikri dublikatai.

**LKL pataisytos antraštės** (2026-12-17): lkl.lt pakeitus antraštę pasikeičia ir slug'as,
bet numeris lieka – `norm_url` palieka tik `/straipsniai/<nr>`. `seen_urls` tikrinami/rašomi
jau normalizuoti, tad pataisymas nėra nauja naujiena, o data paveldima iš seno įrašo.

**HTML kodai pavadinimuose** (`&quot;`, hockey.lt): iššifruojami `run_scraper` viduje po
KV skaitymo, NE fetch metu – id skaičiuojamas iš neapdoroto pavadinimo ir turi nesikeisti.

### Teksto formatavimas
- `_html_to_sportas()` konvertuoja HTML į sportas.lt formatą **išsaugant bold/em**
  (negalima naudoti get_text() – pradangina formatavimą; buvo LKL bug'as)
- `_ai_enrich()` – AI tagai ir teksto praturtinimas
- **YouTube video** (`_yt_ids`): rasti ID virsta markeriais straipsnio gale –
  `<p>##UArticlesInsert_Video_getVideo_yt/{ID}##</p>` (kiekvienas atskiroje eilutėje).
  Šaltiniai: RSS kūnas (WP iframe embed'ai), o jei ten nieko – straipsnio puslapis:
  pirma turinio konteineris, tada VISAS HTML. ⚠️ Puslapis imamas ir tada, kai RSS
  tekstas ILGAS (t. y. teksto fallback'as nesuveikė) – fkzalgiris.lt video deda
  ATSKIRAME bloke po tekstu (`<h5>Video</h5><div class="youtube-videos">`), tad
  RSS kūne jo nėra niekada. Papildomas parsisiuntimas daromas tik kai video dar
  nerastas (timeout 5s, nepavykus publikuojama be markerio). ⚠️ Pilno HTML skenavimas būtinas
  zalgiris.lt – ten video ne iframe, o Next.js JSON payload'e (`"videoUrl":"...watch?v=ID"`),
  turinyje iframe'ų 0. Konteineris renkamas PRIEŠ `decompose(["iframe",...])`,
  kitaip embed'ai jau būtų pašalinti. ID – tiksliai 11 simbolių, tad kanalų
  nuorodos (`youtube.com/@Kanalas`) nekliūva.

## Frontend + notificationai

Frontend (HTML/JS) yra `_INDEX_HTML` stringe, Service Worker – `_SW_JS` stringe (api/index.py).

### Notification logika (daug kartų taisyta – atsargiai!)
- Puslapis polls **`/api/version`** kas 10s (`_checkNew()`) – mažytis atsakymas
  (~100 B); pilnas `/api/articles` siunčiamas TIK kai versija pasikeitė. SW žadinamas kas 30s.
- **Notification siunčiamas TIK naujai ATSIRADUSIEMS recent ID** (`added` =
  recentIds, kurių nebuvo ankstesniame poll'e). NE kai recent sąrašas susitraukia
  (3h langas baigėsi) ar persirikiuoja – kitaip būtų pakartotiniai notificationai.
- Multi-tab apsauga: `localStorage` raktas `notifiedIds` (JSON list, max 100 ID) –
  pirma kortelė įrašo, kitos mato ir nebesiunčia
- `_lastRecent` formatas: `"id1,id2|count|firstId"` – localStorage ir atmintyje
  formatai PRIVALO sutapti (buvo bug'as)
- SW turi savo in-memory `_swPrevRecent`/`_swNotified` – naršyklei nužudžius SW,
  baseline atsistato per INIT žinutę iš puslapio

### Auth (APP_TOKEN)
- Publikavimo/admin endpointai (`/api/post`, `/api/upload-photo`, `/api/photos`,
  `/api/sources`, `/api/refresh`, `/api/photo-debug`, `/api/tg-test`, `/api/tl-history`, visi debug)
  reikalauja `X-App-Token` headerio arba `?token=` (curl'ui), kai Vercel env
  nustatytas `APP_TOKEN`. **Kol APP_TOKEN nenustatytas – viskas atvira (kaip anksčiau).**
- Frontend tokeną laiko `localStorage.appToken`; gavęs 401 paprašo per `prompt()`.
- `/api/article-text` atviras, bet priima tik mūsų saitų domenus (ne atviras proxy).
- Atviri lieka: `/`, `/sw.js`, `/api/articles`, `/api/version`, `/api/scrape-status`,
  `/api/cron`, `/api/cron-rss` (juos kviečia cron-job.org be tokeno!).

### Telegram
- Siunčia `run_scraper` (Actions per run_all.py ir atsarginis Vercel runas); dublikatus
  blokuoja atominis `notified_ids` SADD (raktas pagal saitą+pavadinimą)
- Tik kai `new_ids` netuščias IR `seen_ids` netuščias (pirmo paleidimo apsauga nuo spam)
- Tik straipsniai, kurių `first_seen` < 24h
- Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` (Vercel env + GitHub secrets)

## Žinomi spąstai (gotchas!)

1. **Brotli**: `requests` be `brotli` paketo grąžina binary šiukšles jei serveris
   siunčia `br`. VISUR `Accept-Encoding: "gzip, deflate"` (be br!). Buvo hockey.lt/lkl.lt bug'as.
2. **Vercel 10s**: `/api/cron-rss` og:image fallback timeout 2s (rss mode), kitur 4s.
   Nepridėti lėtų operacijų į RSS kelią.
3. **KV tinklo trukdžiai GitHub Actions**: run_all.py nepavykęs ciklas tiesiog praleidžiamas
   (kitas ciklas tą patį padaro). Žemo lygio retry SĄMONINGAI nėra – pakartotas
   `SADD notified_ids` grąžintų 0 ir Telegram pranešimas būtų prarastas.
4. **GitHub Actions schedule nepatikimas** – naudoti tik workflow_dispatch per API.
5. **LTOK/LKL = Cloudflare 403 iš debesies** – tik per VPS proxy (`via_proxy`).
6. **`merged.sort()` būtinas** po merge – kitaip seni straipsniai atsiduria viršuje.
7. **image_selector > og:image** – og:image kartais rodo ne herojinę nuotrauką (FK Žalgiris atvejis).
   Bet selektorius gali rodyti mažą variantą: hockey.lt `.news_item_img img` = `_2.php`
   (165x110), pilnas = `_1` (820x547) – tam `img_replace_re`. `fix_img` taikomas galutiniam
   `run_scraper` rezultatui (selektorius, og:image, KV įrašai), ne tik sąrašo paveikslui.
8. **`articles` KV yra SLIM** – be `html_content`/`text`. Publikavimui HTML imamas iš
   `html:{id}` rakto, o jo nesant – fallback parsisiunčia iš straipsnio URL (`_do_post`).
9. **Paveikslai cache'inami** – og:image/image_selector fetch daromas tik straipsniams,
   kurių paveikslo dar nėra KV `articles` (kitaip kas runą siųstųsi dešimtys puslapių).
   Papildomai: bandoma tik tiems, kuriuos pirmą kartą pamatėme prieš <6h (`_img_worth`) –
   jei per tiek nuotrauka neatsirado, jos nebus (buvo amžinai kartojama utenosjuventus.lt
   straipsniui, kurio puslapyje apskritai nėra paveikslo). Dar nematyti bandomi visada.
10. **Reklaminio šlamšto filtras** (`is_spam` faile `api/_sites_config.py`) – fk-panevezys.lt
   RSS srautas užterštas vokiškais/angliškais kazino ir pokerio SEO tekstais (13 iš 24
   straipsnių 2026-08-05). Taisyklė: antraštė su bent viena lietuviška raide (ąčęėįšųūž)
   VISADA praleidžiama; be jų – atmetama, jei yra vokiškų raidžių (äöüß), lošimų
   raktažodžių ar ≥2 svetimi tarnybiniai žodžiai. Filtruojama abiejuose scraperiuose
   IR merge metu (kad jau įrašytos šiukšlės išsivalytų). Patikrinta su 300 KV straipsnių:
   atmesta 13, visos tikros naujienos liko.
11. **`recent_ids` – dict, kaupiamas** – NEPERRAŠYTI plikų list'u, kitaip badge/notificationai
    vėl suges (senas bug'as: badge dingdavo per 1-2 min vietoj 3h).
12. **`anthropic` išimtas iš requirements.txt** (AI išjungtas) – įjungiant `_ai_enrich`,
    paketą reikia grąžinti.
13. **`lxml` su fallback** – Vercel'yje lxml realiai NEUŽSIKRAUNA (nors requirements.txt yra),
    kodas persijungia į `html.parser`. GitHub Actions ir lokaliai lxml veikia.
    Patikrinti: `/api/health` rodo aktyvų parserį.
14. **Vercel build/deploy būseną** galima patikrinti be Vercel CLI per GitHub API:
    `curl -s https://api.github.com/repos/ltutitasas/fules-online/commits/<sha>/status`
    ⚠️ Prie repo prikabinti ir seni užblokuoti account'ai („Account is blocked"),
    o pirmasis ir dabartinis projektai abu vadinasi `fules-online` – kontekstas
    „Vercel – fules-online" KARTOJASI. Dabartinį atskirti pagal `target_url`, kuriame
    yra **`/titas5/`**: `.../commits/<sha>/statuses` → filtruoti `'/titas5/' in target_url`.
    „success" = deploy gyvas; „failure" = build krito ir gyvas liko SENAS deploy!
15. **⚠️ Vercel rewrite NAIKINA kelią** (2026-08-05): Vercel funkcijai perduoda
    rewrite'o PASKIRTĮ, ne originalų kelią – Flask visoms užklausoms matydavo
    `PATH_INFO=/api/index.py` ir 404'indavo VISUS maršrutus (svetainė atrodė gyva,
    nes `/` ateidavo iš `public/index.html` + edge cache, bet visas API miręs:
    dashboard be naujienų, publikavimas „Unexpected token '<'", cron-rss nedirbo).
    Sprendimas: `vercel.json` rewrite perduoda `?__p=/$1`, o `_RestorePath` WSGI
    sluoksnis (api/index.py, iškart po `app = Flask()`) atstato `PATH_INFO`.
    **Nekeisti vercel.json į paprastą `destination: /api/index.py` – API vėl mirs.**
    Root'ui Vercel `__p` neperduoda, tad sluoksnis turi fallback: kai `__p` nėra,
    o kelias baigiasi `/api/index.py`, tai laikoma `/`.
    Diagnostika: laikinas catch-all `@app.route("/<path:p>")`, grąžinantis
    `request.path` + `PATH_INFO`, parodo, ką Flask realiai gauna.
    Tuo pačiu ištrintas `public/index.html` – statiniai failai turi pirmenybę
    prieš rewrite'ą, tad jis šešėliavo `_INDEX_HTML` ir rodė gegužės frontend'ą
    (be APP_TOKEN, be /api/version polling'o). **Į `public/` nieko nedėti.**
16. **Iš Word įkeltas turinys (rytasvilnius.lt)** – tekstas ne `<p>`, o `div.s3`/`div.s8`
    blokuose, žodžiai suskaldyti `<span>` gabalais per vidurį. Todėl teksto ištraukimas
    renka ir „lapinius" div (be blokinių vaikų, žr. `_is_wrapper_div`), o plain tekstui
    naudojamas `_el_text` – get_text BE separatoriaus (get_text(" ") darydavo „20 17m.",
    „pasikeit ė"). `_html_to_sportas` span'us unwrap'ina.

## Debug įrankiai

- `/api/debug-fetch?site=SaitoVardas&token=...` – parodo HTTP statusą, HTML ilgį,
  selektorių matches, html_preview. Naudinga aiškinantis kodėl saitas negrąžina straipsnių.
- `/api/cron-rss?plog=1` – **fantomų registras**: seni straipsniai, kurie buvo palaikyti
  naujais (2026-08-13 tokie fchegelmann.com straipsniai lėkdavo į Telegram). Įrašuose
  `fs=false` → KV prarado `first_seen` (duomenų praradimas); `fs=true` → pakito straipsnio
  id (šaltinis keitė pavadinimą/URL). Rašoma į KV `phantom_log` tik įvykus atvejui.
  Telegram tokių nebesiunčia – vartai reikalauja, kad straipsnio SAVA data būtų <48h.
- `/api/scrape-status` – kada kiekvienas saitas paskutinį kartą grąžino straipsnių
  (jei saito nėra arba `ok` senas – saitas tyliai miręs, tikrinti debug-fetch).
- `/api/version` – greitas patikrinimas ar scraperiai gyvi (`ts` articles_meta viduje).
- `/api/cron-rss` atsakymo `img_dbg` – og/REST nuotraukų eilės diagnostika:
  {cand, tried:[saitai], resolved}. Eilė ribota 6/runą (Vercel 10s apsauga), kandidatai
  tik KV sąraše esantys/nauji straipsniai (feed'ų seni įrašai, kuriuos merged[:300]
  nukerta, eilės neužima – buvo badavimo bug'as).
- `/api/article-text` atsakymo `up_status` – upstream HTTP statusas (WAF diagnostikai).
- `/api/tl-history` – Top Lyga versijų istorija: kiekvieno mačo laiko juosta su diff'u
  (➕ pridėti / ➖ pašalinti sakiniai, 📝 pavadinimo pakeitimai X→Y). Token'u apsaugotas.
  Duomenis kaupia `run_all.py` į `tl_hist` (tik pokyčio metu, 0 naujų HTTP – tekstas
  imamas iš jau atsisiųsto `fetch_text_sig` puslapio). Frontend mygtukas „📜 Top Lyga pakeitimai".
- GitHub Actions logs: https://github.com/ltutitasas/fules-online/actions
- **Ciklų rezultatai be prisijungimo** – run_all.py kiekvieną ciklą rašo GitHub
  anotaciją („RSS 18/18 saitų (175 str.) · HTTP 7/7 · naujų 0 · 3 s"), o tuščius
  saitus – įspėjimu. Žurnalai per API be tokeno neprieinami (403), anotacijos – taip:
  `curl -s .../actions/workflows/scrape-http.yml/runs?per_page=1` → run id →
  `.../actions/runs/<id>/jobs` → job id → `.../check-runs/<job_id>/annotations`.
- cron-job.org dashboard – execution history (200 OK / 204 No Content = OK)

## Env kintamieji / Secrets

| Kintamasis | Kur |
|---|---|
| `KV_REST_API_URL`, `KV_REST_API_TOKEN` | Vercel env + GitHub secrets |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Vercel env + GitHub secrets |
| `APP_TOKEN` | Vercel env – publikavimo endpointų apsauga (nenustatytas = atvira) |
| `SPORTAS_PROXY` | Vercel env + GitHub secret – sportas.lt, ltok.lt, lkl.lt per VPS proxy |
| GitHub PAT (`ghp_...`) | cron-job.org Job 2 header |
| `CYCLES` | GitHub Actions workflow input – scrape ciklų sk. viename rune (default 1) |

## Deployment

```bash
cd /Users/macbook/Downloads/fules-online
git add <failai> && git commit -m "..." && git push origin main
# Vercel deploy automatinis (~30-60s). GitHub Actions ima naują kodą kitame runs.
```
