"""Gera ../index.html (Calendário Weatherlight) a partir de semana.json, details.json e tpl.html.
Uso: python3 build.py   (a partir da pasta gerador/)"""
import json, html, re, os
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI)
S=json.load(open(os.path.join(AQUI,'semana.json')))
DET=json.load(open(os.path.join(AQUI,'details.json')))
SER=json.load(open(os.path.join(AQUI,'series.json')))
# Página da marca de cada jogo no site principal (nome do jogo → URL)
MARCAS=json.load(open(os.path.join(AQUI,'marcas.json')))
import sys; sys.path.insert(0,AQUI)
from series import PASTA, UNIVERSOS
def chip(g,nome):
    u=MARCAS.get(nome)
    return (f'<a class="chip c-{g}" href="{u}" target="_blank" rel="noopener" title="{html.escape(nome)} na loja Weatherlight">{html.escape(nome)}</a>' if u
            else f'<span class="chip c-{g}">{html.escape(nome)}</span>')
# links/códigos que chegaram antes da semana ser publicada: {"AAAA-MM-DD": {"Evento": {"inscricao": …, "companion": …}}}
PEND=json.load(open(os.path.join(AQUI,'pendentes.json'))) if os.path.exists(os.path.join(AQUI,'pendentes.json')) else {}
for _d in S['dias']:
    for _e in _d['eventos']:
        for _k,_v in PEND.get(_d['iso'],{}).get(_e['evento'],{}).items(): _e.setdefault(_k,_v)
def serie_de(e):
    for s in SER:
        if s['jogo']==e['jogo'] and (e['evento'] in s['eventos'] or e.get('modelo')==s['modelo']): return s
    return None
BASE='https://eventos.weatherlightgames.pt/'
DISCORD='https://discord.gg/HTCZeJZuVk'
ADDR={"@type":"Place","name":"Weatherlight Games & Collectibles","address":{"@type":"PostalAddress","streetAddress":"Rua Frei José Maria Évora, Nº2","postalCode":"7005-495","addressLocality":"Évora","addressCountry":"PT"}}
ORG={"@type":"Organization","name":"Weatherlight Games & Collectibles","url":"https://www.weatherlightgames.pt",
     "sameAs":["https://www.instagram.com/weatherlightgames/","https://www.facebook.com/weatherlightgames","https://www.tiktok.com/@weatherlightcollectibles",DISCORD]}
LOGOS={"magic":(476,160),"poke":(313,160),"op":(520,134),"ygo":(432,160),"rift":(364,160),"digi":(520,138),"gundam":(348,160),"assemble":(520,160),"champ":(310,160),"cyber":(520,141),"ttrpg":(432,160),"daggerheart":(668,160)}
def logo(g,alt='',f=None):
    f=f or g; w,h=LOGOS[f]; return f'<img src="/img/logos/{f}.webp" alt="{html.escape(alt)}" width="{w}" height="{h}" loading="lazy">'
JOGOS={"magic":"Magic","poke":"Pokémon","op":"One Piece","ygo":"Yu-Gi-Oh!","rift":"Riftbound","digi":"Digimon","gundam":"Gundam","assemble":"Gundam Assemble","champ":"Pokémon Champions","cyber":"Cyberpunk","lorcana":"Lorcana","swu":"Star Wars","ttrpg":"TTRPG"}

def modelo(e):
    """Texto de detalhes: 'modelo' explícito, senão o nome do evento, senão um título único 'Evento (…)'."""
    if e.get('texto'): return e['texto']
    for k in [e.get('modelo'), e['evento']]:
        if k and k in DET: return DET[k]
    c=[k for k in DET if k.startswith(e['evento']+' (')]
    return DET[c[0]] if len(c)==1 else None

