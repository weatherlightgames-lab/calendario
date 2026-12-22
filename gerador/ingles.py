# Página em inglês (/en/) para turistas, estudantes Erasmus e jogadores de passagem por Évora.
# Gerada a partir de series.json (eventos regulares) e futuros.json (eventos especiais): fica sempre atualizada.
import datetime as dt, html, json, os
import series
from series import BASE, MAPS, DISCORD, PASTA, preco_txt, esp_slug

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAS = {"Monday": "Mondays", "Tuesday": "Tuesdays", "Wednesday": "Wednesdays", "Thursday": "Thursdays",
        "Friday": "Fridays", "Saturday": "Saturdays", "Sunday": "Sundays"}
ORDEM = list(DIAS)
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MESES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
# Igual a HORARIO em extras.py (mudar os dois juntos)
import horario
HOURS = [("Monday and Tuesday", "Closed"), ("Wednesday and Friday", "3 pm – 11 pm"), ("Thursday, Saturday and Sunday", "3 pm – 8:30 pm")]
# Igual a PRECISA em extras.py, em inglês
NEEDS = {"magic": "Magic: The Gathering Companion app and a Wizards account (you join with the event code)",
         "poke": "Pokémon Player ID (we can create one with you in store); the Pokémon Access app is recommended",
         "op": "Bandai TCG+ app and account", "digi": "Bandai TCG+ app and account", "gundam": "Bandai TCG+ app and account",
         "ygo": "Neuron app and KONAMI ID (we can create one with you in store)",
         "rift": "Riftbound Gaming Network account", "cyber": "Melee account"}


def preco(p):
    p = float(p)
    if p == 0: return "Free"
    return f"€{int(p)}" if p == int(p) else f"€{p:.2f}"


def hora(h):
    hh, mm = map(int, h.split(':'))
    return f"{(hh - 1) % 12 + 1}{'' if mm == 0 else f':{mm:02d}'} {'am' if hh < 12 else 'pm'}"


def data(iso):
    x = dt.date.fromisoformat(iso)
    return f"{WD[x.weekday()]}, {MESES[x.month - 1]} {x.day}"


def thumb(arte):
    return (f'<img src="/img/{arte}-v.jpg" alt="" width="48" height="64" loading="lazy">' if arte else '<i></i>')


