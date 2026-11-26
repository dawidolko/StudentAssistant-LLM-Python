"""
HTML pieces shared by the views: the top bar with the crest, the view headings, the chat reply of the Ask view
(citations become numbered footnotes, the paragraphs fold under "Sources"), the answer card of the Image view, the
statistics tiles and the paragraph list. Their own labels carry both interface languages (see i18n.py). All text that
comes from a model, a file or a user is escaped. Files a visitor downloads go to a fresh random folder per request, so
two people using the app at once never see or overwrite each other's results.
"""

import re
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


CREST = (
    '<svg class="crest" viewBox="0 0 40 46" width="30" height="35" aria-hidden="true">'
    '<path d="M20 2 37 8v14c0 11-8 19-17 22C11 41 3 33 3 22V8Z" fill="#1e3a5f" stroke="#d4a13a" stroke-width="2"/>'
    '<path d="M10.5 17c4-2 7.5-1.5 9.5.5 2-2 5.5-2.5 9.5-.5v12c-4-1.5-7.5-1-9.5 1-2-2-5.5-2.5-9.5-1Z" fill="#f7f5ef"/>'
    '<path d="M20 17.5V30" stroke="#1e3a5f" stroke-width="1.2"/><circle cx="20" cy="10.5" r="1.8" fill="#d4a13a"/>'
    "</svg>"
)

FOOTNOTE = re.compile(r"\[(§[\d.]+(?:\s*,\s*§?[\d.]+)*)\]")


def topbar(models: list[tuple[str, str]], missing: list[str] | None, paragraphs: int) -> str:
    names = " · ".join(escape(short_name(name)) for _, name in models)
    if missing is None:
        status = f'<span class="dot down"></span>{both("status.down")}'
    elif missing:
        status = f'<span class="dot warn"></span>{both("status.missing")}: {escape(", ".join(missing))}'
    else:
        status = f'<span class="dot up"></span>{both("status.up")}'
    return (
        f'<div class="topbar">{CREST}<div class="brand"><span class="brand-name">Akademia Przykładowa</span>'
        f'<span class="brand-sep">·</span><span class="brand-sub">{both("brand")}</span></div>'
        f'<p class="status-quiet">{status}<span class="sep">|</span>{names}<span class="sep">|</span>'
        f"{both('status.paragraphs', paragraphs=paragraphs)}</p></div>"
    )


def view_head(title: str, lead: str, **values) -> str:
    return f'<div class="view-head"><h2>{both(title)}</h2><p>{both(lead, **values)}</p></div>'


def reply_html(answer: Answer, knowledge: KnowledgeBase) -> str:
    if answer.mode == "rag":
        kind, tag = ("rag", "card.rag") if answer.supported else ("withheld", "card.withheld")
    else:
        kind, tag = "plain", "card.plain"
    cited = [source for source in answer.sources if source in knowledge]
    numbers = {source: index for index, source in enumerate(cited, start=1)}

    def footnote(match: re.Match) -> str:
        ids = ["§" + part.strip().lstrip("§") for part in match.group(1).split(",")]
        marks = [f'<sup class="fn">{numbers[item]}</sup>' for item in ids if item in numbers]
        return "".join(marks) if len(marks) == len(ids) else match.group(0)

    body = FOOTNOTE.sub(footnote, escape(answer.text)).replace("\n", "<br>")
    parts = [f'<div class="reply {kind}"><p class="reply-text">{body}</p>']
    if cited:
        items = "".join(
            f"<li><b>{escape(item)} {escape(knowledge.get(item).title)}</b> <small>{escape(knowledge.get(item).source)}"
            f"</small><span>{escape(knowledge.get(item).text)}</span></li>"
            for item in cited
        )
        parts.append(
            f'<details class="sources"><summary>{both("card.sources")} ({len(cited)})</summary><ol>{items}</ol>'
            "</details>"
        )
    if answer.note:
        parts.append(f'<p class="reply-note">{escape(answer.note)}</p>')
    model = " + ".join(short_name(part.strip()) for part in answer.model.split("+"))
    found = ", ".join(escape(item) for item in answer.retrieved)
    meta = f"{escape(model)} · {answer.latency_s:.1f} s"
    if found:
        meta += f" · {both('card.retrieved')}: {found}"
    parts.append(f'<p class="reply-meta"><span class="tag">{both(tag)}</span><span>{meta}</span></p></div>')
    return "".join(parts)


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