def det(txt,s=None,cal='',lid=''):
    """Devolve (botão, painel). O painel abre por baixo da fila de botões (CSS :has)."""
    if txt:
        return ('<details class="det d1"><summary>Ver detalhes</summary></details>',
                '<div class="txt p1">'+html.escape(txt)+lid+
                '<span class="more">Algum termo que não conheces? Vê o <a href="https://www.weatherlightgames.pt/page/glossario">Glossário</a> '
                'ou a <a href="https://www.weatherlightgames.pt/page/central-de-ajuda-weatherlight">Central de Ajuda</a>.</span>'+
                '<span class="lks">'+(f'<a class="pg" href="/{s["slug"]}/">Página do evento →</a>' if s else '')+cal+'</span></div>')
    return (f'<p class="det none">Detalhes em breve! Entretanto, acompanha o nosso <a href="{DISCORD}">Discord</a>.</p>','')

# Inscrição: link da aplicação do torneio (semana.json "inscricao") e código Companion do Magic ("companion")
PLAT=[("bandai-tabletop-games","Bandai Tabletop Games"),("melee.gg","Melee"),("bandai-tcg-plus","Bandai TCG+"),("playriftbound","Riftbound Gaming Network"),("riftbound","Riftbound Gaming Network"),
      ("neuron","Neuron"),("konami","Neuron"),("companion.wizards","Companion"),("eventlink","EventLink"),
      ("limitlesstcg","Limitless"),("pokemon","Pokémon"),("digimoncard","Bandai TCG+")]
def plataforma(u):
    for k,v in PLAT:
        if k in u: return v
    return None
def inscricao(e):
    h=""
    u=e.get('inscricao')
    if u and not e.get('esgotado'):
        pl=plataforma(u)
        if 'weatherlightgames.pt' in u:
            h+=(f'<a class="insc" href="{html.escape(u)}" target="_blank" rel="noopener" title="Comprar bilhete na loja online">Comprar bilhete · Loja online<span aria-hidden="true">↗</span></a>'); u=None
        if u: h+=(f'<a class="insc" href="{html.escape(u)}" target="_blank" rel="noopener"'
            f'{f" title=\"Inscreve-te na {pl}\"" if pl else ""}>Inscreve-te{f" · {pl}" if pl else ""}<span aria-hidden="true">↗</span></a>')
    r=e.get('reserva')
    if r and not e.get('esgotado'):
        h+=(f'<a class="insc res" href="https://tally.so/r/{r}" data-tally-open="{r}" data-tally-layout="modal" data-tally-width="520" '
            f'data-tally-emoji-text="⛵️" data-tally-emoji-animation="wave">Reservar vaga</a>')
    pn=""
    c=e.get('companion')
    if c and not e.get('esgotado'):
        h+='<details class="det d2"><summary>Código Companion</summary></details>'
        pn=('<div class="txt p2 cmp">'f'<span class="cl"><span class="code">{html.escape(c)}</span><button type="button" class="cp" data-code="{html.escape(c)}">Copiar</button></span>'
            'Na app <strong>Magic: The Gathering Companion</strong>, toca em <em>Enter Event Code</em> e cola o código.</div>')
    return h,pn