def pagina(SER, FUT):
    url = f"{BASE}/en/"
    hoje = dt.date.today().isoformat()
    regs = sorted([s for s in SER if not s.get('pausa')], key=lambda s: (ORDEM.index(s['dia']), s['hora']))
    linhas = ''.join(
        f'<li>{thumb(s.get("arte"))}<span>{DIAS[s["dia"]]} · {hora(s["hora"])}</span><span><a href="/{s["slug"]}/">{html.escape(s["titulo"])}</a> — {html.escape(s["nome_jogo"])}</span><span>{preco(s["preco"])}</span></li>'
        for s in regs)
    fut = [f for f in sorted(FUT, key=lambda x: (x['iso'], x['hora'])) if f['iso'] >= hoje][:8]
    esp = ''.join(
        f'<li>{thumb(f.get("arte"))}<span>{data(f["iso"])} · {hora(f["hora"])}</span><span><a href="/{PASTA.get(f["jogo"], f["jogo"])}/{esp_slug(f)}/">{html.escape(f["evento"])}</a> — {html.escape(f["nome_jogo"])}</span><span>{preco(f["preco"])}</span></li>'
        for f in fut)
    jogos = []
    for s in SER:
        if s['jogo'] not in [j for j, _ in jogos]: jogos.append((s['jogo'], s['nome_jogo']))
    apps = ''.join(f'<li><span>{html.escape(n)}</span><span>{html.escape(NEEDS[g])}</span></li>' for g, n in jogos if g in NEEDS)
    desc = ("Game store in Évora, Portugal: Pokémon, Magic, One Piece and other trading cards (mostly English editions), anime figures, Gunpla and collectibles. Weekly Magic: The Gathering (MTG), Pokémon, One Piece, Yu-Gi-Oh!, Riftbound, "
            "Digimon and Gundam tournaments, open to visitors. Schedule, prices and how to join.")
    faq = [
        ("What can I buy at Weatherlight?",
         "Booster packs and boxes, decks and collections for the main trading card games, anime figures, Gunpla and other model kits, miniatures, board games, sleeves, binders and other accessories. "
         f"See the <a href=\"{series.NOVIDADES}/en/\">latest arrivals</a>."),
        ("Is there a card shop in Évora?",
         "Yes: Weatherlight Games &amp; Collectibles, a game store in Évora with Pokémon TCG, Magic: The Gathering, One Piece Card Game, Yu-Gi-Oh!, "
         "Digimon, Gundam Card Game, Riftbound and more, plus anime figures, Gunpla and miniatures."),
        ("Are your trading cards in English?",
         "Most of our trading card products are English editions, so they're easy to play with wherever you live. Each product name shows its language (EN)."),
        ("Can I play in an event while I'm visiting?",
         "Of course! Pick an event above, create your account in the game's app before you come, and arrive a little early to check in at the counter."),
        ("Do you speak English?", "We all do, so just ask!"),
        ("Do you sell single cards?", "Not at the moment: we sell sealed products only, in the shop and online."),
        ("Where is the shop?", f"At Rua Frei José Maria Évora, Nº2, 7005-495 Évora, Portugal. <a href=\"{MAPS}\">Open it in Google Maps</a>."),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "inLanguage": "en", "name": "Weatherlight — Game store in Évora, Portugal", "url": url,
         "primaryImageOfPage": f"{BASE}/img/fachada.webp",
         "about": {"@type": "GameStore", "name": "Weatherlight Games & Collectibles", "url": "https://www.weatherlightgames.pt/"}},
        {"@type": "FAQPage", "url": url, "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": __import__("re").sub("<[^>]+>", "", a).replace("&amp;", "&")}} for q, a in faq]}]}
    css = (".evl{list-style:none;margin:0;padding:0}"
           ".evl li{display:grid;grid-template-columns:48px minmax(10rem,13rem) minmax(0,1fr) auto;gap:.15rem 1rem;align-items:center;padding:.55rem 0;border-top:1px dashed var(--line)}"
           ".evl li:first-child{border-top:0;padding-top:0}.evl li span:nth-of-type(1),.evl li span:nth-of-type(3){color:var(--muted)}"
           ".evl img,.evl i{width:48px;height:64px;object-fit:cover;border-radius:4px;background:var(--foam);display:block}"
           ".evl a,.box a{color:var(--link)}"
           ".apps li{display:grid;grid-template-columns:minmax(9rem,15rem) 1fr;gap:.2rem 1rem}.apps li span:last-child{color:var(--muted)}"
           ".horario li span:last-child{color:var(--muted)}.box p+p{margin-top:.7rem}"
           ".faixa{position:relative;z-index:0;height:calc(clamp(150px,24vw,320px) + 120px);margin-top:-120px;overflow:hidden;background:#13232a}"
           ".faixa img{display:block;width:100%;height:100%;object-fit:cover}"
           "header.cf{position:relative;z-index:2;-webkit-mask-image:linear-gradient(to bottom,#000 calc(100% - 120px),transparent);mask-image:linear-gradient(to bottom,#000 calc(100% - 120px),transparent)}"
           "header.cf::after{display:none}header.cf .wrap{padding-bottom:8.5rem}"
           ".galeria-loja{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-flow:dense;gap:.6rem;margin-top:.8rem}"
           ".galeria-loja img{width:100%;height:100%;object-fit:cover;border-radius:10px;display:block;aspect-ratio:16/9}"
           ".galeria-loja .alta{grid-row:span 2}.galeria-loja .alta img{aspect-ratio:auto}.galeria-loja .larga{grid-column:span 2}"
           "@media(max-width:700px){.galeria-loja{grid-template-columns:1fr 1fr}.galeria-loja .alta{grid-row:auto}.galeria-loja .alta img{aspect-ratio:9/16}}"
           ".faq dt{font-weight:500;margin-top:1rem}.faq dt:first-of-type{margin-top:.4rem}.faq dd{margin:.25rem 0 0;color:var(--muted)}"
           "@media (max-width:560px){.evl li{grid-template-columns:48px minmax(0,1fr) auto;align-items:start}.evl img,.evl i{grid-row:1/3}"
           ".evl li span:nth-of-type(1){grid-column:2/-1}.evl li span:nth-of-type(2){grid-column:2}.evl li span:nth-of-type(3){grid-column:3;grid-row:2}.apps li{grid-template-columns:1fr}}")
    head = series.SHELL
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Game store in Évora, Portugal: trading cards, anime figures & TCG tournaments | Weatherlight</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="pt" href="{BASE}/">
{head['fonts']}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{head['style']}
{head['css2']}
<style>{css}</style>
</head>
<body>
<header class="cf">
  <div class="wrap">
    <span class="crumbs"><a href="/">Calendário Weatherlight</a> › English</span>
    <h1>Game store in <em>Évora</em>, Portugal</h1>
    <p class="sub">Trading cards, anime figures, Gunpla and collectibles, plus weekly tournaments, at Weatherlight</p>
    <div class="info"><span>Rua Frei José Maria Évora, Nº2, 7005-495 Évora</span><a href="tel:+351266735119">📞 +351 266 735 119</a><a href="{MAPS}">📍 Map</a><a href="https://novidades.weatherlightgames.pt/en/">🆕 New arrivals</a><a href="https://anime.weatherlightgames.pt/en/">🌸 Anime figures</a><a href="https://www.weatherlightgames.pt/">Online store</a><a href="https://www.instagram.com/weatherlightgames/">Instagram</a><a href="{DISCORD}">Discord</a><a href="/en/new-in-evora/">👋 New in Évora?</a><a href="/">📅 Weekly calendar</a><a href="/" hreflang="pt" lang="pt">🇵🇹 Português</a></div>
  </div>
