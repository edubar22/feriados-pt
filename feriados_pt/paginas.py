"""Páginas HTML estáticas: uma por concelho, lista de concelhos e sitemap (para motores de busca)."""
from __future__ import annotations

import os
from collections import defaultdict
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

from .core import Feriado, Municipio, feriados, pontes

SITE = os.environ.get("FERIADOS_SITE_URL", "https://edubar22.github.io/feriados-pt").rstrip("/")
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]
MES_CURTO = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _data_longa(d: date) -> str:
    return f"{d.day} de {MESES[d.month - 1]}"


_MASC = {"Porto", "Funchal", "Cartaxo", "Barreiro", "Seixal", "Montijo", "Bombarral", "Redondo", "Crato",
         "Sabugal", "Fundão", "Entroncamento", "Sardoal", "Alandroal", "Cadaval", "Gavião", "Corvo",
         "Nordeste", "Porto Moniz", "Porto Santo", "Marco de Canaveses", "Peso da Régua"}
_FEM = {"Guarda", "Amadora", "Figueira da Foz", "Nazaré", "Lousã", "Batalha", "Moita", "Golegã", "Chamusca",
        "Mealhada", "Murtosa", "Trofa", "Lourinhã", "Azambuja", "Madalena", "Horta", "Povoação",
        "Calheta (Açores)", "Calheta (Madeira)", "Ribeira Grande", "Ribeira Brava", "Ponta do Sol",
        "Vidigueira", "Mêda", "Covilhã", "Sertã", "Maia", "Praia da Vitória", "Marinha Grande",
        "Figueira de Castelo Rodrigo", "Pampilhosa da Serra"}


def de(nome: str) -> str:
    """'de Braga', 'do Porto', 'da Maia'."""
    return ("do " if nome in _MASC else "da " if nome in _FEM else "de ") + nome


def em(nome: str) -> str:
    """'em Braga', 'no Porto', 'na Maia'."""
    return ("no " if nome in _MASC else "na " if nome in _FEM else "em ") + nome


def nome_distrito(d: str) -> str:
    if d == "Açores":
        return "Região Autónoma dos Açores"
    if d == "Madeira":
        return "Região Autónoma da Madeira"
    return {"Porto": "distrito do Porto", "Guarda": "distrito da Guarda"}.get(d, f"distrito de {d}")


def _onde(m: Municipio) -> str:
    if m.distrito == "Açores":
        return "na Região Autónoma dos Açores"
    if m.distrito == "Madeira":
        return "na Região Autónoma da Madeira"
    return "no " + nome_distrito(m.distrito)


def regra_em_texto(regra: dict) -> str:
    t = regra["tipo"]
    if t == "fixo":
        mes, dia = (int(x) for x in regra["data"].split("-"))
        return f"todos os anos a {dia} de {MESES[mes - 1]}"
    if t == "pascoa":
        n = regra["dias"]
        nomes = {1: "na segunda-feira a seguir à Páscoa", 2: "na terça-feira a seguir à Páscoa",
                 39: "na Quinta-feira da Ascensão (39 dias depois da Páscoa)",
                 50: "na segunda-feira de Pentecostes (50 dias depois da Páscoa)"}
        return nomes.get(n, f"{n} dias depois do domingo de Páscoa, por isso muda todos os anos")
    if t == "semana":
        ordem = {1: "primeiro", 2: "segundo", 3: "terceiro", 4: "quarto", -1: "último"}[regra["ordem"]]
        dia = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira",
               "sábado", "domingo"][regra["dia_semana"] - 1]
        base = f"{ordem} {dia} de {MESES[regra['mes'] - 1]}"
        extra = regra.get("dias", 0)
        if not extra:
            return f"no {base}"
        alvo = DIAS[(regra["dia_semana"] - 1 + extra) % 7]
        return f"na {alvo} a seguir ao {base}"
    return ""


def _linha(f: Feriado) -> str:
    cls = f"f {f.ambito}" + (" facultativo" if f.facultativo else "")
    fds = " · calha ao fim de semana" if f.data.weekday() >= 5 else ""
    tipo = "facultativo" if f.facultativo else f.ambito
    return (f'<li class="{cls}" data-data="{f.data.isoformat()}"><time datetime="{f.data.isoformat()}">'
            f'<b>{f.data.day}</b>{MES_CURTO[f.data.month - 1]}</time><div><span class="nome">{escape(f.nome)}</span>'
            f'<small>{DIAS[f.data.weekday()]}{fds} · {tipo}</small></div></li>')


