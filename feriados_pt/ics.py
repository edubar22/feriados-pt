"""Geração de calendários iCalendar (RFC 5545), sem dependências."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timedelta, timezone

from .core import Feriado

PRODID = "-//feriados-pt//Feriados de Portugal//PT"


def _escapar(texto: str) -> str:
    return (texto.replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def _dobrar(linha: str) -> str:
    """Divide linhas com mais de 75 octetos, como pede a RFC 5545."""
    partes, atual = [], b""
    for ch in linha:
        b = ch.encode("utf-8")
        limite = 75 if not partes else 74
        if len(atual) + len(b) > limite:
            partes.append(atual.decode("utf-8"))
            atual = b""
        atual += b
    partes.append(atual.decode("utf-8"))
    return "\r\n ".join(partes)


def _uid(f: Feriado, chave: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", f.nome.lower())
    h = hashlib.sha1(f"{chave}|{f.ambito}|{base}".encode()).hexdigest()[:12]
    return f"{f.data:%Y%m%d}-{h}@feriados-pt"


def calendario(nome: str, descricao: str, feriados: list[Feriado], chave: str,
               agora: datetime | None = None) -> str:
    agora = agora or datetime.now(timezone.utc)
    stamp = agora.strftime("%Y%m%dT%H%M%SZ")
    linhas = [
        "BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH", f"X-WR-CALNAME:{_escapar(nome)}",
        f"X-WR-CALDESC:{_escapar(descricao)}", "X-WR-TIMEZONE:Europe/Lisbon",
        "REFRESH-INTERVAL;VALUE=DURATION:P1W", "X-PUBLISHED-TTL:P1W",
    ]
    for f in sorted(feriados):
        titulo = f.nome + (" (facultativo)" if f.facultativo else "")
        desc = {"nacional": "Feriado nacional", "regional": "Feriado regional",
                "municipal": "Feriado municipal",
                "ponte": "Dia de ponte possível (não é feriado)"}[f.ambito]
        if f.nota:
            desc += ". " + f.nota
        linhas += [
            "BEGIN:VEVENT", f"UID:{_uid(f, chave)}", f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{f.data:%Y%m%d}",
            f"DTEND;VALUE=DATE:{f.data + timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{_escapar(titulo)}", f"DESCRIPTION:{_escapar(desc)}",
            f"CATEGORIES:{f.ambito.capitalize()}", "TRANSP:TRANSPARENT", "END:VEVENT",
        ]
    linhas.append("END:VCALENDAR")
    return "\r\n".join(_dobrar(l) for l in linhas) + "\r\n"
