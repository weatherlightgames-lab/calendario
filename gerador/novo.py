"""Páginas para quem acabou de chegar a Évora (e procura o que fazer ou como conhecer pessoas):
- /novo-em-evora/      (PT)
- /en/new-in-evora/    (EN)
Lista os eventos regulares de series.json, por dia. Os textos das perguntas vêm da Central de Ajuda (CENTRAL).
"""
import os, json, html
import series
from series import BASE, MAPS, DISCORD, PASTA, CENTRAL
import extras
from extras import cabeca, ALVO, RAIZ, HORARIO

ORDEM = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DIA_PT = {"Wednesday": "Quarta", "Thursday": "Quinta", "Friday": "Sexta", "Saturday": "Sábado", "Sunday": "Domingo", "Monday": "Segunda", "Tuesday": "Terça"}
DIA_EN = {d: d for d in ORDEM}
HORARIO_EN = [("Monday and Tuesday", "Closed"), ("Wednesday and Friday", "3 pm – 11 pm"), ("Thursday, Saturday and Sunday", "3 pm – 8:30 pm")]
INSTA = "https://www.instagram.com/weatherlightgames/"
ANIME = "https://anime.weatherlightgames.pt/"
GUNDAM = "https://gundam.weatherlightgames.pt/"

CSS = (".semana-l{list-style:none;margin:0;padding:0;display:grid;gap:.5rem}"
       ".semana-l li{display:grid;grid-template-columns:8.5rem minmax(0,1fr) auto;gap:.2rem .9rem;align-items:baseline;padding:.55rem 0;border-bottom:1px solid var(--line)}"
       ".semana-l li:last-child{border-bottom:0}.semana-l .d{font-weight:500;white-space:nowrap}.semana-l .p{color:var(--muted);white-space:nowrap}"
       ".semana-l small{display:block;color:var(--muted)}"
       "@media (max-width:560px){.semana-l li{grid-template-columns:1fr auto}.semana-l .d{grid-column:1/-1}}"
       ".porta{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem}@media (max-width:760px){.porta{grid-template-columns:1fr}}"
       ".porta a{display:block;text-decoration:none;background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:.9rem 1rem;color:var(--ink)}"
       ".porta a strong{display:block;font-weight:500;margin-bottom:.25rem}.porta a span{color:var(--muted);font-size:.92rem}"
       ".horario li span:last-child{color:var(--muted)}")


def _preco(p, en=False):
    p = float(p)
    if not p: return "Free" if en else "Gratuito"
    s = f"{p:.2f}"
    return f"€{s}" if en else s.replace(".", ",") + " €"


def _regulares(SER):
    return sorted([s for s in SER if not s.get("pausa")], key=lambda s: (ORDEM.index(s["dia"]), s["hora"]))


def _lista(SER, en=False):
    dias = DIA_EN if en else DIA_PT
    out = []
    for s in _regulares(SER):
        url = f"/{s['slug']}/"
        out.append(f'<li><span class="d">{dias[s["dia"]]} · {s["hora"]}</span>'
                   f'<span><a href="{url}">{html.escape(s["titulo"])}</a><small>{html.escape(s["nome_jogo"])}</small></span>'
                   f'<span class="p">{_preco(s["preco"], en)}</span></li>')
    return f'<ul class="semana-l">{"".join(out)}</ul>'


def _faq_ld(perg):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in perg]}


def _escrever(rel, page):
    pasta = os.path.join(RAIZ, *rel.strip("/").split("/"))
    os.makedirs(pasta, exist_ok=True)
    fn = os.path.join(pasta, "index.html"); open(fn, "w").write(ALVO(page))
    return fn


