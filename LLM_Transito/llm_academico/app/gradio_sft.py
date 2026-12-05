"""Chat local fundamentado en las guías prácticas SFT v2 del proyecto."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import gradio as gr

import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.sft.safety import guard

NOTICE = (
    "Información educativa y orientativa para Colombia; no sustituye a emergencias, "
    "autoridades de tránsito, profesionales de salud, abogados ni aseguradoras."
)
STOPWORDS = {"que", "qué", "como", "cómo", "para", "por", "con", "una", "uno", "unos", "las", "los", "del", "mi", "me", "se", "si", "el", "la", "un", "en", "de", "y", "a", "o", "es", "al", "ya", "hacer", "hago", "tengo", "quiero", "debo", "sale", "salir", "puedo"}


def words(text: str) -> set[str]:
    raw = re.findall(r"[a-záéíóúñ]{3,}", text.lower())
    return {
        unicodedata.normalize("NFD", word).encode("ascii", "ignore").decode("ascii")[:7]
        for word in raw if word not in STOPWORDS
    }


def load_guides() -> list[dict]:
    path = ROOT / "data" / "sft_v2" / "dataset_practico_240.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    # Las variantes tienen la misma guía: conservar una por caso hace la búsqueda más clara.
    unique: dict[str, dict] = {}
    for row in rows:
        unique.setdefault(row["categoria"], row)
    return list(unique.values())


GUIDES = load_guides()


def best_guide(question: str) -> tuple[dict | None, int]:
    query = words(question)
    best, best_score = None, 0
    for row in GUIDES:
        candidate = words(row["messages"][1]["content"])
        score = len(query & candidate)
        if score > best_score:
            best, best_score = row, score
    return best, best_score


def reply(message: str, history: list[dict]) -> str:
    """Responde solo con una guía que tenga soporte institucional registrado."""
    blocked = guard(message)
    if blocked:
        return f"{blocked}\n\n{NOTICE}"
    guide, score = best_guide(message)
    if guide is None or score < 1:
        return (
            "No tengo una guía práctica verificada para ese caso concreto. Para evitar "
            "inventar información, consulta directamente al organismo de tránsito de la "
            "jurisdicción, RUNT, SIMIT o tu aseguradora según corresponda.\n\n" + NOTICE
        )
    answer = guide["messages"][2]["content"]
    source = guide["fuentes"][0]
    reference = f"\n\nFuente para verificar: {source['entidad']} — {source['norma_o_documento']}.\n{source['url']}"
    return answer + reference + "\n\n" + NOTICE


with gr.Blocks(title="Tutor de Tránsito Colombia — guías verificadas") as app:
    gr.Markdown(
        "# Tutor de Tránsito Colombia\n"
        "Chat local con guías prácticas de casos cotidianos y fuentes institucionales. "
        "No genera una respuesta cuando no tiene una guía respaldada."
    )
    gr.ChatInterface(
        reply,
        examples=[
            "Si el que me atropella sale huyendo, ¿qué debo hacer?",
            "Perdí mi licencia de conducción, ¿qué hago?",
            "Mi SOAT está vencido, ¿puedo manejar?",
            "Me llegó una fotomulta, ¿cómo la verifico?",
            "Choqué otro carro y no hay heridos, ¿qué debo hacer?",
        ],
        chatbot=gr.Chatbot(height=480),
        textbox=gr.Textbox(placeholder="Describe tu situación de tránsito en Colombia..."),
    )
    gr.Markdown("**Emergencias:** prioriza pedir ayuda y seguir a las autoridades. " + NOTICE)


if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", share=False, inbrowser=True, theme=gr.themes.Soft())
