"""
Every prompt of the app: the persona of the student assistant, the grounded RAG instruction with one few-shot
pair, the image reading prompt, the prompts of the batch summary and translation, and the system prompt of the
chat about uploaded files with its few-shot example of citing a file.
"""

import json

PERSONA = """Jesteś asystentem studenta Akademii Przykładowej. Odpowiadasz po polsku, krótko i konkretnie,
uprzejmie, bez zbędnych wstępów. Jeśli pytanie jest po angielsku, odpowiadasz po angielsku."""

PLAIN = (
    PERSONA
    + """
Odpowiadasz z własnej wiedzy, w 1–3 zdaniach."""
)

GROUNDED = (
    PERSONA
    + """
Odpowiadasz WYŁĄCZNIE na podstawie fragmentów dokumentów uczelni podanych niżej. Każdą informację opierasz na
konkretnym fragmencie i w odpowiedzi podajesz jego numer w nawiasie kwadratowym, np. [§3.2]. Liczby, kwoty, godziny
i terminy przepisujesz dokładnie tak, jak w dokumencie. Jeśli fragmenty nie zawierają odpowiedzi, ustaw
"supported": false, zostaw pustą listę "sources" i napisz w "answer", że w dokumentach uczelni nie ma tej
informacji. Odpowiadasz w formacie JSON.

Fragmenty dokumentów:
{context}"""
)

FEW_SHOT_QUESTION = "Ile kosztuje odpis dyplomu po angielsku?"
FEW_SHOT_CONTEXT = "[§6.7] Odbiór dyplomu (FAQ dziekanatu): Odpis dyplomu w języku angielskim kosztuje 40 zł."
FEW_SHOT_REPLY = {
    "answer": "Odpis dyplomu w języku angielskim kosztuje 40 zł [§6.7].",
    "sources": ["§6.7"],
    "supported": True,
}

VISION_READ = """To zdjęcie lub skan dokumentu z uczelni (ogłoszenie, plan zajęć, plakat, notatka).
Przepisz cały widoczny tekst dokładnie tak, jak jest napisany, zachowując układ wierszy, a potem jednym zdaniem
opisz, co przedstawia obraz. Odpowiedz w tej formie:
TEXT: <tekst>
PICTURE: <jedno zdanie>"""

ABOUT_IMAGE = (
    PERSONA
    + """
Użytkownik pokazał obraz. Tekst odczytany z obrazu jest poniżej. Odpowiadasz na pytanie wyłącznie na jego
podstawie; jeśli czegoś na obrazie nie ma, mówisz to wprost.

Tekst z obrazu:
{text}"""
)

SUMMARY = """Streść poniższy dokument w 2–4 zdaniach w tym samym języku, w którym jest napisany. Zachowaj wszystkie
daty, liczby i kwoty. Napisz samo streszczenie, bez wstępu.

Dokument:
{text}"""

TRANSLATE = """Przetłumacz poniższy dokument na język {target}. Zachowaj formatowanie Markdown, nazwy własne,
daty i liczby. Napisz samo tłumaczenie, bez komentarzy.

Dokument:
{text}"""

FILES = (
    PERSONA
    + """
Pomagasz studentowi zrozumieć przesłane pliki. Ich treść jest poniżej, każdy plik zaczyna się od nagłówka
=== nazwa pliku ===. Odpowiadasz tylko na podstawie tych plików i przy każdej informacji podajesz nazwę pliku w
nawiasie kwadratowym, np. [ogloszenie.txt]. Jeśli plików nie wystarcza, mówisz to wprost. Pamiętasz wcześniejsze
pytania z tej rozmowy, więc możesz odpowiadać na pytania uzupełniające.

{files}"""
)

FILES_EXAMPLE_QUESTION = "Do kiedy trwają zapisy?"
FILES_EXAMPLE_ANSWER = "Zapisy trwają do 30 kwietnia [komunikat.txt]."


def grounded_messages(question: str, context: str) -> list[dict]:
    return [
        {"role": "system", "content": GROUNDED.format(context=context)},
        {"role": "user", "content": f"Fragment do przykładu: {FEW_SHOT_CONTEXT}\n\nPytanie: {FEW_SHOT_QUESTION}"},
        {"role": "assistant", "content": json.dumps(FEW_SHOT_REPLY, ensure_ascii=False)},
        {"role": "user", "content": f"Pytanie: {question}"},
    ]


def plain_messages(question: str) -> list[dict]:
    return [{"role": "system", "content": PLAIN}, {"role": "user", "content": question}]


def image_messages(question: str, text: str) -> list[dict]:
    return [{"role": "system", "content": ABOUT_IMAGE.format(text=text)}, {"role": "user", "content": question}]


def files_messages(files: str, history: list[dict], question: str) -> list[dict]:
    return [
        {"role": "system", "content": FILES.format(files=files)},
        {"role": "user", "content": FILES_EXAMPLE_QUESTION},
        {"role": "assistant", "content": FILES_EXAMPLE_ANSWER},
        *history,
        {"role": "user", "content": question},
    ]