def _cabeca(titulo: str, descricao: str, url: str, raiz: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(titulo)}</title>
<meta name="description" content="{escape(descricao)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{escape(titulo)}">
<meta property="og:description" content="{escape(descricao)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta name="theme-color" content="#0f5132">
<link rel="icon" href="{raiz}favicon.svg">
<link rel="stylesheet" href="{raiz}style.css">
</head>
<body>
"""


def _botoes(m: Municipio) -> str:
    ics = f"{SITE}/ics/{m.id}.ics"
    webcal = "webcal:" + ics.split(":", 1)[1]
    google = "https://calendar.google.com/calendar/render?cid=" + quote(webcal, safe="")
    outlook = (f"https://outlook.live.com/calendar/0/addfromweb?url={quote(ics, safe='')}"
               f"&name={quote('Feriados ' + m.nome)}")
    pontes_ics = f"{SITE}/ics/pontes/{m.id}.ics"
    return f"""<div class="botoes">
      <a class="botao principal" href="{webcal}">iPhone / Mac</a>
      <a class="botao" href="{google}" target="_blank" rel="noopener">Google Calendar</a>
      <a class="botao" href="{outlook}" target="_blank" rel="noopener">Outlook</a>
      <a class="botao" href="{ics}" download>Descarregar .ics</a>
    </div>
    <p class="discreto">Quer também os dias de ponte? Use <a href="{"webcal:" + pontes_ics.split(":", 1)[1]}">este calendário de pontes</a> (<a href="{pontes_ics}">.ics</a>).</p>"""


def pagina_concelho(m: Municipio, vizinhos: list[Municipio], hoje: date) -> str:
    ano = hoje.year
    anos = [ano, ano + 1]
    fm = {a: next(f for f in feriados(m, a) if f.ambito == "municipal") for a in anos}
    f0 = fm[ano]
    titulo = f"Feriado municipal {de(m.nome)} {ano}: {_data_longa(f0.data)} · Feriados {em(m.nome)}"
    desc = (f"O feriado municipal {de(m.nome)} em {ano} é a {_data_longa(f0.data)} "
            f"({DIAS[f0.data.weekday()]}), {m.feriado['nome']}. Todos os feriados {de(m.nome)} "
            f"para {ano} e {ano + 1}, com pontes, para adicionar ao calendário.")
    url = f"{SITE}/concelho/{m.id}/"
    aviso = (f'<p class="aviso">A data do feriado municipal está por confirmar. {escape(m.verificar)} '
             f'<a href="https://github.com/edubar22/feriados-pt/issues/new?template=correcao.yml">Sabe a data certa?</a></p>'
             if m.verificar else "")
    blocos = []
    for a in anos:
        lista = feriados(m, a)
        ps = pontes(lista)
        pontes_html = ""
        if ps:
            itens = "".join(
                f'<li data-data="{d.isoformat()}"><time datetime="{d.isoformat()}"><b>{d.day}</b>{MES_CURTO[d.month - 1]}</time>'
                f'<div><span class="nome">{DIAS[d.weekday()]}</span><small>por causa de {escape(f.nome)}</small></div></li>'
                for d, f in ps)
            pontes_html = f'<h3>Pontes possíveis em {a}</h3><ul class="lista pontes">{itens}</ul>'
        blocos.append(f"""<section class="cartao">
    <h2>Feriados {escape(em(m.nome))} em {a}</h2>
    <ol class="lista ano">{"".join(_linha(f) for f in lista)}</ol>
    {pontes_html}
  </section>""")
    if m.fonte:
        fonte = f'Fonte: <a href="{escape(m.fonte)}" rel="nofollow noopener">{escape(_dominio(m.fonte))}</a>.'
    else:
        fonte = ('Fonte: <a href="https://pt.wikipedia.org/wiki/Feriados_em_Portugal" rel="noopener">Wikipédia</a>. '
                 'Ainda sem fonte oficial: <a href="https://github.com/edubar22/feriados-pt/issues/new?template=correcao.yml">'
                 'conhece o link da câmara?</a>')
    viz = "".join(f'<li><a href="../{v.id}/">{escape(v.nome)}</a></li>' for v in vizinhos if v.id != m.id)
    regiao = (f" Como fica {_onde(m)}, tem também os feriados regionais." if m.regiao else "")
    return _cabeca(titulo, desc, url, "../../") + f"""<header class="topo pequeno">
  <div class="wrap">
    <p class="migalhas"><a href="../../">Feriados de Portugal</a> › {escape(m.distrito)}</p>
    <h1>Feriados {escape(em(m.nome))}</h1>
    <p class="lead">O feriado municipal {escape(de(m.nome))} é {regra_em_texto(m.feriado["regra"])}: <strong>{escape(m.feriado["nome"])}</strong>.</p>
  </div>