# Adicionar ao calendário: link Google Calendar + ficheiro .ics (Apple/Outlook) em /ics/
from datetime import datetime, timedelta, timezone
import urllib.parse, shutil
ICS=os.path.join(RAIZ,'ics'); shutil.rmtree(ICS,ignore_errors=True); os.makedirs(ICS)
MORADA="Weatherlight Games & Collectibles, Rua Frei José Maria Évora, Nº2, 7005-495 Évora"
FEED={}  # nome do ficheiro -> (jogo, VEVENT) para os calendários para subscrever
def calendario(d,e,s,url=None):
    h,m=map(int,e['hora'].split(':')); sg=-1 if d['fuso'].startswith('-') else 1
    off=timedelta(hours=int(d['fuso'][1:3]),minutes=int(d['fuso'][4:6]))*sg
    ini=datetime(*map(int,d['iso'].split('-')),h,m,tzinfo=timezone(off)).astimezone(timezone.utc); fim=ini+timedelta(hours=3)
    f=lambda x:x.strftime('%Y%m%dT%H%M%SZ')
    tit=f"{e['evento']} · {e['nome_jogo']} (Weatherlight)"
    desc=[]
    if e.get('inscricao'): desc.append("Inscrição: "+e['inscricao'])
    if e.get('companion'): desc.append("Código Companion: "+e['companion'])
    url=url or BASE+(s['slug']+'/' if s else '')
    desc.append("Detalhes: "+url)
    g=('https://calendar.google.com/calendar/render?action=TEMPLATE&'+urllib.parse.urlencode(
        {'text':tit,'dates':f(ini)+'/'+f(fim),'details':"\n".join(desc),'location':MORADA},quote_via=urllib.parse.quote))
    nome=re.sub(r'[^a-z0-9]+','-',(d['iso']+'-'+e['jogo']+'-'+e['evento']).lower()).strip('-')+'.ics'
    esc=lambda x:x.replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n')
    ics="\r\n".join(["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Weatherlight//Calendario//PT","CALSCALE:GREGORIAN","METHOD:PUBLISH",
        "BEGIN:VEVENT",f"UID:{nome[:-4]}@eventos.weatherlightgames.pt",f"DTSTAMP:{f(datetime.now(timezone.utc))}",
        f"DTSTART:{f(ini)}",f"DTEND:{f(fim)}",f"SUMMARY:{esc(tit)}",f"DESCRIPTION:{esc(chr(10).join(desc))}",
        f"LOCATION:{esc(MORADA)}",f"URL:{url}","END:VEVENT","END:VCALENDAR",""])
    FEED[nome]=(e['jogo'],ics.split("BEGIN:VEVENT")[1].split("END:VEVENT")[0])
    open(os.path.join(ICS,nome),'w',newline='').write(ics)
    return (f'<span class="cal">📅 Adicionar ao calendário: <a href="{html.escape(g)}">Google</a> · '
            f'<a href="/ics/{nome}" download>Apple / Outlook</a></span>')

FUT_P=os.path.join(AQUI,'futuros.json'); FUT=json.load(open(FUT_P)) if os.path.exists(FUT_P) else []
import series
ld=[]; rows=""; usados=[]; sem_modelo=[]
def loja(e):
    u=MARCAS.get(e['nome_jogo'])
    v=UNIVERSOS.get(e['jogo'])
    return ((f'<a class="lj" href="{u}" target="_blank" rel="noopener">🛒 Produtos de {html.escape(JOGOS.get(e["jogo"],e["nome_jogo"]))} na loja ↗</a>' if u else '')
            +(f'<a class="lj" href="{v["url"]}" target="_blank" rel="noopener">🤖 {html.escape(v["titulo"])} ↗</a>' if v else ''))

def especial_de(d,e):
    for f in FUT:
        if f['iso']==d['iso'] and f['jogo']==e['jogo'] and f['hora']==e['hora']: return f
