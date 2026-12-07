"""Cálculo das datas dos feriados portugueses (nacionais, regionais e municipais).

Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

_AQUI = Path(__file__).resolve().parent
# No pacote instalado (PyPI) os dados vêm dentro de feriados_pt/data; no repositório estão em data/.
DATA_DIR = _AQUI / "data" if (_AQUI / "data").is_dir() else _AQUI.parent / "data"


def pascoa(ano: int) -> date:
    """Domingo de Páscoa (calendário gregoriano, algoritmo de Meeus/Jones/Butcher)."""
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes, dia = divmod(h + l - 7 * m + 114, 31)
    return date(ano, mes, dia + 1)


def _enesimo_dia_semana(ano: int, mes: int, ordem: int, dia_semana: int) -> date:
    """N-ésimo dia da semana (ISO: 1=segunda ... 7=domingo) de um mês. ordem=-1 é o último."""
    if ordem > 0:
        d = date(ano, mes, 1)
        d += timedelta(days=(dia_semana - d.isoweekday()) % 7)
        return d + timedelta(weeks=ordem - 1)
    proximo = date(ano + (mes == 12), mes % 12 + 1, 1)
    d = proximo - timedelta(days=1)
    d -= timedelta(days=(d.isoweekday() - dia_semana) % 7)
    return d + timedelta(weeks=ordem + 1)


def data_da_regra(regra: dict, ano: int) -> date:
    """Converte uma regra de data (ver data/LEIA-ME) na data concreta de um ano."""
    tipo = regra["tipo"]
    if tipo == "fixo":
        mes, dia = (int(x) for x in regra["data"].split("-"))
        return date(ano, mes, dia)
    if tipo == "pascoa":
        return pascoa(ano) + timedelta(days=regra["dias"])
    if tipo == "semana":
        base = _enesimo_dia_semana(ano, regra["mes"], regra["ordem"], regra["dia_semana"])
        return base + timedelta(days=regra.get("dias", 0))
    raise ValueError(f"Tipo de regra desconhecido: {tipo}")


@dataclass(frozen=True, order=True)
class Feriado:
    data: date
    nome: str
    ambito: str = "nacional"  # nacional | regional | municipal
    facultativo: bool = False
    nota: str = field(default="", compare=False)


@dataclass
class Municipio:
    id: str
    nome: str
    distrito: str
    codigo: str
    feriado: dict
    verificar: str = ""
    fonte: str = ""  # link para a fonte oficial (site da câmara, edital, Diário da República)

    @property
    def regiao(self) -> str | None:
        return self.distrito if self.distrito in ("Açores", "Madeira") else None


def _ler(nome: str):
    with open(DATA_DIR / nome, encoding="utf-8") as f:
        return json.load(f)


def municipios() -> list[Municipio]:
    return [Municipio(**m) for m in _ler("municipios.json")]


def municipio(id_ou_nome: str) -> Municipio:
    chave = id_ou_nome.strip().lower()
    for m in municipios():
        if chave in (m.id, m.nome.lower(), m.codigo.lower()):
            return m
    raise KeyError(f"Concelho não encontrado: {id_ou_nome}")


def _valido(item: dict, ano: int) -> bool:
    return item.get("desde", 0) <= ano <= item.get("ate", 9999)


def nacionais(ano: int, incluir_facultativos: bool = True) -> list[Feriado]:
    out = []
    for f in _ler("nacionais.json")["nacionais"]:
        if not _valido(f, ano) or (f.get("facultativo") and not incluir_facultativos):
            continue
        out.append(Feriado(data_da_regra(f["regra"], ano), f["nome"], "nacional",
                           f.get("facultativo", False), f.get("nota", "")))
    return sorted(out)


def regionais(regiao: str, ano: int) -> list[Feriado]:
    itens = _ler("nacionais.json")["regionais"].get(regiao, [])
    return sorted(Feriado(data_da_regra(f["regra"], ano), f["nome"], "regional")
                  for f in itens if _valido(f, ano))


def do_municipio(m: Municipio, ano: int) -> Feriado:
    return Feriado(data_da_regra(m.feriado["regra"], ano),
                   m.feriado["nome"],
                   "municipal", nota=m.verificar)


def feriados(concelho: str | Municipio | None, ano: int,
             incluir_facultativos: bool = True) -> list[Feriado]:
    """Todos os feriados que se aplicam num concelho (ou só os nacionais, se None)."""
    out = nacionais(ano, incluir_facultativos)
    if concelho is not None:
        m = concelho if isinstance(concelho, Municipio) else municipio(concelho)
        if m.regiao:
            out += regionais(m.regiao, ano)
        out.append(do_municipio(m, ano))
    return sorted(out)


def pontes(lista: list[Feriado]) -> list[tuple[date, Feriado]]:
    """Dias úteis entre um feriado e o fim de semana (terça → segunda, quinta → sexta)."""
    dias = {f.data for f in lista if not f.facultativo}
    out = []
    for f in lista:
        if f.facultativo:
            continue
        wd = f.data.isoweekday()
        ponte = f.data - timedelta(days=1) if wd == 2 else f.data + timedelta(days=1) if wd == 4 else None
        if ponte and ponte not in dias:
            out.append((ponte, f))
    return sorted(out)
