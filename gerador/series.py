"""Gera as páginas fixas dos eventos regulares (../<jogo>/<evento>/index.html), o sitemap.xml e o robots.txt.
Chamado no fim de build.py. Dados: series.json (eventos regulares), details.json (textos) e semana.json (datas desta semana)."""
import json, html, re, os
import horario
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI)
BASE='https://eventos.weatherlightgames.pt'
DISCORD='https://discord.gg/HTCZeJZuVk'; MAPS='https://maps.app.goo.gl/GnKdFUwrm1J6o46P9'
CA='https://www.weatherlightgames.pt/page/central-de-ajuda-weatherlight'; GL='https://www.weatherlightgames.pt/page/glossario'
MORADA='Rua Frei José Maria Évora, Nº2, 7005-495 Évora'
ADDR={"@type":"Place","name":"Weatherlight Games & Collectibles","address":{"@type":"PostalAddress","streetAddress":"Rua Frei José Maria Évora, Nº2","postalCode":"7005-495","addressLocality":"Évora","addressCountry":"PT"}}
ORG={"@type":"Organization","name":"Weatherlight Games & Collectibles","url":"https://www.weatherlightgames.pt"}
PL={"Monday":"Todas as segundas","Tuesday":"Todas as terças","Wednesday":"Todas as quartas","Thursday":"Todas as quintas",
    "Friday":"Todas as sextas","Saturday":"Todos os sábados","Sunday":"Todos os domingos"}