NE0=json.load(open(os.path.join(AQUI,'nao_especiais.json'))) if os.path.exists(os.path.join(AQUI,'nao_especiais.json')) else {}
def item(d,e,quando=None):
    """Um evento (li) + o seu JSON-LD. quando = rótulo da data (eventos futuros)."""
    g=e['jogo']; usados.append(g); txt=modelo(e); s=serie_de(e); art=e.get('arte'); preco=float(e['preco'])
    fe=None if s else especial_de(d,e)
    especial=not quando and not serie_de(e) and e['evento'] not in NE0.get(g,[])
    if fe: s={'slug':PASTA.get(fe['jogo'],fe['jogo'])+'/'+series.esp_slug(fe)}
    if not txt: sem_modelo.append(f"{d['dia']} {e['hora']} {e['evento']}")
    ld.append({"@context":"https://schema.org","@type":"Event","name":f"{e['nome_jogo']} - {e['evento']}",
      "startDate":f"{d['iso']}T{e['hora']}:00{d['fuso']}","eventStatus":"https://schema.org/EventScheduled",
      "eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":ADDR,"organizer":ORG,
      **({"image":BASE+f"img/{art}-g.jpg"} if art else {}),
      "description":re.sub(r"\s+"," ",txt).strip() if txt else f"{e['evento']} de {e['nome_jogo']} na Weatherlight, em Évora.",
      "offers":{"@type":"Offer","price":f"{preco:.2f}","priceCurrency":"EUR","url":e.get('inscricao') or BASE,
                "availability":"https://schema.org/"+("SoldOut" if e.get('esgotado') else "InStock")}})
    fm=e if e.get('lideres') else next((f for f in FUT if f['evento']==e['evento'] and f.get('iso')==d.get('iso',e.get('iso')) and f.get('lideres')),{})
    lid=('<span class="lidt">Leaders permitidas</span>'+series.lideres_html(fm['lideres'],fm.get('lideres_fonte'))) if fm else ''
    b1,p1=det(txt,s,calendario(d,e,s)+(series.semanal(s) if s and 'titulo' in s and not quando else '')+loja(e),lid); b2,p2=inscricao(e)
    p="Gratuito" if preco==0 else f"{preco:.2f}".replace('.',',')+" €"
    sp='<span class="sold">Esgotado</span>' if e.get('esgotado') else ''
    th=f'<img class="thumb" src="/img/{art}-v.jpg" alt="" width="90" height="120" loading="lazy">' if art else '<span class="thumb"></span>'
    return (f'<li class="ev" data-game="{g}">{th}<time class="t" datetime="{d["iso"]}T{e["hora"]}">{quando or ''}{e["hora"]}</time>'
            f'<div class="what"><span class="tg"><a class="chip c-{g}" href="/{PASTA.get(g,g)}/" title="Todos os eventos de {html.escape(e["nome_jogo"])}">{html.escape(e["nome_jogo"])}</a>{'<span class="esp">Especial</span>' if especial else ''}</span>{(f'<a class="nm" href="/{s["slug"]}/"><strong>{html.escape(e["evento"])}</strong></a>' if s else f'<strong>{html.escape(e["evento"])}</strong>')}{sp}</div>'
            f'<span class="price{" free" if preco==0 else ""}">{p}</span><div class="acts">{b1}{b2}</div>{f'<div class="det pns">{p1}{p2}</div>' if p1 or p2 else ''}</li>')

for d in S['dias']:
    items="".join(item(d,e) for e in d['eventos'])
    rows+=f'<section class="day" data-iso="{d["iso"]}"><h2><span>{d["dia"]}</span> <small>{d["data"]}</small></h2><ol class="evs">{items}</ol></section>'

# Eventos que não podes perder: futuros.json (eventos especiais anunciados com antecedência).
# Aparecem enquanto a data é posterior à semana publicada e ainda não passou; depois entram em semana.json.
from zoneinfo import ZoneInfo
from datetime import date
ULT=max(d['iso'] for d in S['dias']); HOJE=date.today().isoformat()
DS=["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"]
fit=""
for e in sorted(FUT,key=lambda x:(x['iso'],x['hora'])):
    if e['iso']<=ULT or e['iso']<HOJE: continue
    y,mo,da=map(int,e['iso'].split('-')); h,mi=map(int,e['hora'].split(':'))
    fz=datetime(y,mo,da,h,mi,tzinfo=ZoneInfo('Europe/Lisbon')).strftime('%z'); fz=fz[:3]+':'+fz[3:]
    dd={'iso':e['iso'],'fuso':fz,'dia':DS[date(y,mo,da).weekday()]}
    fit+=item(dd,e,f'<span class="dt">{dd["dia"]} {da:02d}/{mo:02d}</span>')
if fit: rows+=f'<section class="day fut"><h2><span>Eventos que não podes perder</span> <small>próximas semanas</small></h2><ol class="evs">{fit}</ol></section>'