def pt(SER):
    url = f"{BASE}/novo-em-evora/"
    n = len(_regulares(SER))
    gratis = [s for s in _regulares(SER) if not float(s["preco"])]
    perg = [
        ("Onde posso conhecer pessoas em Évora?",
         f"Uma boa forma é juntares-te a uma atividade regular. Na Weatherlight há {n} noites e tardes de jogos todas as semanas, de quarta a domingo: "
         "Magic, Pokémon, One Piece, Yu-Gi-Oh!, Riftbound, Digimon, Gundam e Cyberpunk. Cada evento junta pessoas com o mesmo gosto à volta da mesa."),
        ("O que fazer em Évora à noite durante a semana?",
         "Às quartas e sextas há eventos de jogos de cartas na Weatherlight a partir das 20:00, e aos fins de semana há tardes de jogo a partir das 15:00. "
         "Vê o calendário da semana para saberes o que há em cada dia."),
        CENTRAL["sozinho"], CENTRAL["primeira"], CENTRAL["iniciante"],
    ]
    destaque = (f' O {html.escape(gratis[0]["titulo"])} de {DIA_PT[gratis[0]["dia"]].lower()} é gratuito.' if gratis else "")
    desc = ("Acabaste de chegar a Évora? Estudas, trabalhas ou vieste viver para cá? Há noites de jogos todas as semanas na Weatherlight "
            "para conheceres pessoas: horários, preços e como começar, mesmo sem nunca ter jogado.")
    page = cabeca("Novo em Évora? Conhece pessoas em noites de jogos | Weatherlight", desc, url, [_faq_ld(perg)], CSS).replace(
        '</head>', f'<link rel="alternate" hreflang="pt" href="{url}"><link rel="alternate" hreflang="en" href="{BASE}/en/new-in-evora/"></head>', 1) + f"""
<body>
<header>
  <div class="wrap">
    <span class="crumbs"><a href="/">Calendário Weatherlight</a> › Novo em Évora</span>
    <h1>Novo em Évora?</h1>
    <p class="sub">Noites de jogos todas as semanas, para conheceres pessoas com os mesmos gostos</p>
  </div>
</header>
<main>
  <div class="wrap">
    <section class="box">
      <p class="m">Vieste estudar para a universidade, começaste a trabalhar no hospital ou mudaste-te para Évora há pouco tempo? Mudar de cidade é ótimo, mas conhecer pessoas leva tempo.
      Uma das formas mais fáceis é ter um sítio fixo, todas as semanas, onde encontras sempre as mesmas caras.</p>
      <p class="m" style="margin-top:.7rem">Na Weatherlight há {n} eventos regulares por semana, de quarta a domingo, com jogos de cartas como Magic, Pokémon, One Piece, Yu-Gi-Oh!, Digimon e Gundam.
      Não precisas de conhecer ninguém nem de saber jogar: muitas pessoas vieram ao primeiro evento sozinhas.{destaque}</p>
    </section>
    <section class="box"><h2>O que há todas as semanas</h2>{_lista(SER)}
      <p class="m small">Em feriados e férias pode haver mudanças: confirma sempre no <a href="/">calendário da semana</a>, onde também estão os eventos especiais.</p></section>
    <section class="sec"><h2>Por onde começar</h2><div class="porta">
      <a href="/primeira-vez/"><strong>Primeira vez num evento?</strong><span>Como funciona o check-in, que aplicação precisas e o que levar.</span></a>
      <a href="{DISCORD}"><strong>Junta-te ao Discord</strong><span>Conhece a comunidade antes de vires e pergunta o que quiseres.</span></a>
      <a href="{INSTA}"><strong>Segue-nos no Instagram</strong><span>Recaps semanais, novidades e eventos especiais.</span></a>
    </div></section>
    <section class="box"><h2>Mais do que cartas</h2>
      <p class="m">Também gostas de anime ou de montar Gunpla? Vê as <a href="{ANIME}">figuras de anime</a> e o <a href="{GUNDAM}">Universo Gundam em Évora</a>, com Model Kits, ferramentas e eventos de Gundam.</p></section>
    <section class="box"><h2>Horário e morada</h2><ul class="dates horario">{''.join(f'<li><span>{d}</span><span>{h}</span></li>' for d, h in HORARIO)}</ul>
      <p class="m small">Rua Frei José Maria Évora, Nº2, Évora · <a href="{MAPS}">Ver no mapa</a> · 266 735 119</p></section>
    <section class="box faq"><h2>Perguntas frequentes</h2><dl>{''.join(f'<dt>{html.escape(q)}</dt><dd>{html.escape(a)}</dd>' for q, a in perg)}</dl></section>
    <p class="m small">🇬🇧 <a href="/en/new-in-evora/" hreflang="en" lang="en">New in Évora? Read this page in English</a></p>
  </div>
</main>
<footer><div class="wrap"><p class="close">Tens dúvidas? Junta-te à nossa comunidade no <a href="{DISCORD}">Discord</a>! 👾</p></div></footer>
</body>
</html>
"""
    fn = _escrever("novo-em-evora", page)
    series.OG.append((fn, url, "Évora · Weatherlight", "Novo em Évora?", "Noites de jogos para conhecer pessoas", []))
    return url