</header>
<div class="faixa"><img src="/img/fachada.webp" alt="The front of the Weatherlight Games shop on Rua Frei José Maria Évora, Évora" style="object-position:50% 75%" fetchpriority="high"></div>
<main>
  <div class="wrap">
    <section class="box"><h2>Welcome aboard</h2>
      <p class="m">Weatherlight Games &amp; Collectibles is a game store in the centre of Évora, open since 2020. Come in for trading card games (Pokémon TCG, Magic: The Gathering, One Piece Card Game, Yu-Gi-Oh!, Digimon, Gundam, Riftbound and more, mostly in English), anime figures, Gunpla and other model kits, miniatures, board games, sleeves and accessories. Look for the white building with Pikachu, Luffy and Yugi in the windows!</p>
      <p class="m">Want to play too? We run around 15 events a week, from relaxed weekly events to official tournaments, and visitors are always welcome. Our whole team speaks English, and English cards are allowed in most official tournaments in Portugal.</p></section>
    {series.novidades_html(".", "Latest arrivals", 10, "en", True)}
    <p class="m small">Into anime? See every figure, Blind Box and plushie in stock on <a href="https://anime.weatherlightgames.pt/en/">Anime in Évora</a>.</p>
    <section class="box"><h2>Weekly events</h2><ul class="evl">{linhas}</ul>
      <p class="m small">Holidays and schedule changes are announced in the <a href="/">weekly calendar</a> (in Portuguese, with dates and times).</p></section>
    {f'<section class="box"><h2>Upcoming special events</h2><ul class="evl">{esp}</ul></section>' if esp else ''}
    <section class="box"><h2>How to join</h2>
      <p class="m">Most games use an official app for sign-ups, pairings and results, so create your account before you come. On the day, check in at our counter within the time shown in the event details. The entry fee is paid at check-in.</p>
      <ul class="dates apps" style="margin-top:.9rem">{apps}</ul>
      <p class="m small">For Constructed events, bring your own deck. For Sealed, Draft and Prereleases, you get the cards at the event. Questions? Ask us on <a href="{DISCORD}">Discord</a>.</p></section>
    <section class="box faq"><h2>Frequently asked questions</h2><dl>{''.join(f'<dt>{q}</dt><dd>{a}</dd>' for q, a in faq)}</dl></section>
    <section class="box"><h2>Visit us</h2><ul class="dates horario">{''.join(f'<li><span>{d}</span><span>{h}</span></li>' for d, h in HOURS)}{horario.linhas(True)}</ul>
      <p class="m small">Rua Frei José Maria Évora, Nº2, 7005-495 Évora, Portugal · <a href="{MAPS}">Open in Maps</a> · +351 266 735 119 · <a href="https://www.weatherlightgames.pt/">Online store</a> (in Portuguese)</p></section>
    <section class="box"><h2>Inside the store</h2>
      <p class="m">More than a dozen card games, anime figures, model kits and accessories, plus tables to play on every week. This is what's waiting for you in Évora.</p>
      <div class="galeria-loja"><a class="alta" href="/img/loja/5.webp"><img src="/img/loja/5.webp" alt="Shelves of Pokémon booster packs, displays and plushies" width="787" height="1400" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/7.webp"><img src="/img/loja/7.webp" alt="Front of Weatherlight Games in Évora, with windows for card games, board games, game supplies and collectibles" width="1600" height="900" loading="lazy" decoding="async"></a><a class="alta" href="/img/loja/6.webp"><img src="/img/loja/6.webp" alt="Shelf of sealed products from several card games" width="787" height="1400" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/8.webp"><img src="/img/loja/8.webp" alt="Play area with tables and chairs for tournaments, next to the anime figure shelves" width="1600" height="900" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/10.webp"><img src="/img/loja/10.webp" alt="The play room seen from the back, with the counter, figures, Funko Pop and the miniatures cabinet" width="1600" height="900" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/9.webp"><img src="/img/loja/9.webp" alt="Shelves of anime figures, Funko Pop and One Piece and Pokémon plushies" width="1600" height="900" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/13.webp"><img src="/img/loja/13.webp" alt="View from the counter over the play tables and the accessories and Magic: The Gathering shelves" width="1600" height="900" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/11.webp"><img src="/img/loja/11.webp" alt="Wall of dice, deck boxes, playmats and mystery bags by the window" width="1600" height="900" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/12.webp"><img src="/img/loja/12.webp" alt="Ultimate Guard sleeves, deck boxes, sealed products and the store counter" width="1600" height="900" loading="lazy" decoding="async"></a><a class="larga" href="/img/loja/1.webp"><img src="/img/loja/1.webp" alt="Play tables and shelves of trading card games, figures and plushies" width="1400" height="788" loading="lazy" decoding="async"></a></div>
      <p class="m small" style="margin-top:.8rem">Want to see it packed on a tournament day? Follow our weekly recaps on <a href="https://www.instagram.com/weatherlightgames/">Instagram</a>.</p></section>
  </div>
</main>
<footer><div class="wrap"><p class="close">See you at the table! Join our community on <a href="{DISCORD}">Discord</a> or follow us on <a href="https://www.instagram.com/weatherlightgames/">Instagram</a>.</p></div></footer>
</body>
</html>
"""
    page = page.replace('<a href="http', '<a target="_blank" rel="noopener" href="http')
    os.makedirs(os.path.join(RAIZ, 'en'), exist_ok=True)
    fn = os.path.join(RAIZ, 'en', 'index.html'); open(fn, 'w').write(page)
    series.OG.append((fn, url, "Évora, Portugal", "Game store in Évora", "Weekly TCG tournaments, open to visitors", []))
    return [url]
