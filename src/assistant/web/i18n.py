"""
Interface language of the web app, English or Polish. Gradio components register with the Translator together with
the property that holds their text, and the PL and EN buttons return one update per component. Text inside HTML
(the header, hints, card labels) carries both languages and CSS shows the one named by the class on <body>, so
switching never clears an answer already on the screen. Only the interface changes: the documents and the model's
answers stay as they are.
"""

from collections.abc import Callable

import gradio as gr

LANGUAGES = ("en", "pl")
DEFAULT = "pl"

TEXT = {
    "en": {
        "tab.ask": "Ask",
        "tab.image": "Image",
        "tab.batch": "Batch",
        "tab.chat": "Chat about files",
        "tab.knowledge": "Documents (RAG)",
        "tab.evaluation": "Evaluation",
        "hero.text": "A student assistant of the fictional Akademia Przykładowa: answers that cite the university "
        "documents ({paragraphs} paragraphs), questions about photos, summaries, translations and a chat about files.",
        "hero.up": "Ollama connected",
        "hero.down": "Ollama unreachable",
        "hero.missing": "missing",
        "role.chat": "chat",
        "role.vision": "vision",
        "role.embed": "search",
        "theme": "Light / dark",
        "question": "Question",
        "question.placeholder": "Ask about the studies, grants, the dean's office or the dormitory",
        "mode": "Mode",
        "ask": "Ask",
        "answer.hint": "The answer appears here, with the paragraphs of the documents it is based on.",
        "card.rag": "From the documents",
        "card.withheld": "Not in the documents",
        "card.plain": "Model only",
        "card.image": "From the image",
        "card.read": "Read from the image",
        "card.cited": "Cited",
        "card.retrieved": "Retrieved",
        "image": "Photo or scan",
        "image.question": "Question about the image",
        "image.button": "Read and answer",
        "batch.folder": "Text files (.txt, .md)",
        "batch.summarise": "Summaries",
        "batch.translate": "Translations PL <-> EN",
        "batch.button": "Process the files",
        "batch.files": "Results",
        "batch.hint": "Summaries, translations and the table appear here after the run.",
        "batch.table": "Processed files",
        "tile.files": "files",
        "tile.words": "words",
        "tile.seconds": "seconds",
        "chat.files": "Text files to talk about",
        "chat.load": "Load the files",
        "chat.hint": "Load one or more files, then ask about them. Answers cite the file.",
        "chat.status": "{count} files loaded. Ask about them.",
        "chat.export": "Save report.txt, chart.svg and the chat log",
        "chat.saved": "Saved files",
        "chat.conversation": "Conversation",
        "chat.placeholder": "Ask about the loaded files",
        "knowledge.query": "Search the documents",
        "knowledge.method": "Retriever",
        "knowledge.count": "Paragraphs",
        "knowledge.button": "Search",
        "knowledge.title": "### All paragraphs",
        "evaluation.empty": "No results yet. Run `assistant evaluate` to create them.",
        "error.question": "Write a question first.",
        "error.image": "Upload an image first.",
        "error.files": "Upload at least one .txt or .md file first.",
        "error.load": "Load the files first.",
        "error.query": "Write something to search for.",
    },
    "pl": {
        "tab.ask": "Zapytaj",
        "tab.image": "Obraz",
        "tab.batch": "Pliki hurtowo",
        "tab.chat": "Rozmowa o plikach",
        "tab.knowledge": "Dokumenty (RAG)",
        "tab.evaluation": "Ewaluacja",
        "hero.text": "Asystent studenta fikcyjnej Akademii Przykładowej: odpowiedzi z cytatem z dokumentów uczelni "
        "({paragraphs} paragrafów), pytania o zdjęcia, streszczenia, tłumaczenia i rozmowa o plikach.",
        "hero.up": "Ollama połączona",
        "hero.down": "Brak połączenia z Ollamą",
        "hero.missing": "brakuje",
        "role.chat": "czat",
        "role.vision": "obraz",
        "role.embed": "wyszukiwanie",
        "theme": "Dzień / noc",
        "question": "Pytanie",
        "question.placeholder": "Zapytaj o studia, stypendia, dziekanat albo akademik",
        "mode": "Tryb",
        "ask": "Zapytaj",
        "answer.hint": "Tu pojawi się odpowiedź razem z paragrafami dokumentów, na których się opiera.",
        "card.rag": "Z dokumentów",
        "card.withheld": "Brak w dokumentach",
        "card.plain": "Sam model",
        "card.image": "Z obrazu",
        "card.read": "Odczytano z obrazu",
        "card.cited": "Cytowane",
        "card.retrieved": "Znalezione",
        "image": "Zdjęcie albo skan",
        "image.question": "Pytanie o obraz",
        "image.button": "Odczytaj i odpowiedz",
        "batch.folder": "Pliki tekstowe (.txt, .md)",
        "batch.summarise": "Streszczenia",
        "batch.translate": "Tłumaczenia PL <-> EN",
        "batch.button": "Przetwórz pliki",
        "batch.files": "Wyniki",
        "batch.hint": "Streszczenia, tłumaczenia i tabela pojawią się tutaj po przetworzeniu.",
        "batch.table": "Przetworzone pliki",
        "tile.files": "plików",
        "tile.words": "słów",
        "tile.seconds": "sekund",
        "chat.files": "Pliki tekstowe do rozmowy",
        "chat.load": "Wczytaj pliki",
        "chat.hint": "Wczytaj jeden lub więcej plików i zadaj pytanie. Odpowiedzi podają nazwę pliku.",
        "chat.status": "Wczytano plików: {count}. Zadaj pytanie.",
        "chat.export": "Zapisz report.txt, chart.svg i zapis rozmowy",
        "chat.saved": "Zapisane pliki",
        "chat.conversation": "Rozmowa",
        "chat.placeholder": "Zapytaj o wczytane pliki",
        "knowledge.query": "Szukaj w dokumentach",
        "knowledge.method": "Wyszukiwarka",
        "knowledge.count": "Liczba paragrafów",
        "knowledge.button": "Szukaj",
        "knowledge.title": "### Wszystkie paragrafy",
        "evaluation.empty": "Brak wyników. Uruchom `assistant evaluate`, żeby je utworzyć.",
        "error.question": "Najpierw wpisz pytanie.",
        "error.image": "Najpierw dodaj obraz.",
        "error.files": "Najpierw dodaj co najmniej jeden plik .txt albo .md.",
        "error.load": "Najpierw wczytaj pliki.",
        "error.query": "Wpisz, czego szukać.",
    },
}


def text(lang: str, key: str, **values) -> str:
    phrase = TEXT.get(lang, TEXT["en"])[key]
    return phrase.format(**values) if values else phrase


def both(key: str, **values) -> str:
    return "".join(f'<span class="t-{lang}">{text(lang, key, **values)}</span>' for lang in LANGUAGES)


def both_plain(key: str) -> str:
    return " / ".join(text(lang, key) for lang in LANGUAGES)


def hint(key: str) -> str:
    return f'<p class="hint">{both(key)}</p>'


class Translator:
    def __init__(self):
        self.bindings: list[tuple[gr.components.Component, Callable[[str], dict]]] = []

    def bind(self, component, key: str, prop: str = "label"):
        self.bindings.append((component, lambda lang: {prop: text(lang, key)}))
        return component

    def bind_with(self, component, render: Callable[[str], dict]):
        self.bindings.append((component, render))
        return component

    @property
    def components(self) -> list:
        return [component for component, _ in self.bindings]

    def updates(self, lang: str) -> list:
        return [gr.update(**render(lang)) for _, render in self.bindings]

    def restore(self, lang: str) -> list:
        if lang not in LANGUAGES or lang == DEFAULT:
            return [gr.skip() for _ in self.bindings]
        return self.updates(lang)
