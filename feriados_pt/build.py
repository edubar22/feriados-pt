"""Gera a pasta publicada no GitHub Pages: site, API JSON e calendários .ics."""
from __future__ import annotations

import json
import shutil
from dataclasses import replace
from datetime import date
from pathlib import Path

from .core import Feriado, feriados, municipios, nacionais, pontes
from .ics import calendario
from .paginas import _slug, de, escrever

RAIZ = Path(__file__).resolve().parent.parent


def _anos(hoje: date) -> list[int]:
    return list(range(hoje.year - 1, hoje.year + 4))


def _json(caminho: Path, dados) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def _ics(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(texto.encode("utf-8"))


def _f(f) -> dict:
    d = {"data": f.data.isoformat(), "nome": f.nome, "ambito": f.ambito}
    if f.facultativo:
        d["facultativo"] = True
    if f.nota:
        d["nota"] = f.nota
    return d


def build(destino: str | Path, hoje: date | None = None) -> Path:
    hoje = hoje or date.today()
    out = Path(destino)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(RAIZ / "site", out)
    anos = _anos(hoje)
    ms = municipios()

    indice = []
    todos_municipais = []
    for m in ms:
        por_ano = {}
        eventos = []
        for ano in anos:
            lista = feriados(m, ano)
            eventos += lista
            todos_municipais += [(m, f) for f in lista if f.ambito == "municipal"]
            por_ano[str(ano)] = {
                "feriados": [_f(f) for f in lista],
                "pontes": [{"data": d.isoformat(), "feriado": f.nome} for d, f in pontes(lista)],
            }
        _json(out / "api" / "v1" / "concelhos" / f"{m.id}.json",
              {"id": m.id, "nome": m.nome, "distrito": m.distrito, "codigo": m.codigo,
               "feriado_municipal": m.feriado["nome"], "verificar": m.verificar or None,
               "fonte": m.fonte or None,
               "anos": por_ano})
        _ics(out / "ics" / f"{m.id}.ics", calendario(
            f"Feriados {m.nome}", f"Feriados nacionais{', regionais' if m.regiao else ''} e municipal {de(m.nome)}.",
            eventos, m.id))
        _ics(out / "ics" / "pontes" / f"{m.id}.ics", calendario(
            f"Feriados e pontes {m.nome}", f"Feriados {de(m.nome)} e os dias de ponte possíveis.",
            eventos + [Feriado(d, f"Ponte ({f.nome})", "ponte") for ano in anos
                       for d, f in pontes(feriados(m, ano))], f"pontes-{m.id}"))
        indice.append({"id": m.id, "nome": m.nome, "distrito": m.distrito, "codigo": m.codigo,
                       "feriado": m.feriado["nome"], "verificar": bool(m.verificar)})

    nac = [f for ano in anos for f in nacionais(ano)]
    _ics(out / "ics" / "nacionais.ics", calendario(
        "Feriados nacionais de Portugal", "Feriados nacionais de Portugal.", nac, "nacionais"))
    _ics(out / "ics" / "municipais.ics", calendario(
        "Feriados municipais de Portugal", "Os feriados dos 308 concelhos de Portugal.",
        [replace(f, nome=f"{m.nome}: {f.nome}") for m, f in todos_municipais], "municipais"))
    distritos: dict[str, list] = {}
    for m, f in todos_municipais:
        distritos.setdefault(m.distrito, []).append(replace(f, nome=f"{m.nome}: {f.nome}"))
    for d, lista in distritos.items():
        regionais_d = [f for ano in anos for f in feriados(next(x for x in ms if x.distrito == d), ano)
                       if f.ambito == "regional"]
        _ics(out / "ics" / "distritos" / f"{_slug(d)}.ics", calendario(
            f"Feriados {d}", f"Feriados nacionais e todos os feriados municipais de {d}.",
            nac + regionais_d + lista, f"distrito-{_slug(d)}"))
    escrever(out, ms, hoje)
    _json(out / "api" / "v1" / "concelhos.json", indice)
    _json(out / "api" / "v1" / "nacionais.json",
          {str(a): [_f(f) for f in nacionais(a)] for a in anos})
    _json(out / "api" / "v1" / "municipais.json", sorted(
        ({"data": f.data.isoformat(), "id": m.id, "concelho": m.nome, "nome": m.feriado["nome"]}
         for m, f in todos_municipais),
        key=lambda x: (x["data"], x["id"])))
    _json(out / "api" / "v1" / "info.json", {"gerado": hoje.isoformat(), "anos": anos,
                                             "concelhos": len(ms)})
    (out / ".nojekyll").write_text("")
    print(f"Gerado em {out}: {len(ms)} concelhos, anos {anos[0]}–{anos[-1]}")
    return out