DIA_PT={"Monday":"Segunda","Tuesday":"Terça","Wednesday":"Quarta","Thursday":"Quinta","Friday":"Sexta","Saturday":"Sábado","Sunday":"Domingo"}
ORD=list(DIA_PT)
DIA_PT={"Monday":"Segunda","Tuesday":"Terça","Wednesday":"Quarta","Thursday":"Quinta","Friday":"Sexta","Saturday":"Sábado","Sunday":"Domingo"}
ORD=list(DIA_PT)
DIA_LONGO=["segunda","terça","quarta","quinta","sexta","sábado","domingo"]
_d0=date.fromisoformat(S['dias'][0]['iso']); SEG=_d0-timedelta(_d0.weekday())
ISOS_SEM={d['iso'] for d in S['dias']}
def aviso_reg(s_):
    """Mudança desta semana num evento regular: outro dia/hora, substituído por um especial, ou sem evento."""
    if s_.get('pausa') and not any(serie_de(e) is s_ for d in S['dias'] for e in d['eventos']): return ''
    esp_iso=(SEG+timedelta(DIA_ISO_B[s_['dia']])).isoformat()
    reais=[(d,e) for d in S['dias'] for e in d['eventos'] if serie_de(e) is s_]
    if any(d['iso']==esp_iso and e['hora']==s_['hora'] for d,e in reais) and not s_.get('pausa'): return ''
    if reais:
        d,e=reais[0]; x=date.fromisoformat(d['iso'])
        return f'Esta semana: às {e["hora"]}' if d['iso']==esp_iso and not s_.get('pausa') else f'Esta semana: {DIA_LONGO[x.weekday()]} às {e["hora"]}'
    for d in S['dias']:
        if d['iso']!=esp_iso: continue
        for e in d['eventos']:
            if e['jogo']!=s_['jogo'] or serie_de(e): continue
            fu=next((f for f in FUT if f['iso']==d['iso'] and f['evento']==e['evento']),{})
            if e['hora']==s_['hora'] or set(fu.get('substitui',[]))&set(s_['eventos']):
                return f'Esta semana dá lugar ao {e["evento"]}'
    return 'Esta semana não há'
DIA_ISO_B={"Monday":0,"Tuesday":1,"Wednesday":2,"Thursday":3,"Friday":4,"Saturday":5,"Sunday":6}
def reg_li(s_):
    av=aviso_reg(s_)
    dow=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"].index(s_["dia"])
    li=((f'<li data-dow="{dow}" data-h="{s_["hora"]}">' if not s_.get("pausa") and not av else '<li>')+
        f'<a href="/{s_["slug"]}/">{html.escape(s_["titulo"])}</a><span>{(DIA_PT[s_["dia"]]+" · "+s_["hora"]) if not s_.get("pausa") else "datas a anunciar" if av else "em pausa"}</span></li>')
    return li+(f'<li class="av">↪ {html.escape(av)}</li>' if av else '')
reg=""
for k,v in JOGOS.items():
    ss=[s_ for s_ in SER if s_['jogo']==k]
    if not ss: continue
    ss.sort(key=lambda s_:(ORD.index(s_['dia']),s_['hora']))
    reg+=f'<div class="rg">{chip(k,ss[0]["nome_jogo"])}<ul>'+''.join(reg_li(s_) for s_ in ss)+f'</ul><a class="todos" href="/{ss[0]["slug"].split("/")[0]}/">Todos os eventos →</a></div>'
regulares=f'<section class="regs"><h2>Eventos regulares</h2><p class="regs-sub">Todas as semanas, à mesma hora. Em feriados e férias, confirma no calendário acima.</p><div class="rgs">{reg}</div></section>'
_lg={}
for _d in S['dias']:
    for _e in _d['eventos']: _lg.setdefault(_e['jogo'],set()).add(_e.get('logo'))
# logo próprio do evento (ex.: Daggerheart) no filtro, quando todos os eventos desse jogo na semana o têm
LOGO_SEM={k:next(iter(v)) for k,v in _lg.items() if len(v)==1 and None not in v}
chips="".join(f'<button type="button" class="f c-{k}" data-g="{k}" aria-pressed="false" title="{html.escape(v)}">{logo(k,v,LOGO_SEM.get(k)) if k in LOGOS else html.escape(v)}</button>' for k,v in JOGOS.items() if k in usados)
# texto da semana: no cabeçalho só a primeira frase; o resto vai para a caixa dos destaques (intro_modo "destaques") ou fica só no Instagram ("curta")
MODO=S.get('intro_modo','curta')
lede=f'<p class="lede">{html.escape(S["introducao"][0])}</p>' if S['introducao'] else ''
intro_dest=''.join(f'<p class="hl-intro">{html.escape(x)}</p>' for x in S['introducao'][1:]) if MODO=='destaques' else ''

