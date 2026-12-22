"""Dias fechados e horário especial da loja, a partir de loja.json (specialOpeningHoursSpecification).
Usado para: não prever eventos regulares em dias fechados, calendários semanais e horário especial no site."""
import json, os, datetime as dt
_L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loja.json')))
_DI = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_NORMAL = {d: (h['opens'], h['closes']) for h in _L.get('openingHoursSpecification', []) for d in h['dayOfWeek']}
_F = ("00:00", "00:00")   # fechado
_ESP = {}
for _e in _L.get('specialOpeningHoursSpecification', []):
    _x, _b = dt.date.fromisoformat(_e['validFrom']), dt.date.fromisoformat(_e['validThrough'])
    while _x <= _b: _ESP[_x] = (_e['opens'], _e['closes']); _x += dt.timedelta(1)


def fechado(dia):
    """True se loja.json diz que a loja está fechada nesse dia (só conta o horário especial)."""
    return _ESP.get(dia if isinstance(dia, dt.date) else dt.date.fromisoformat(dia)) == _F


def especial(en=False, dias=16):
    """Horário especial em curso ou nos próximos dias: [(datas, horas)]. Só os períodos diferentes do horário normal."""
    hoje = dt.date.today(); out = []
    for e in sorted(_L.get('specialOpeningHoursSpecification', []), key=lambda e: e['validFrom']):
        a, b = dt.date.fromisoformat(e['validFrom']), dt.date.fromisoformat(e['validThrough']); h = (e['opens'], e['closes'])
        if b < hoje or a > hoje + dt.timedelta(dias): continue
        if all(_NORMAL.get(_DI[(a + dt.timedelta(i)).weekday()], _F) == h for i in range((b - a).days + 1)): continue
        if en:
            f = lambda d: f"{d.day} {d.strftime('%b')}"; hr = lambda t: dt.datetime.strptime(t, '%H:%M').strftime('%I:%M %p').lstrip('0').replace(':00', '').lower()
            q = f(a) if a == b else f"{f(a)} – {f(b)}"; t = "Closed" if h == _F else f"{hr(h[0])} – {hr(h[1])}"
        else:
            f = lambda d: f"{d.day}/{d.month}"
            q = f(a) if a == b else (f"{f(a)} e {f(b)}" if (b - a).days == 1 else f"{f(a)} a {f(b)}")
            t = "Encerrados" if h == _F else f"{h[0]} – {h[1]}"
        out.append((q, t))
    return out


def linhas(en=False):
    """Linhas do horário especial para as caixas de horário."""
    return ''.join(f'<li><span>{q}</span><span>{t}</span></li>' for q, t in especial(en))
