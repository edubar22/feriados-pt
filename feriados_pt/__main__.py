"""Linha de comandos.

    python -m feriados_pt porto            # feriados deste ano no Porto
    python -m feriados_pt lisboa 2027      # num ano à escolha
    python -m feriados_pt --build dist     # gera o site, a API e os .ics
"""
from __future__ import annotations

import argparse
from datetime import date

from .core import feriados, municipio, pontes
from .paginas import em

DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def main() -> None:
    p = argparse.ArgumentParser(prog="feriados_pt", description="Feriados de Portugal por concelho.")
    p.add_argument("concelho", nargs="?", help="nome, id ou código do concelho (ex.: porto, 'Vila Real', VRL)")
    p.add_argument("ano", nargs="?", type=int, default=date.today().year)
    p.add_argument("--build", metavar="PASTA", help="gerar site, API JSON e calendários .ics")
    a = p.parse_args()
    if a.build:
        from .build import build
        build(a.build)
        return
    m = municipio(a.concelho) if a.concelho else None
    lista = feriados(m, a.ano)
    print(f"Feriados {a.ano}" + (f" {em(m.nome)} ({m.distrito})" if m else " nacionais"))
    for f in lista:
        extra = " (facultativo)" if f.facultativo else ""
        print(f"  {f.data:%d/%m} {DIAS[f.data.weekday()]:<8} {f.nome}{extra}")
    ps = pontes(lista)
    if ps:
        print("Pontes possíveis:")
        for d, f in ps:
            print(f"  {d:%d/%m} {DIAS[d.weekday()]:<8} (por causa de {f.nome})")


if __name__ == "__main__":
    main()