DSEM=["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"]
SEMANA_EV=[(d,e) for d in S['dias'] for e in d['eventos']]
PARAGENS={"release","event","evento","battle","battles","first","friendly","party","lounge","novembro","dezembro","outubro","janeiro","fevereiro","março","weekly","league","store","tournament","torneio"}
def refs(x):
    """Eventos da semana a que um destaque se refere: {"texto":…, "eventos":[nomes]} ou, num texto simples, palavras do nome do evento."""
    if isinstance(x,dict): return [(d,e) for d,e in SEMANA_EV if e['evento'] in x.get('eventos',[])]
    t=x.lower(); r=[]
    for d,e in SEMANA_EV:
        if serie_de(e): continue
        ws=[w for w in re.findall(r"[\w']+",e['evento'].lower()) if len(w)>=4 and w not in PARAGENS]
        if any(re.search(r'\b'+re.escape(w)+r'\b',t) for w in ws) or JOGOS.get(e['jogo'],'#').lower() in t and e['jogo'] in ('champ','assemble'): r.append((d,e))
    return r
def destaque(x):
    txt=x['texto'] if isinstance(x,dict) else x; R=refs(x)
    isos=sorted({d['iso'] for d,_ in R}); gs=list(dict.fromkeys(e['jogo'] for _,e in R)); arts=list(dict.fromkeys(e['arte'] for _,e in R if e.get('arte')))[:2]
    if isinstance(x,dict) and x.get('arte'):   # imagem escolhida pela equipa para o destaque (a cor segue o jogo dessa imagem)
        arts=[x['arte']]; gs=sorted(gs,key=lambda g: not any(e['arte']==x['arte'] and e['jogo']==g for _,e in R))
    def rot(i): y,m,dd=map(int,i.split('-')); return f"{DSEM[date(y,m,dd).weekday()]} {dd:02d}/{m:02d}"
    quando=f'{rot(isos[0])} a {rot(isos[-1])}' if len(isos)>2 else ' e '.join(rot(i) for i in isos)
    img=''.join(f'<img src="/img/{a}-v.jpg" alt="" width="90" height="120" loading="lazy">' for a in arts)
    return (f'<li class="hl{" c-"+gs[0] if gs else ""}{" duas" if len(arts)>1 else ""}"'+(f' data-isos="{" ".join(isos)}"' if isos else '')+'>'
            +(f'<span class="hl-art">{img}</span>' if img else '')+
            '<div class="hl-b">'+('<span class="hl-cd" hidden></span>' if isos else '')+f'<p>{html.escape(txt)}</p>'
            +(f'<span class="hl-q">{quando}</span>' if isos else '')+'</div></li>')
dest="".join(destaque(x) for x in S['destaques'])
t=open(os.path.join(AQUI,'tpl.html')).read()
out=(t.replace('%%LD%%',json.dumps(ld,ensure_ascii=False,indent=1)).replace('%%DAYS%%',rows).replace('%%CHIPS%%',chips)
      .replace('%%SEMANA%%',html.escape(S['semana'])).replace('%%LEDE%%',lede).replace('%%DESTAQUES%%',dest).replace('%%INTRO_DEST%%',intro_dest).replace('%%AVISO%%',(lambda L: ('<div class="avisos">'+''.join(f'<p class="aviso" role="note">⚠️ <strong>Atenção:</strong> {html.escape(a).replace("-feira","\u2011feira")}</p>' for a in L)+'</div>') if L else '')([S['aviso']] if isinstance(S.get('aviso'),str) else S.get('aviso',[]))).replace('%%REGULARES%%',regulares).replace('%%SUBS_JOGOS%%',''.join(f'<a class="lgc c-{k}" href="/{PASTA[k]}/#subscrever">{logo(k,JOGOS[k])}</a>' for k in ['magic','poke','op','ygo','rift','digi','gundam','cyber','champ','assemble'])))