</header>
<main class="wrap">
  <section class="cartao destaque">
    <p id="contagem" class="contagem" hidden></p>
    <p>Em {ano}, o feriado municipal {escape(de(m.nome))} calha a <strong>{DIAS[f0.data.weekday()]}, {_data_longa(f0.data)}</strong>.
    Em {ano + 1} é a {DIAS[fm[ano + 1].data.weekday()]}, {_data_longa(fm[ano + 1].data)}.{regiao}</p>
    {aviso}
    <p class="discreto fonte">{fonte}</p>
    <p><a class="botao whatsapp" href="https://wa.me/?text={quote(f"Feriado municipal {de(m.nome)} em {ano}: {DIAS[f0.data.weekday()]}, {_data_longa(f0.data)} ({m.feriado['nome']}). Todos os feriados: {url}")}" target="_blank" rel="noopener">Partilhar no WhatsApp</a></p>
    <h3>Adicionar ao calendário</h3>
    <p class="discreto">Subscreva uma vez e os feriados dos próximos anos aparecem sozinhos.</p>
    {_botoes(m)}
  </section>
  {"".join(blocos)}
  <section class="cartao nota">
    <h2>Bom saber</h2>
    <p>O feriado municipal só se aplica dentro do concelho {escape(de(m.nome))}. Para quem trabalha numa empresa privada não é obrigatório: depende do contrato ou da convenção coletiva. A câmara, os serviços públicos e as escolas do concelho costumam fechar.</p>
  </section>
  <section class="cartao">
    <h2>Outros concelhos {_onde(m).replace("na Região", "da Região").replace("no distrito", "do distrito")}</h2>
    <ul class="grelha">{viz}</ul>
    <p><a href="../../concelhos/">Ver os 308 concelhos</a></p>
  </section>
</main>
<footer class="wrap rodape">
  <p><a href="../../">Feriados de Portugal</a> · projeto open source <a href="https://github.com/edubar22/feriados-pt">feriados-pt</a>. Dados CC BY-SA 4.0.</p>
</footer>
<script src="../../pagina.js" defer></script>
</body>
</html>
"""


def pagina_lista(ms: list[Municipio], hoje: date) -> str:
    por = defaultdict(list)
    for m in ms:
        por[m.distrito].append(m)
    secs = []
    for d in sorted(por, key=lambda x: (x in ("Açores", "Madeira"), x)):
        itens = "".join(f'<li><a href="../concelho/{m.id}/">{escape(m.nome)}</a></li>' for m in por[d])
        nome = nome_distrito(d)
        nome = nome[0].upper() + nome[1:]
        did = _slug(d)
        secs.append(f'<section class="cartao" id="{did}"><h2>{nome}</h2><ul class="grelha">{itens}</ul>'
                    f'<p class="discreto">Calendário com todos os feriados municipais do distrito: '
                    f'<a href="../ics/distritos/{did}.ics">{escape(d)} (.ics)</a></p></section>')
    titulo = "Feriados municipais dos 308 concelhos de Portugal"
    desc = "Lista dos 308 concelhos de Portugal com o feriado municipal de cada um, por distrito e região autónoma."
    return _cabeca(titulo, desc, f"{SITE}/concelhos/", "../") + f"""<header class="topo pequeno">
  <div class="wrap">
    <p class="migalhas"><a href="../">Feriados de Portugal</a></p>
    <h1>Os 308 concelhos</h1>
    <p class="lead">Escolha o concelho para ver o feriado municipal e todos os feriados do ano.</p>
  </div>
</header>
<main class="wrap">{"".join(secs)}</main>
<footer class="wrap rodape"><p><a href="../">Feriados de Portugal</a> · <a href="https://github.com/edubar22/feriados-pt">feriados-pt</a></p></footer>
</body>
</html>
"""


def _dominio(url: str) -> str:
    from urllib.parse import urlparse
    return urlparse(url).netloc.removeprefix("www.") or url


def _slug(s: str) -> str:
    import re
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def escrever(out: Path, ms: list[Municipio], hoje: date) -> None:
    por = defaultdict(list)
    for m in ms:
        por[m.distrito].append(m)
    for m in ms:
        p = out / "concelho" / m.id / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pagina_concelho(m, por[m.distrito], hoje), encoding="utf-8")
    (out / "concelhos").mkdir(exist_ok=True)
    (out / "concelhos" / "index.html").write_text(pagina_lista(ms, hoje), encoding="utf-8")
    urls = [f"{SITE}/", f"{SITE}/en/", f"{SITE}/concelhos/"] + [f"{SITE}/concelho/{m.id}/" for m in ms]
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{hoje.isoformat()}</lastmod></url>\n" for u in urls)
        + "</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