def en(SER):
    url = f"{BASE}/en/new-in-evora/"
    n = len(_regulares(SER))
    perg = [
        ("How can I meet people in Évora?",
         f"Joining a regular activity is one of the easiest ways. Weatherlight hosts {n} game nights and afternoons every week, Wednesday to Sunday: "
         "Magic, Pokémon, One Piece, Yu-Gi-Oh!, Riftbound, Digimon, Gundam and Cyberpunk. Every event brings together people who share the same hobby."),
        ("What is there to do in Évora in the evening?",
         "On Wednesdays and Fridays there are card game events at Weatherlight from 8 pm, and on weekends there are afternoon events from 3 pm. "
         "Check the weekly calendar to see what's on each day."),
        ("Can I come on my own?",
         "Of course! Many people came to their first event without knowing anyone. Our community is used to welcoming new players."),
        ("Do I need to know how to play?",
         "No. The weekly events are meant for playing, learning and having fun. If it's your first time, just ask for help."),
    ]
    desc = ("Just moved to Évora to study or work? Weatherlight hosts game nights every week where you can meet people: schedule, prices and how to start, even if you've never played.")
    page = cabeca("New in Évora? Meet people at weekly game nights | Weatherlight", desc, url, [_faq_ld(perg)], CSS).replace(
        '<html lang="pt">', '<html lang="en">', 1).replace(
        '</head>', f'<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="pt" href="{BASE}/novo-em-evora/"></head>', 1) + f"""
<body>
<header>
  <div class="wrap">
    <span class="crumbs"><a href="/en/">Weatherlight Évora</a> › New in Évora</span>
    <h1>New in Évora?</h1>
    <p class="sub">Game nights every week, to meet people who like the same things you do</p>
  </div>
</header>
<main>
  <div class="wrap">
    <section class="box">
      <p class="m">Came to Évora to study, on Erasmus or for work? Moving to a new city is exciting, but making friends takes time.
      One of the easiest ways is having a regular place, every week, where you keep meeting the same people.</p>
      <p class="m" style="margin-top:.7rem">Weatherlight is a game store in Évora with {n} regular events a week, Wednesday to Sunday, with card games like Magic, Pokémon, One Piece, Yu-Gi-Oh!, Digimon and Gundam.
      You don't need to know anyone or know how to play: many people came to their first event on their own.</p>
    </section>
    <section class="box"><h2>Every week</h2>{_lista(SER, en=True)}
      <p class="m small">Holidays can change the schedule: always check the <a href="/en/">weekly events page</a>, which also lists special events.</p></section>
    <section class="sec"><h2>Where to start</h2><div class="porta">
      <a href="/en/"><strong>How to join an event</strong><span>Weekly events, apps you need and opening hours, in English.</span></a>
      <a href="{DISCORD}"><strong>Join our Discord</strong><span>Meet the community before you come and ask anything.</span></a>
      <a href="{INSTA}"><strong>Follow us on Instagram</strong><span>Weekly recaps, new arrivals and special events.</span></a>
    </div></section>
    <section class="box"><h2>More than cards</h2>
      <p class="m">Into anime or building Gunpla? See our <a href="https://anime.weatherlightgames.pt/en/">anime figures</a> and the <a href="{GUNDAM}">Gundam universe in Évora</a>.</p></section>
    <section class="box"><h2>Opening hours and address</h2><ul class="dates horario">{''.join(f'<li><span>{d}</span><span>{h}</span></li>' for d, h in HORARIO_EN)}</ul>
      <p class="m small">Rua Frei José Maria Évora, Nº2, 7005-495 Évora · <a href="{MAPS}">Map</a> · +351 266 735 119</p></section>
    <section class="box faq"><h2>FAQ</h2><dl>{''.join(f'<dt>{html.escape(q)}</dt><dd>{html.escape(a)}</dd>' for q, a in perg)}</dl></section>
    <p class="m small">🇵🇹 <a href="/novo-em-evora/" hreflang="pt" lang="pt">Ler esta página em português</a></p>
  </div>
</main>
<footer><div class="wrap"><p class="close">Questions? Join our community on <a href="{DISCORD}">Discord</a>! 👾</p></div></footer>
</body>
</html>
"""
    fn = _escrever("en/new-in-evora", page)
    series.OG.append((fn, url, "Évora · Weatherlight", "New in Évora?", "Game nights to meet people", []))
    return url


def gerar(SER):
    return [pt(SER), en(SER)]
