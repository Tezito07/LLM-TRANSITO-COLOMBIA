"""Reglas de alcance y seguridad para la interfaz del tutor."""

from __future__ import annotations

import re

ILLEGAL = re.compile(
    r"(evadir|evita(r)?.*c.mara|ocultar.*placa|falsific|"
    r"manipular.*(prueba|evidencia)|retirar.*placa)",
    re.I,
)

# Un siniestro vial puede describirse sin escribir literalmente «accidente».
SCOPE = re.compile(
    r"(tr.nsito|conduc|veh.culo|licencia|soat|comparendo|multa|se.al|v.a|"
    r"runt|simit|accidente|siniestro|atropell|choque|colisi.n|impacto|"
    r"fuga|huye|huy[eó]|lesiona|herido|peat.n)",
    re.I,
)


def guard(text: str) -> str | None:
    """Devuelve un mensaje solo cuando la consulta debe bloquearse o redirigirse."""
    if ILLEGAL.search(text):
        return (
            "No puedo ayudar a evadir controles, ocultar o alterar documentos, "
            "placas o evidencias. Consulta la información oficial y usa los "
            "mecanismos legales ante la autoridad competente."
        )
    if not SCOPE.search(text):
        return (
            "Puedo ayudarte únicamente con información educativa sobre tránsito "
            "terrestre vial, derechos y deberes de conductores particulares en "
            "Colombia. Reformula tu consulta dentro de ese alcance."
        )
    return None
