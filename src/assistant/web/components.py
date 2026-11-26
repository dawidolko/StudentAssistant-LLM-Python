"""
HTML pieces shared by the tabs: the header, the answer card with its cited paragraphs, the statistics tiles and the
paragraph list. Their own labels carry both interface languages (see i18n.py). All text that comes from a model, a
file or a user is escaped. Files a visitor downloads go to a fresh random folder per request, so two people using
the app at once never see or overwrite each other's results.
"""

from html import escape
from pathlib import Path
from uuid import uuid4

from assistant.knowledge import KnowledgeBase, Paragraph
from assistant.schema import Answer
from assistant.web.i18n import both


def private_folder(output_dir: Path) -> Path:
    folder = output_dir / "web" / uuid4().hex
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def short_name(model: str) -> str:
    name = model.split("/")[-1]
    return name.replace("-Instruct-GGUF", "").split(":Q")[0]


def header(models: list[tuple[str, str]], missing: list[str] | None, paragraphs: int) -> str:
    chips = "".join(
        f'<span class="chip model"><small>{both(f"role.{role}")}</small>{escape(short_name(name))}</span>'
        for role, name in models
    )
    if missing is None:
        status = f'<span class="status down">{both("hero.down")}</span>'
    elif missing:
        status = f'<span class="status warn">{both("hero.missing")}: {escape(", ".join(missing))}</span>'
    else:
        status = f'<span class="status up">{both("hero.up")}</span>'
    return (
        f'<div class="hero"><div class="hero-text"><h1>Student Assistant</h1>'
        f"<p>{both('hero.text', paragraphs=paragraphs)}</p></div>"
        f'<div class="hero-side">{status}<div class="chips">{chips}</div></div></div>'
    )


def answer_card(answer: Answer, knowledge: KnowledgeBase | None = None) -> str:
    if answer.mode == "rag":
        kind, badge = ("rag", "card.rag") if answer.supported else ("withheld", "card.withheld")
    elif answer.mode == "image":
        kind, badge = "image", "card.image"
    else:
        kind, badge = "plain", "card.plain"
    model = " + ".join(short_name(part.strip()) for part in answer.model.split("+"))
    parts = [
        f'<div class="answer {kind}"><div class="answer-head"><span class="badge">{both(badge)}</span>'
        f'<span class="meta">{escape(model)} · {escape(answer.mode)} · {answer.latency_s:.1f} s</span></div>',
        f'<p class="question">{escape(answer.question)}</p>',
    ]
    if answer.read_text is not None:
        parts.append(
            f'<div class="read"><span class="label">{both("card.read")}</span><p>{escape(answer.read_text)}</p></div>'
        )
    parts.append(f'<p class="text">{escape(answer.text)}</p>')
    if answer.mode == "rag" and knowledge is not None:
        for source in answer.sources:
            if source in knowledge:
                paragraph = knowledge.get(source)
                parts.append(
                    f'<div class="cited"><span class="label">{both("card.cited")} · {escape(paragraph.source)}</span>'
                    f"<b>{escape(paragraph.id)} {escape(paragraph.title)}</b><p>{escape(paragraph.text)}</p></div>"
                )
        found = "".join(f'<span class="chip ghost">{escape(item)}</span>' for item in answer.retrieved)
        parts.append(f'<div class="retrieved"><span class="label">{both("card.retrieved")}</span>{found}</div>')
    if answer.note:
        parts.append(f'<p class="note">{escape(answer.note)}</p>')
    parts.append("</div>")
    return "".join(parts)


def tiles(values: list[tuple[str, str]]) -> str:
    body = "".join(
        f'<div class="tile"><b>{escape(str(value))}</b><span>{both(key)}</span></div>' for key, value in values
    )
    return f'<div class="tiles">{body}</div>'


def paragraphs_html(paragraphs: list[Paragraph]) -> str:
    return "".join(
        f'<div class="paragraph"><b>{escape(p.id)} {escape(p.title)}</b> <small>· {escape(p.source)}</small>'
        f"<p>{escape(p.text)}</p></div>"
        for p in paragraphs
    )