# Perguntas da Central de Ajuda (texto da própria Central, ligeiramente encurtado)
CENTRAL={
 "primeira":("Nunca participei num evento. Posso aparecer na mesma?","Claro! Muitas pessoas participam nos nossos eventos pela primeira vez e não é preciso ter um deck perfeito ou muita experiência para desfrutar do hobby. Cada evento é uma oportunidade para aprender, conhecer a comunidade e passar um bom momento à volta da mesa."),
 "sozinho":("Posso aparecer sozinho?","Claro! Muitas pessoas vieram ao seu primeiro evento sem conhecer ninguém. A nossa comunidade está habituada a receber novos jogadores e teremos todo o gosto em ajudar-te a dar os primeiros passos. O mais difícil costuma ser entrar pela porta. Depois disso, o hobby faz o resto."),
 "iniciante":("Posso participar mesmo sendo iniciante?","Claro. Os encontros semanais são pensados precisamente para jogar, aprender e divertir-se. Se for a tua primeira experiência, não hesites em pedir ajuda: a comunidade costuma ser bastante acolhedora."),
 "competitivos":("Os eventos são muito competitivos?","Existem eventos para diferentes tipos de jogadores: alguns mais competitivos, outros pensados para experimentar estratégias num ambiente descontraído. Para nós, cada evento é mais do que uma competição."),
 "sleeves_ilustradas":("Posso usar Sleeves ilustradas?","Sim. Desde que todas as sleeves do deck sejam iguais, estejam em bom estado e cumpram as regras do jogo. Muitos jogadores protegem-nas com Outer Sleeves para reduzir o desgaste."),
 "sleeves_ygo":("Que Sleeves preciso para Yu-Gi-Oh!?","As cartas de Yu-Gi-Oh! são mais pequenas do que as da maioria dos jogos, por isso precisas de sleeves Japanese Size. Se tiveres dúvidas, teremos todo o gosto em ajudar-te a escolher."),
}
DIA_ISO={"Monday":0,"Tuesday":1,"Wednesday":2,"Thursday":3,"Friday":4,"Saturday":5,"Sunday":6}
DIA_NOME=["Segunda-feira","Terça-feira","Quarta-feira","Quinta-feira","Sexta-feira","Sábado","Domingo"]
MESES=["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]

# Pergunta "Como me posso inscrever?" por jogo (confirmado pela equipa a 24/10/2026: contas obrigatórias; pagamento no check-in ao balcão)

def mtg(nome):
    """Magic aparece também como MTG (é assim que muita gente pesquisa)."""
    return "Magic: The Gathering (MTG)" if nome == "Magic: The Gathering" else nome

def _app(nome,url,app=True): return (f'Inscreves-te na <a href="{url}">{nome}</a>: precisas de ter '+('a app e uma conta, que são obrigatórias' if app else 'uma conta, que é obrigatória')+' para participar. '
                            'É lá também que acompanhas as rondas e os resultados.')
APPS={
 "op":_app("Bandai TCG+","https://www.bandai-tcg-plus.com/"),"digi":_app("Bandai TCG+","https://www.bandai-tcg-plus.com/"),
 "gundam":_app("Bandai TCG+","https://www.bandai-tcg-plus.com/"),
 "cyber":_app("Melee","https://melee.gg/",False),
 "rift":_app("Riftbound Gaming Network","https://playriftbound.com/",False),
 "ygo":"Precisas de ter a app Neuron e um KONAMI ID, que são obrigatórios para participar. Se ainda não tens, não há problema: criamos contigo aqui na loja.",
 "magic":'Precisas de ter a app Magic: The Gathering Companion e uma conta Wizards, que são obrigatórias para participar. Entras no evento com o código que partilhamos no <a href="/">Calendário Weatherlight</a>.',
 "poke":"Precisas de ter um Player ID da Pokémon, que é obrigatório para participar. Se ainda não tens, fazemos contigo aqui na loja. Recomendamos também a app Pokémon Access, para teres os teus dados de jogador sempre à mão.",
}
PAGA=" O pagamento da inscrição é feito no check-in, no nosso balcão, com um de nós."
GRATIS=" Este evento é gratuito: não há nada a pagar, basta fazeres o check-in no nosso balcão."

import unicodedata
def esp_slug(f):
    """Endereço da página de um evento especial: nome do evento sem acentos nem símbolos."""
    t=unicodedata.normalize('NFKD',f['evento']).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',t).strip('-')

# Registo para o extras.py: imagens de partilha (Open Graph) e endereços do sitemap
OG=[]      # (ficheiro html, url, kicker, título, sub, [artes])
URLS=[]
SHELL={}

def proximas(s,S,n=4):
    """Próximas n datas: as desta semana vêm do calendário; as seguintes são previstas pelo horário fixo."""
    import datetime as dt
    hoje=dt.date.today(); isos=[dt.date.fromisoformat(d['iso']) for d in S['dias']]
    ini,fim=(min(isos),max(isos)) if isos else (hoje,hoje)
    ini=ini-dt.timedelta((ini.weekday()-2)%7)   # a semana do calendário começa à quarta
    fim=fim+dt.timedelta((6-fim.weekday())%7)   # a semana do calendário vai até domingo: dias sem eventos (pausas) não são previstos
    reais={d['iso']:(d,e) for d in S['dias'] for e in d['eventos'] if e['jogo']==s['jogo'] and (e['evento'] in s['eventos'] or e.get('modelo')==s['modelo'])}
    FP=os.path.join(AQUI,'futuros.json')
    especiais={f['iso'] for f in (json.load(open(FP)) if os.path.exists(FP) else []) if f['jogo']==s['jogo'] and (f['hora']==s['hora'] or set(f.get('substitui',[]))&set(s['eventos']))}   # "substitui": regulares do mesmo dia que saem (a outra hora)
    ini0=max(hoje,dt.date.fromisoformat(s['desde'])) if s.get('desde') else hoje
    out=[]
    # eventos desta série mudados de dia nesta semana (ex.: sexta passa para quinta)
    for iso in sorted(reais):
        x0=dt.date.fromisoformat(iso)
        if x0>=hoje and x0.weekday()!=DIA_ISO[s['dia']]:
            d,e=reais[iso]; out.append((f"{d['dia']}, {d['data']}",e['hora'],float(e['preco']),e.get('esgotado',False),True))
    x=ini0+dt.timedelta((DIA_ISO[s['dia']]-ini0.weekday())%7)
    lim=x+dt.timedelta(7*12)
    while len(out)<n and x<=lim:
        iso=x.isoformat()
        if iso in reais:
            d,e=reais[iso]; out.append((f"{d['dia']}, {d['data']}",e['hora'],float(e['preco']),e.get('esgotado',False),True))
        elif not (ini<=x<=fim) and iso not in especiais and not s.get('pausa') and not horario.fechado(x):
            out.append((f"{DIA_NOME[x.weekday()]}, {x.day} de {MESES[x.month-1]}",s['hora'],float(s['preco']),False,False))
        x+=dt.timedelta(7)
    return out


# ---- "Todas as semanas": evento recorrente (Google Calendar + .ics com RRULE) para cada evento regular ----
MORADA_S="Weatherlight Games & Collectibles, Rua Frei José Maria Évora, Nº2, 7005-495 Évora"
VTZ="\r\n".join(["BEGIN:VTIMEZONE","TZID:Europe/Lisbon","BEGIN:DAYLIGHT","TZOFFSETFROM:+0000","TZOFFSETTO:+0100","TZNAME:WEST","DTSTART:19700329T010000","RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU","END:DAYLIGHT",
                 "BEGIN:STANDARD","TZOFFSETFROM:+0100","TZOFFSETTO:+0000","TZNAME:WET","DTSTART:19701025T020000","RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU","END:STANDARD","END:VTIMEZONE"])
def sem_evento(s,x):
    """Dia habitual em que o regular não acontece: loja fechada, ou semana publicada sem ele nesse dia."""
    import datetime as dt
    if horario.fechado(x): return True
    S=json.load(open(os.path.join(AQUI,'semana.json'))); isos=[dt.date.fromisoformat(d['iso']) for d in S['dias']]
    seg=min(isos)-dt.timedelta(min(isos).weekday())
    return seg<=x<=seg+dt.timedelta(6) and not any(d['iso']==x.isoformat() and e['jogo']==s['jogo'] and (e['evento'] in s['eventos'] or e.get('modelo')==s['modelo']) for d in S['dias'] for e in d['eventos'])
def semanal(s):
    """Escreve /ics/semanal-<slug>.ics e devolve o HTML dos links (vazio se o evento está em pausa)."""
    import datetime as dt, urllib.parse
    if s.get('pausa'): return ''
    hoje=dt.date.today()
    if s.get('desde'): hoje=max(hoje,dt.date.fromisoformat(s['desde']))
    x=hoje+dt.timedelta((DIA_ISO[s['dia']]-hoje.weekday())%7)
    while sem_evento(s,x): x+=dt.timedelta(7)
    fora=[y for y in (x+dt.timedelta(7*i) for i in range(1,53)) if sem_evento(s,y)]   # dias fechados já conhecidos: saem da série
    h,m=map(int,s['hora'].split(':')); ini=dt.datetime(x.year,x.month,x.day,h,m); fim=ini+dt.timedelta(hours=3)
    f=lambda d:d.strftime('%Y%m%dT%H%M%S'); dia=["MO","TU","WE","TH","FR","SA","SU"][DIA_ISO[s['dia']]]
    rr=f"RRULE:FREQ=WEEKLY;BYDAY={dia}"; tit=f"{s['titulo']} · {s['nome_jogo']} (Weatherlight)"; url=f"{BASE}/{s['slug']}/"
    desc=f"Evento semanal. Em feriados e férias o horário pode mudar: confirma sempre em {BASE}/\nDetalhes: {url}"
    # o link do Google não aceita exceções: se houver dias fechados nas próximas 3 semanas, começa depois deles
    perto=[y for y in fora if y<=x+dt.timedelta(21)]
    ig=ini+(max(perto)-x+dt.timedelta(7) if perto else dt.timedelta()); fg=ig+dt.timedelta(hours=3)
    g='https://calendar.google.com/calendar/render?action=TEMPLATE&'+urllib.parse.urlencode({'text':tit,'dates':f(ig)+'/'+f(fg),'ctz':'Europe/Lisbon','recur':rr,'details':desc,'location':MORADA_S},quote_via=urllib.parse.quote)
    esc=lambda t:t.replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n')
    nome='semanal-'+s['slug'].replace('/','-')+'.ics'
    ics="\r\n".join(["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Weatherlight//Calendario//PT","CALSCALE:GREGORIAN","METHOD:PUBLISH",VTZ,"BEGIN:VEVENT",
        f"UID:{nome[:-4]}@eventos.weatherlightgames.pt",f"DTSTAMP:{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
        f"DTSTART;TZID=Europe/Lisbon:{f(ini)}",f"DTEND;TZID=Europe/Lisbon:{f(fim)}",rr,*[f"EXDATE;TZID=Europe/Lisbon:{f(dt.datetime(y.year,y.month,y.day,h,m))}" for y in fora],f"SUMMARY:{esc(tit)}",f"DESCRIPTION:{esc(desc)}",
        f"LOCATION:{esc(MORADA_S)}",f"URL:{url}","END:VEVENT","END:VCALENDAR",""])
    d=os.path.join(RAIZ,'ics'); os.makedirs(d,exist_ok=True); open(os.path.join(d,nome),'w',newline='').write(ics)
    return f'<span class="cal sem">🔁 Todas as semanas no teu calendário: <a href="{html.escape(g)}">Google</a> · <a href="/ics/{nome}" download>Apple / Outlook</a></span>'
# Eventos sazonais ou únicos: só aparecem em "Outros eventos" enquanto houver uma data futura (depois ficam em "Já fizemos")
SAZONAL=re.compile(r"Christmas|Holiday|Pokéween|Leylines' Eve",re.I)
def ja_passou(k):
    import datetime as dt
    if not SAZONAL.search(k): return False
    FP=os.path.join(AQUI,'futuros.json'); hoje=dt.date.today().isoformat()
    return not any(k in (f.get('modelo'),f['evento']) and f['iso']>=hoje for f in (json.load(open(FP)) if os.path.exists(FP) else []))
DIA_CURTO=["Segunda","Terça","Quarta","Quinta","Sexta","Sábado","Domingo"]
def data_cartao(iso,hora):
    """Data curta para os cartões, para a hora caber sempre: "Terça, 22 dez · 17:00"."""
    import datetime as dt
    x=dt.date.fromisoformat(iso); return f"{DIA_CURTO[x.weekday()]}, {x.day} {MESES[x.month-1][:3]} · {hora}"
BASE_DB=json.load(open(os.path.join(AQUI,'base.json')))
MARCAS=json.load(open(os.path.join(AQUI,'marcas.json')))
# Páginas-pilar no site principal por jogo (ex.: O Universo Gundam na Weatherlight), em universos.json
_UP=os.path.join(AQUI,'universos.json'); UNIVERSOS=json.load(open(_UP)) if os.path.exists(_UP) else {}
ANIME_JOGO={'op':'one-piece'}  # jogos com página no Anime em Évora
def universo_card(g):
    u=UNIVERSOS.get(g)
    return (f'<a class="card" href="{u["url"]}" target="_blank" rel="noopener"><strong>{html.escape(u["titulo"])}</strong><span>{html.escape(u["resumo"])}</span><em>Ver no site ↗</em></a>' if u else '')
def limpar(k): return re.sub(r"\s*\((Semanal|Fim de semana|Magic|One Piece|Digimon|Pokémon|Cyberpunk)\)$","",k)
def preco_db(txt):
    m=re.search(r"Pre[çc]o[^:\n]*:[ \t]*\n?-?[ \t]*([^\n]+)",txt or '')
    if not m: return None
    v=m.group(1).split(' - ')[0].strip().rstrip('.')
    v=re.sub(r'\s*por Jogador$','',v,flags=re.I)
    return 'Gratuito' if v.lower().startswith('free') else v

# Formatos de Magic: explicação curta + regras no site da Wizards
W="https://magic.wizards.com/en/formats/"
FMT_MTG=[
 (r"commander","Commander","No Commander, cada jogador usa um baralho de 100 cartas, todas diferentes (exceto terrenos básicos), liderado por uma criatura lendária, o comandante. Joga-se normalmente em mesas de 4, com 40 de vida.",W+"commander"),
 (r"modern","Modern","O Modern é um formato construído, com baralhos de 60 cartas, onde podes usar cartas das expansões desde a 8.ª Edição (2003) até hoje, exceto as banidas.",W+"modern"),
 (r"standard","Standard","O Standard é um formato construído, com baralhos de 60 cartas, que só usa as expansões mais recentes. As expansões permitidas vão rodando, por isso é o formato que mais muda.",W+"standard"),
 (r"pauper","Pauper","O Pauper é um formato construído, com baralhos de 60 cartas, em que só podes usar cartas que já tenham sido impressas como comuns.",W+"pauper"),
 (r"draft","Booster Draft","No Booster Draft, cada jogador abre boosters à mesa, escolhe uma carta e passa as restantes ao lado, até ter cartas para construir um baralho de 40. Não precisas de trazer baralho.",W+"booster-draft"),
 (r"sealed","Sealed Deck","No Sealed Deck, cada jogador abre os seus boosters e constrói na hora um baralho de 40 cartas só com o que lhe saiu. Não precisas de trazer baralho.",W+"sealed-deck"),
]
def fmt_mtg(fmt):
    """Devolve (texto, html) com a explicação do formato de Magic, ou None."""
    for rx,nome,exp,url in FMT_MTG:
        if fmt and re.search(rx,fmt,re.I):
            t=exp
            return t+" Regras do formato no site da Wizards.", html.escape(t)+f' <a href="{url}">Regras do formato no site da Wizards</a>.'
    return None

def formato(txt):
    m=re.search(r'Formato:[ \t]*(.*)',txt or '')
    if not m: return None
    if m.group(1).strip(): return m.group(1).strip()
    linhas=txt[m.end():].strip('\n').split('\n'); out=[]
    for l in linhas:
        if not l.strip(): break
        out.append(l.strip())
    return ' · '.join(out) or None

def participacao(txt):
    m=re.search(r'(E AINDA!|De participação:|PARTICIPAÇÃO:|GOODIES DE PARTICIPAÇÃO:)\s*\n+((?:- .*\n?)+)',txt or '')
    if not m: return []
    return [re.sub(r'[;.!]+$','',l[2:].strip()) for l in m.group(2).strip().split('\n') if l.startswith('- ')]

def preco_txt(p): return 'Gratuito' if p==0 else f"{p:.2f}".replace('.',',')+' €'

def gerar(tpl, SER, DET, S):
    style=tpl[tpl.index('<style>'):tpl.index('</style>')+8]
    fonts=re.search(r'<link rel="preconnect".*?display=swap">',tpl,re.S).group(0)
    urls=[BASE+'/']
    for s in SER:
        txt=DET.get(s['modelo']); fmt=formato(txt); part=participacao(txt); pr=preco_txt(float(s['preco']))
        quando=f"{PL[s['dia']]} · {s['hora']}"
        # datas desta semana (do calendário)
        datas=[(d,e) for d in S['dias'] for e in d['eventos'] if e['jogo']==s['jogo'] and (e['evento'] in s['eventos'] or e.get('modelo')==s['modelo'])]
        # regular em pausa que volta nesta semana: mostra a data concreta em vez de "em pausa"
        import datetime as _dt
        volta=next(((d,e) for d,e in datas if d['iso']>=_dt.date.today().isoformat()),None) if s.get('pausa') else None
        if volta: quando=f"{volta[0]['dia']}, {volta[0]['data']} · {volta[1]['hora']}"
        nota=(f"Esta semana há {s['titulo']}: {(quando[0].lower()+quando[1:]).replace(' · ',', às ')}. As próximas datas são anunciadas no Calendário Weatherlight." if volta else s.get('nota'))
        sub=[{"@type":"Event","name":f"{s['titulo']} - {s['nome_jogo']}","startDate":f"{d['iso']}T{e['hora']}:00{d['fuso']}",
              "location":ADDR,"eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","eventStatus":"https://schema.org/EventScheduled",
              "offers":{"@type":"Offer","price":f"{float(e['preco']):.2f}","priceCurrency":"EUR",
                        "availability":"https://schema.org/"+("SoldOut" if e.get('esgotado') else "InStock")}} for d,e in datas]
        desc=f"{s['titulo']} de {s['nome_jogo']} em Évora: {PL[s['dia']].lower()} às {s['hora']} na Weatherlight. {pr}."+(f" Formato: {fmt}." if fmt else "")
        DIAS_CURTO={"Monday":"Segundas","Tuesday":"Terças","Wednesday":"Quartas","Thursday":"Quintas","Friday":"Sextas","Saturday":"Sábados","Sunday":"Domingos"}
        h=s['hora'].replace(':00','h') if s['hora'].endswith(':00') else s['hora'].replace(':','h')
        jg={"Magic: The Gathering":"Magic (MTG)","Riftbound: League of Legends TCG":"Riftbound"}.get(s['nome_jogo'],s['nome_jogo'])
        titulo_g=(f"{s['titulo']} de {jg} em Évora · "+(quando+f" · {pr}" if volta else "Em pausa" if s.get('pausa') else f"{DIAS_CURTO[s['dia']]} às {h} · {pr}"))
        desc_g=((f"Joga {s['titulo']} de {mtg(s['nome_jogo'])} na Weatherlight, em Évora (Alentejo): {(quando[0].lower()+quando[1:]).replace(' · ',', às ')}, {pr}" if volta else f"{s['titulo']} de {mtg(s['nome_jogo'])} na Weatherlight, em Évora (Alentejo), está em pausa" if s.get('pausa') else f"Joga {s['titulo']} de {mtg(s['nome_jogo'])} na Weatherlight, em Évora (Alentejo): {PL[s['dia']].lower()} às {s['hora']}, {pr.lower() if pr=='Gratuito' else pr}")
                +"."+(f" Formato: {fmt}." if fmt else "")+" Vê as próximas datas, os prémios e como te inscreves.")
        ld={"@context":"https://schema.org","@type":"EventSeries","name":f"{s['titulo']} - {mtg(s['nome_jogo'])} em Évora","description":desc,
            "url":f"{BASE}/{s['slug']}/","location":ADDR,"organizer":ORG,
            "eventSchedule":{"@type":"Schedule","repeatFrequency":"P1W","byDay":f"https://schema.org/{s['dia']}","startTime":s['hora'],"scheduleTimezone":"Europe/Lisbon"},
            **({"image":f"{BASE}/img/{s['arte']}-g.jpg"} if s.get('arte') else {}), **({"subEvent":sub} if sub else {})}
        art_='o' if s['titulo'].split()[0] in ('Modern','Duelist','Pilot') else 'a'
        if float(s['preco'])==0:
            custo=f"A {s['titulo']} é gratuita!"+(" "+re.sub(r"\s+"," ",re.search(r"Prémios:\s*\n(.+)",txt).group(1)).strip() if txt and re.search(r"Prémios:\s*\n(.+)",txt) else "")
        else:
            custo=f"A inscrição custa {pr}."+(" Além dos prémios, todos os participantes levam para casa: "+"; ".join(part)+"." if part else "")
        quando_html=(f"{quando.replace(' · ',', às ') if volta else PL[s['dia']]+' às '+s['hora']}, aqui na <a href=\"{MAPS}\">Weatherlight</a>, em Évora. "
                     "Em semanas de feriados ou férias o horário pode mudar: confirma sempre no <a href=\"/\">Calendário Weatherlight</a>.")
        perg=[("Quando e onde é?", re.sub(r"<[^>]+>","",quando_html), quando_html)]
        if fmt:
            fx=fmt_mtg(fmt) if s['jogo']=='magic' else None
            perg.append(("Que formato se joga?", fmt+". "+(fx[0]+" " if fx else "")+"Se algum termo for novo para ti, o Glossário explica tudo.",
                         html.escape(fmt)+". "+(fx[1]+" " if fx else "")+f"Se algum termo for novo para ti, o <a href=\"{GL}\">Glossário</a> explica tudo."))
        if s['jogo'] in APPS:
            ah=APPS[s['jogo']]+(GRATIS if float(s['preco'])==0 else PAGA); perg.append(("Como me posso inscrever?", re.sub(r"<[^>]+>","",ah), ah))
        perg+=[(q,a,html.escape(a)) for q,a in (CENTRAL[k] for k in s.get('faq',[]) if k in CENTRAL)]
        perg+=[(q['pergunta'],q['resposta'],html.escape(q['resposta'])) for q in s.get('perguntas',[])]
        perg.append(("Como sei quando há eventos?","Anunciamos todos os eventos no nosso Instagram e no Calendário Weatherlight, atualizado todas as semanas. Segue-nos para não perderes nenhum.",
                     'Anunciamos todos os eventos no nosso <a href="https://www.instagram.com/weatherlightgames/">Instagram</a> e no <a href="/">Calendário Weatherlight</a>, atualizado todas as semanas. Segue-nos para não perderes nenhum.'))
        faq={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a,_ in perg]}
        pd=proximas(s,S)
        prox='' if pd else '<p class="m">Sem datas marcadas de momento.</p>'
        prox+='<ul class="dates">'+''.join(f'<li><span>{l}</span><span>{h} · {preco_txt(p)}{" · Esgotado" if esg else ""}{"" if conf else " · previsto"}</span></li>' for l,h,p,esg,conf in pd)+'</ul>'
        prox+='<p class="m small">As datas marcadas como previstas seguem o horário habitual. Férias e feriados são anunciados no <a href="/">Calendário Weatherlight</a>.</p>'
        outros=[o for o in SER if o['jogo']==s['jogo'] and o is not s]
        rel=''.join(f'<a class="card" href="/{o["slug"]}/"><strong>{html.escape(o["titulo"])}</strong><span>{PL[o["dia"]]} · {o["hora"]} · {preco_txt(float(o["preco"]))}</span><em>Ver página →</em></a>' for o in outros)
        cobertos={re.sub(r"\s*\(.*\)$","",n) for o in SER if o['jogo']==s['jogo'] for n in o['eventos']+[o['modelo']]}
        for k in BASE_DB.get(s['jogo'],[]):
            if ja_passou(k): continue
            nome=limpar(k)
            if k in [o['modelo'] for o in SER] or re.sub(r"\s*\(.*\)$","",k) in cobertos: continue
            t2=DET.get(k)
            if not t2: continue
            info=" · ".join(x for x in [formato(t2), preco_db(t2)] if x)
            rel+=(f'<details class="card ot"><summary><strong>{html.escape(nome)}</strong><span>{html.escape(info)}</span><em>Ver detalhes</em></summary>'
                  f'<p class="pre">{html.escape(t2)}</p>'+(f'<p class="m fx">{fmt_mtg(formato(t2))[1]}</p>' if s['jogo']=='magic' and fmt_mtg(formato(t2)) else '')+f'<p class="m small">Datas anunciadas no <a href="/">Calendário Weatherlight</a> e no nosso Instagram.</p></details>')
        rel+=universo_card(s['jogo'])
        rel+='<a class="card" href="/"><strong>Calendário Weatherlight</strong><span>Todos os eventos desta semana</span><em>Ver calendário →</em></a>'
        img=f'<img src="/img/{s["arte"]}-g.jpg" alt="" width="180" height="240">' if s.get('arte') else ''
        page=f'''<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(titulo_g)} | Weatherlight</title>
<meta name="description" content="{html.escape(desc_g)}">
<link rel="canonical" href="{BASE}/{s['slug']}/">
{fonts}
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq,ensure_ascii=False)}</script>
{style}
<style>:root{{--ans:#4a7c88}}@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--ans:#9fc9d3}}}}:root[data-theme="dark"]{{--ans:#9fc9d3}}
*,*::before,*::after{{box-sizing:border-box}}body{{margin:0}}img{{max-width:100%}}
.crumbs{{font-size:.85rem;color:var(--hd-soft)}}.crumbs a{{color:var(--hd-ink)}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));gap:.6rem;margin:0;padding:0;list-style:none}}
.facts li{{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:.7rem .9rem;display:grid;gap:.1rem;min-width:0}}
.facts small{{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}}.facts strong{{font-weight:500}}
.intro{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1.5rem;align-items:start}}
.intro img{{width:180px;border-radius:8px;aspect-ratio:3/4;object-fit:cover}}
.box{{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:1.1rem 1.25rem;min-width:0}}
.box h2,.sec h2{{font:500 1.15rem/1.2 var(--display);text-transform:uppercase;letter-spacing:.04em;margin:0 0 .6rem}}
.pre{{white-space:pre-line;margin:0}}.m{{margin:0}}.fx{{margin-top:.9rem;font-size:.94rem;color:var(--ans)}}.fx a{{color:inherit}}.small{{font-size:.88rem;color:var(--muted);margin-top:1.1rem}}.nota{{margin:0;color:var(--muted)}}
.dates{{list-style:none;margin:0;padding:0;display:grid;gap:.4rem}}
.dates li{{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;border-top:1px dashed var(--line);padding-top:.4rem}}.dates li:first-child{{border-top:0;padding-top:0}}
.faq dl{{margin:0}}.faq dt{{font-weight:500;margin-top:.7rem}}.faq dt:first-child{{margin-top:0}}.faq dd{{margin:.2rem 0 0;color:var(--ans);font-size:.94rem;line-height:1.55}}.faq dd a{{color:inherit}}
.rel{{display:grid;grid-template-columns:repeat(auto-fit,minmax(13rem,1fr));gap:.6rem}}
.rel{{align-items:start}}.card{{display:grid;gap:.15rem;text-decoration:none;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:.75rem .9rem}}.card em{{font-style:normal;font-size:.88rem;color:var(--link);margin-top:.2rem}}.ot summary{{display:grid;gap:.15rem;cursor:pointer;list-style:none}}.ot summary::-webkit-details-marker{{display:none}}.ot[open]{{grid-column:1/-1}}.ot[open] em{{display:none}}.ot .pre{{margin-top:.7rem;font-size:.97rem}}
.card:hover{{border-color:var(--sea-2)}}.card strong{{font-weight:500}}.card span{{font-size:.9rem;color:var(--muted)}}
main a:not(.card),footer a{{color:var(--link)}}
.semcal{{margin:0;font-size:.95rem;color:var(--muted)}}.semcal a{{color:var(--link)}}
@media (max-width:560px){{.intro{{grid-template-columns:1fr}}.intro img{{width:150px}}}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <span class="crumbs"><a href="/">Calendário Weatherlight</a> › <a href="/{s['slug'].split('/')[0]}/">{html.escape(s['nome_jogo'])}</a></span>
    <h1>{html.escape(s['titulo'])} <em>em Évora</em></h1>
    <p class="sub">{html.escape(s['nome_jogo'])} na Weatherlight · {quando}</p>
  </div>
</header>
<main>
  <div class="wrap">
    <ul class="facts">
      <li><small>Quando</small><strong>{quando}</strong></li>
      <li><small>Preço</small><strong>{pr}</strong></li>
      {f'<li><small>Formato</small><strong>{html.escape(fmt)}</strong></li>' if fmt else ''}
      <li><small>Onde</small><strong><a href="{MAPS}">Weatherlight, Évora</a></strong></li>
    </ul>
    {f'<p class="semcal">{semanal(s)}</p>' if not s.get('pausa') else ''}
    {f'<p class="nota">{html.escape(nota)}</p>' if nota else ''}
    <section class="intro"><div class="box"><h2>Como funciona</h2><p class="pre">{html.escape(txt or "Detalhes em breve! Entretanto, acompanha o nosso Discord.")}</p></div>{img}</section>
    <section class="box"><h2>Próximas datas</h2>{prox}</section>
    <section class="box faq"><h2>Perguntas frequentes</h2><dl>{''.join(f'<dt>{html.escape(q)}</dt><dd>{ah}</dd>' for q,a,ah in perg)}</dl>
      <p class="m" style="margin-top:.9rem">Estas e outras respostas estão na <a href="{CA}">Central de Ajuda</a>. Vê também o <a href="{GL}">Glossário</a>, ou junta-te à nossa comunidade no <a href="{DISCORD}">Discord</a>.</p></section>
    <section class="sec"><h2>Outros eventos de {html.escape(s["nome_jogo"])}</h2><div class="rel">{rel}</div></section>
  </div>
</main>
<footer><div class="wrap"><p class="close">Se nenhum dos eventos é o que procuras, temos uma <a href="{MAPS}">loja inteira ao teu dispor</a> — vem visitar-nos ☁️</p></div></footer>
</body>
</html>
'''
        page=re.sub(r'<a href="(https?://[^"]+)"(?![^>]*target=)',r'<a href="\1" target="_blank" rel="noopener"',page)
        pasta=os.path.join(RAIZ,s['slug']); os.makedirs(pasta,exist_ok=True)
        open(os.path.join(pasta,'index.html'),'w').write(page)
        urls.append(f"{BASE}/{s['slug']}/")
        OG.append((os.path.join(pasta,'index.html'),f"{BASE}/{s['slug']}/",s['nome_jogo'],s['titulo'],quando+' · '+pr,[s['arte']] if s.get('arte') else []))
    SHELL.update(style=style,fonts=fonts,css2=re.findall(r'<style>.*?</style>',page,re.S)[-1])
    urls+=gerar_jogos(SER,DET,S,style,fonts,re.findall(r'<style>.*?</style>',page,re.S)[-1])
    URLS[:]=urls
    open(os.path.join(RAIZ,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
        ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
    open(os.path.join(RAIZ,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\nDisallow: /ics/\n\nSitemap: {BASE}/sitemap.xml\n')
    return len(SER)


# ---------- Página de cada jogo: /<jogo>/ (destino dos links das páginas de marca da loja) ----------
PASTA={"magic":"magic","poke":"pokemon","op":"one-piece","ygo":"yu-gi-oh","rift":"riftbound","digi":"digimon",
       "gundam":"gundam","assemble":"gundam-assemble","champ":"pokemon-champions","cyber":"cyberpunk","lorcana":"lorcana","swu":"star-wars","ttrpg":"ttrpg"}
# ---------------- produtos do site das novidades ----------------
NOVIDADES = "https://novidades.weatherlightgames.pt"


def novidades_html(q, titulo=None, maximo=8, lingua="pt", variado=False):
    """variado=True: mistura as categorias (o mais recente de cada uma primeiro), para a página em inglês."""
    """Caixa com os produtos relacionados que chegaram à loja (lidos do site das novidades no browser).
    q: termos separados por | (ex. "OP18|DP-13"). A caixa fica escondida se não houver produtos."""
    if not q: return ""
    titulo = titulo or "Produtos que chegaram à loja"
    js = ("(async()=>{const s=document.currentScript.previousElementSibling,g=s.querySelector('.nvd-g');"
          "try{const d=await fetch('" + NOVIDADES + "/dados.json').then(r=>r.json());const rx=new RegExp(s.dataset.q,'i');"
          "let l=d.filter(p=>rx.test(p.nome)&&p.tipo!=='Bilhetes');"
          + ("const gr={};l.forEach(p=>(gr[p.tipo||'']=gr[p.tipo||'']||[]).push(p));const ks=Object.keys(gr),v=[];"
             "for(let i=0;v.length<" + str(maximo) + "&&ks.some(k=>gr[k][i]);i++)ks.forEach(k=>{if(gr[k][i]&&v.length<" + str(maximo) + ")v.push(gr[k][i])});l=v;" if variado else "") +
          "l=l.slice(0," + str(maximo) + ");if(!l.length)return;"
          "const e=t=>String(t??'').replace(/[&<>\"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c]));"
          "const sq=u=>u.replace(/\\/media\\/images\\/(thumb\\/|square\\/)?/,'/media/images/square/');"
          + ("const pr=v=>v==null?'':'€'+Number(v).toFixed(2);" if lingua == "en" else "const pr=v=>v==null?'':Number(v).toFixed(2).replace('.',',')+' €';") +
          "const ut=u=>u+(u.includes('?')?'&':'?')+'utm_source=eventos&utm_medium=site&utm_campaign=novidades';"
          "g.innerHTML=l.map(p=>{const im=(p.imagens&&p.imagens[0])||p.imagem;return '<a class=\"nvd-c\" href=\"'+e(ut(p.url))+'\" target=\"_blank\" rel=\"noopener\">'"
          "+(im?'<span class=\"nvd-i\"><img src=\"'+e(sq(im))+'\" alt=\"\" loading=\"lazy\"></span>':'')+'<strong>'+e(p.nome)+'</strong><span class=\"price\">'+pr(p.preco)+'</span></a>'}).join('');"
          "s.hidden=false}catch(x){}})();")
    css = ("<style>.nvd{margin-top:1.2rem}.nvd-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:.7rem;margin:.6rem 0}"
           ".nvd-c{display:flex;flex-direction:column;gap:.3rem;text-decoration:none;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:.6rem}"
           ".nvd-c:hover{border-color:var(--sea-2)}.nvd-i{display:block;aspect-ratio:1;background:#fff;border-radius:6px;overflow:hidden}"
           ".nvd-i img{width:100%;height:100%;object-fit:contain;transform:scale(1.25)}.nvd-c strong{font-weight:500;font-size:.9rem;line-height:1.3}"
           ".nvd-c .price{color:var(--ouro);margin-top:auto}</style>")
    return (f'<section class="box nvd" data-q="{html.escape(q)}" hidden><h2>{html.escape(titulo)}</h2>{css}<div class="nvd-g"></div>'
            + (f'<p class="m small">See everything that arrived in <a href="{NOVIDADES}/en/" target="_blank" rel="noopener">Weatherlight New Arrivals</a>, or browse the <a href="https://www.weatherlightgames.pt/" target="_blank" rel="noopener">online store</a> (in Portuguese).</p></section>' if lingua == "en" else
               f'<p class="m small">Vê tudo o que chegou nas <a href="{NOVIDADES}/" target="_blank" rel="noopener">Novidades Weatherlight</a>.</p></section>')
            + f'<script>{js}</script>')


# Termos de cada jogo para a caixa de produtos nas páginas dos jogos
NOV_JOGO = {"magic": "Magic", "poke": "Pok[eé]mon (TCG|Trading|Card|Booster|Elite|ETB|Scarlet|Mega)", "op": "One Piece Card Game", "ygo": "Yu-?Gi-?Oh",
            "rift": "Riftbound", "digi": "Digimon", "gundam": "Gundam Card Game", "assemble": "Gundam Assemble", "cyber": "Cyberpunk", "ttrpg": "TTRPG"}


def gerar_jogos(SER,DET,S,style,fonts,css2):
    import datetime as dt
    FP=os.path.join(AQUI,'futuros.json'); FUT=json.load(open(FP)) if os.path.exists(FP) else []
    hoje=dt.date.today().isoformat(); ult=max(d['iso'] for d in S['dias'])
    jogos={}
    for s in SER: jogos.setdefault(s['jogo'],s['nome_jogo'])
    for e in [e for d in S['dias'] for e in d['eventos']]+FUT: jogos.setdefault(e['jogo'],e['nome_jogo'])
    urls=[]
    for g,nome in jogos.items():
        pasta=PASTA.get(g,g)
        regs=sorted([s for s in SER if s['jogo']==g],key=lambda s:(DIA_ISO[s['dia']],s['hora']))
        def slug_de(e):
            for s in regs:
                if e['evento'] in s['eventos'] or e.get('modelo')==s['modelo']: return s['slug']
        def cartao(arte,topo,titulo,linha,href=None,cta=None):
            im=f'<img src="/img/{arte}-v.jpg" alt="" width="90" height="120" loading="lazy">' if arte else '<span class="ph"></span>'
            corpo=(f'{im}<div><small>{topo}</small><strong>{html.escape(titulo)}</strong><span>{linha}</span>'
                   +(f'<em>{cta}</em>' if cta else '')+'</div>')
            return f'<a class="card ec" href="{href}">{corpo}</a>' if href else f'<div class="card ec">{corpo}</div>'
        rc=''.join(cartao(s.get('arte'),(PL[s['dia']]+' · '+s['hora']) if not s.get('pausa') else ('Esta semana' if any(slug_de(e)==s['slug'] and e['jogo']==g for d in S['dias'] for e in d['eventos']) else 'Em pausa'),s['titulo'],preco_txt(float(s['preco'])),f'/{s["slug"]}/','Ver página →') for s in regs)
        sem=''
        for d in S['dias']:
            for e in d['eventos']:
                if e['jogo']!=g or d['iso']<hoje: continue
                sl=slug_de(e)
                sem+=cartao(e.get('arte'),data_cartao(d['iso'],e['hora']),e['evento'],preco_txt(float(e['preco']))+(' · Esgotado' if e.get('esgotado') else ''),
                            f'/{sl}/' if sl else '/', 'Ver página →' if sl else 'Ver no calendário →')
        esp=''
        for f in sorted(FUT,key=lambda x:(x['iso'],x['hora'])):
            if f['jogo']!=g or f['iso']<=ult or f['iso']<hoje: continue
            x=dt.date.fromisoformat(f['iso'])
            esp+=cartao(f.get('arte'),data_cartao(f['iso'],f['hora']),f['evento'],preco_txt(float(f['preco'])),f'/{pasta}/{esp_slug(f)}/','Ver página →')
        cobertos={re.sub(r"\s*\(.*\)$","",n) for o in regs for n in o['eventos']+[o['modelo']]}
        outros=''
        for k in BASE_DB.get(g,[]):
            if ja_passou(k): continue
            if k in [o['modelo'] for o in regs] or re.sub(r"\s*\(.*\)$","",k) in cobertos or not DET.get(k): continue
            t2=DET[k]; info=" · ".join(x for x in [formato(t2), preco_db(t2)] if x)
            outros+=(f'<details class="card ot"><summary><strong>{html.escape(limpar(k))}</strong><span>{html.escape(info)}</span><em>Ver detalhes</em></summary>'
                     f'<p class="pre">{html.escape(t2)}</p>'+(f'<p class="m fx">{fmt_mtg(formato(t2))[1]}</p>' if g=='magic' and fmt_mtg(formato(t2)) else '')+'</details>')
        marca=MARCAS.get(nome)
        desc=(f"Eventos e torneios de {mtg(nome)} em Évora, no Alentejo, na Weatherlight"+(": "+", ".join(f"{s['titulo']} ({PL[s['dia']].lower()} às {s['hora']})" for s in regs) if regs else "")
              +". Não percas os próximos eventos especiais, como Prereleases e torneios.")
        bc={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"Calendário Weatherlight","item":BASE+"/"},
            {"@type":"ListItem","position":2,"name":f"Eventos de {nome}","item":f"{BASE}/{pasta}/"}]}
        sec=lambda t,c,extra='':f'<section class="sec"><h2>{t}</h2><div class="rel">{c}</div>{extra}</section>' if c else ''
        page=f"""<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Eventos e torneios de {html.escape(mtg(nome))} em Évora | Weatherlight</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{BASE}/{pasta}/">
{fonts}
<script type="application/ld+json">{json.dumps(bc,ensure_ascii=False)}</script>
{style}
{css2}
<style>
.ec{{grid-template-columns:72px minmax(0,1fr);align-items:start;gap:.9rem}}.ec img,.ec .ph{{width:72px;aspect-ratio:3/4;height:auto;border-radius:5px;object-fit:cover;background:var(--foam);display:block}}
.ec div{{display:grid;gap:.15rem;min-width:0}}.rel:has(.ec){{align-items:stretch}}.ec{{height:100%;min-height:140px}}.ec strong{{font-size:.98rem;line-height:1.3;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}.ec .chip,.ec span{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}}.ec small{{font-size:.74rem;line-height:1.35;letter-spacing:.02em;text-transform:uppercase;color:var(--muted)}}
.hd-cta{{display:inline-block;justify-self:start;width:max-content;max-width:100%;margin-top:.9rem;font-size:.95rem;color:var(--hd-ink);border:1px solid currentColor;border-radius:999px;padding:.3rem .9rem;text-decoration:none}}.hd-cta:hover{{background:rgba(255,255,255,.35)}}
.subcal{{margin:.8rem 0 0;font-size:.92rem;color:var(--hd-soft)}}.subcal a{{color:var(--hd-ink)}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <span class="crumbs"><a href="/">Calendário Weatherlight</a> › {html.escape(nome)}</span>
    <h1>Eventos de {html.escape(nome)} <em>em Évora</em></h1>
    <p class="sub">Não percas estes eventos na Weatherlight, no Alentejo</p>
    {f'<a class="hd-cta" href="{marca}">Produtos de {html.escape(nome)} na loja ↗</a>' if marca else ''}{f'<a class="hd-cta" href="{UNIVERSOS[g]["url"]}">🤖 {html.escape(UNIVERSOS[g]["titulo"])} ↗</a>' if g in UNIVERSOS else ''}{f'<a class="hd-cta" href="https://anime.weatherlightgames.pt/{ANIME_JOGO[g]}/">🌸 Figuras e produtos do anime ↗</a>' if g in ANIME_JOGO else ''}
    <p class="subcal" id="subscrever">📅 Subscreve os eventos de {html.escape(nome)}: <a href="https://calendar.google.com/calendar/render?cid=webcal%3A%2F%2Feventos.weatherlightgames.pt%2F{pasta}%2Fcalendario.ics">Google</a> · <a href="webcal://eventos.weatherlightgames.pt/{pasta}/calendario.ics">Apple / Outlook</a></p>
  </div>
</header>
<main>
  <div class="wrap">
    {sec("Eventos regulares",rc)}
    {sec("Esta semana",sem)}
    {sec("Eventos que não podes perder",esp,'<p class="m small">Detalhes, inscrições e calendário no <a href="/">Calendário Weatherlight</a>.</p>')}
    {sec(f"Outros eventos de {html.escape(nome)}",outros,'<p class="m small">Datas anunciadas no <a href="/">Calendário Weatherlight</a> e no nosso Instagram.</p>')}
    {novidades_html(NOV_JOGO.get(g), f"Produtos de {nome} que chegaram à loja", 5)}
  </div>
</main>
<footer><div class="wrap"><p class="close">Tens dúvidas? Vê a <a href="/primeira-vez/">página para quem vem pela primeira vez</a>, a <a href="{CA}">Central de Ajuda</a> ou junta-te à nossa comunidade no <a href="{DISCORD}">Discord</a>!</p></div></footer>
</body>
</html>
"""
        page=re.sub(r'<a (class="[^"]*" )?href="(https?://[^"]+)"(?![^>]*target=)',r'<a \1href="\2" target="_blank" rel="noopener"',page)
        os.makedirs(os.path.join(RAIZ,pasta),exist_ok=True)
        open(os.path.join(RAIZ,pasta,'index.html'),'w').write(page); urls.append(f"{BASE}/{pasta}/")
        artes=[x.get('arte') for x in regs]+[e.get('arte') for d in S['dias'] for e in d['eventos'] if e['jogo']==g]+[f.get('arte') for f in FUT if f['jogo']==g]
        artes=[x for i,x in enumerate(artes) if x and x not in artes[:i]][:3]
        OG.append((os.path.join(RAIZ,pasta,'index.html'),f"{BASE}/{pasta}/","Eventos em Évora",nome,"Não percas estes eventos na Weatherlight",artes))
    return urls

# Lista visual de Leaders permitidas (futuros.json "lideres": [[código, nome, "Cor/Cor"], ...])
CORES_OP={'Red':('#c8372d','Vermelho'),'Green':('#2f8f4e','Verde'),'Blue':('#2c6fb7','Azul'),
          'Purple':('#7d4ea8','Roxo'),'Black':('#2b2b2b','Preto'),'Yellow':('#e0b52a','Amarelo')}
def lideres_html(L,fonte=None):
    if not L: return ''
    out=[]
    for cod,nome,cor in L:
        cs=[CORES_OP[c] for c in cor.split('/')]
        if len(cs)==1: bg=cs[0][0]
        else:
            n=len(cs); bg='linear-gradient('+','.join(f'{c[0]} {i*100//n}% {(i+1)*100//n}%' for i,c in enumerate(cs))+')'
        out.append(f'<li><i style="background:{bg}"></i><strong>{html.escape(nome)}</strong><small>{html.escape(cod)}<span class="cn"> · {"/".join(c[1] for c in cs)}</span></small></li>')
    return '<ul class="lids">'+''.join(out)+'</ul>'+(f'<a class="lidf" href="{html.escape(fonte)}">Ver o evento e a lista no site oficial da Bandai ↗</a>' if fonte else '')