# "Na semana passada": eventos especiais da semana anterior (histórico) + fotos no Instagram + arquivo
import glob
ant=''
_h=[f for f in sorted(glob.glob(os.path.join(AQUI,'historico','*.json'))) if os.path.basename(f)[:10]<S['dias'][0]['iso']]
if _h:
    H0=json.load(open(_h[-1])); RC=json.load(open(os.path.join(AQUI,'recaps.json'))) if os.path.exists(os.path.join(AQUI,'recaps.json')) else {}
    esp=[f"{e['evento']} ({JOGOS.get(e['jogo'],e['nome_jogo'])})" if JOGOS.get(e['jogo'],'') not in e['evento'] else e['evento'] for d in H0['dias'] for e in d['eventos'] if not serie_de(e)]
    lst=(', '.join(esp[:-1])+' e '+esp[-1]) if len(esp)>1 else ''.join(esp)
    rc=RC.get(H0['dias'][0]['iso'])
    ant=('<p class="ant"><strong>Na semana passada</strong> '+(f'tivemos {html.escape(lst)}. ' if esp else '')+
         (f'<a href="{rc}">Vê as fotos ↗</a> · ' if rc else '')+'<a href="/arquivo/">Arquivo de eventos →</a></p>')
out=out.replace('%%ANTERIOR%%',ant)
if not S['destaques']: out=re.sub(r'\s*<aside class="weekend">.*?</aside>','',out,flags=re.S)
out=re.sub(r'<a href="(https?://[^"]+)"(?![^>]*target=)',r'<a href="\1" target="_blank" rel="noopener"',out)
i=out.index('<title>'); j=out.index('</style>')+len('</style>')
site=('<!doctype html>\n<html lang="pt">\n<head>\n<meta charset="utf-8">\n'
      '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'+out[i:j]+
      '\n<style>*,*::before,*::after{box-sizing:border-box}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'
      '</head>\n<body>\n'+out[j:]+'\n</body>\n</html>\n')
open(os.path.join(RAIZ,'index.html'),'w').write(site)
import series
for f in FUT:   # calendário individual de cada evento especial (para a sua página)
    if f['iso']>=HOJE:
        y,mo,da=map(int,f['iso'].split('-')); h,mi=map(int,f['hora'].split(':'))
        fz=datetime(y,mo,da,h,mi,tzinfo=ZoneInfo('Europe/Lisbon')).strftime('%z'); fz=fz[:3]+':'+fz[3:]
        f['_d']={'iso':f['iso'],'fuso':fz,'dia':''}
        f['_cal']=calendario(f['_d'],f,None,f"{BASE}{PASTA.get(f['jogo'],f['jogo'])}/{series.esp_slug(f)}/")
# histórico: cópia da semana publicada, com o texto dos eventos especiais congelado (o modelo pode mudar depois)
HIST=os.path.join(AQUI,'historico'); os.makedirs(HIST,exist_ok=True)
NE=json.load(open(os.path.join(AQUI,'nao_especiais.json'))) if os.path.exists(os.path.join(AQUI,'nao_especiais.json')) else {}
H=json.loads(json.dumps(S))
for d in H['dias']:
    for e in d['eventos']:
        if not serie_de(e) and e['evento'] not in NE.get(e['jogo'],[]) and modelo(e) and 'texto' not in e: e['texto']=modelo(e)
open(os.path.join(HIST,S['dias'][0]['iso']+'.json'),'w').write(json.dumps(H,ensure_ascii=False,indent=1))
n_reg=series.gerar(t,SER,DET,S)
import extras
n_esp=extras.gerar(t,SER,DET,S,FUT,FEED,ld,inscricao,serie_de,modelo)
print(f"{len(ld)} eventos gerados; {n_reg} páginas de eventos regulares; {n_esp} páginas de eventos especiais.")
if sem_modelo: print("Sem modelo na base de dados:", "; ".join(sem_modelo))
