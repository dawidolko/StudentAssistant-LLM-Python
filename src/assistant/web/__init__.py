"""
The Gradio web app of the fictional Akademia Przykładowa. A slim top bar carries the crest, the name and a quiet
status line (models in use, whether Ollama answers); a left sidebar lists the six views and holds the PL / EN and
light / dark switches. Each view lives in its own module in web/views and gets the shared Assistant. Switching views
only flips an attribute on <body> in the browser, so the page never waits for the server and no layout jumps. The
chosen view, language and theme are kept in localStorage, and the page still works when storage is blocked.
"""

from functools import partial
from pathlib import Path

import gradio as gr

from assistant.service import Assistant
from assistant.web.components import topbar
from assistant.web.i18n import DEFAULT, Translator, both, text
from assistant.web.views import NAMES, ask, batch, chat, evaluation, image, knowledge

STYLE = Path(__file__).with_name("style.css")

SET_LANGUAGE = """(lang) => {
  document.body.classList.toggle('lang-en', lang === 'en');
  document.querySelectorAll('#settings .lang').forEach((b) => b.classList.toggle('active', b.id === 'lang-' + lang));
  try { localStorage.setItem('sa-lang', lang); } catch (e) {}
  return lang;
}"""

TOGGLE_THEME = """() => {
  const dark = document.body.classList.toggle('dark');
  try { localStorage.setItem('sa-theme', dark ? 'dark' : 'light'); } catch (e) {}
}"""

SHOW_VIEW = """(name) => {
  document.body.dataset.view = name;
  document.querySelectorAll('#nav .nav-item').forEach((b) => b.classList.toggle('active', b.id === 'nav-' + name));
  try { localStorage.setItem('sa-view', name); } catch (e) {}
  window.scrollTo({ top: 0 });
}"""

RESTORE = (
    "() => {\n"
    "  let lang = 'pl', theme = null, view = 'ask';\n"
    "  try {\n"
    "    lang = localStorage.getItem('sa-lang') || 'pl';\n"
    "    theme = localStorage.getItem('sa-theme');\n"
    "    view = localStorage.getItem('sa-view') || 'ask';\n"
    "  } catch (e) {}\n"
    "  if (theme) document.body.classList.toggle('dark', theme === 'dark');\n"
    f"  ({SHOW_VIEW})(view);\n"
    f"  return ({SET_LANGUAGE})(lang);\n"
    "}"
)


def ollama_status(assistant: Assistant) -> list[str] | None:
    try:
        return assistant.llm.missing_models()
    except Exception:
        return None


def build(assistant: Assistant | None = None) -> gr.Blocks:
    assistant = assistant or Assistant()
    settings = assistant.settings
    models = [("chat", settings.chat_model), ("vision", settings.vision_model), ("embed", settings.embed_model)]
    t = Translator()
    with gr.Blocks(title="Asystent studenta · Akademia Przykładowa") as app:
        language = gr.Textbox(value="pl", visible=False)
        with gr.Sidebar(open=True, width=244, elem_id="sidebar"):
            gr.HTML(f'<p class="side-label">{both("nav.sections")}</p>')
            with gr.Column(elem_id="nav"):
                for name in NAMES:
                    item = t.bind(
                        gr.Button(
                            text(DEFAULT, f"tab.{name}"),
                            elem_id=f"nav-{name}",
                            elem_classes=["nav-item", "active"] if name == "ask" else ["nav-item"],
                        ),
                        f"tab.{name}",
                        "value",
                    )
                    item.click(None, js=f"() => ({SHOW_VIEW})('{name}')")
            gr.HTML(f'<p class="side-label">{both("nav.interface")}</p>')
            with gr.Row(elem_id="settings"):
                polish = gr.Button("PL", size="sm", elem_id="lang-pl", elem_classes=["lang", "active"])
                english = gr.Button("EN", size="sm", elem_id="lang-en", elem_classes=["lang"])
            theme = t.bind(gr.Button(text(DEFAULT, "theme"), size="sm", elem_id="theme"), "theme", "value")
        gr.HTML(topbar(models, ollama_status(assistant), len(assistant.knowledge)))
        for view in (ask, image, batch, chat, knowledge, evaluation):
            view.build(assistant, t)
        for button, lang in ((polish, "pl"), (english, "en")):
            button.click(
                partial(t.updates, lang),
                None,
                t.components,
                js=f"() => {{ ({SET_LANGUAGE})('{lang}'); }}",
                show_progress="hidden",
            )
        theme.click(None, js=TOGGLE_THEME)
        app.load(t.restore, language, t.components, js=RESTORE, show_progress="hidden")
    return app


NAVY = gr.themes.Color(
    c50="#eef3f9",
    c100="#d9e3f0",
    c200="#b6c8e0",
    c300="#8aa6cb",
    c400="#5d81b0",
    c500="#3d6393",
    c600="#2c4d78",
    c700="#1e3a5f",
    c800="#172e4c",
    c900="#11223a",
    c950="#0b1727",
    name="navy",
)


def launch_options() -> dict:
    theme = gr.themes.Base(
        primary_hue=NAVY,
        secondary_hue="amber",
        neutral_hue="stone",
        font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
        font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "monospace"],
        radius_size="sm",
    ).set(
        body_background_fill="#f7f5ef",
        body_text_color="#1f2a37",
        body_text_color_subdued="#6b6556",
        background_fill_primary="#f7f5ef",
        background_fill_secondary="#efebe1",
        border_color_primary="#ddd5c4",
        block_background_fill="#fffdf8",
        block_border_width="1px",
        block_border_color="#ddd5c4",
        block_shadow="none",
        block_label_background_fill="#fffdf8",
        block_label_text_color="#1e3a5f",
        block_label_border_width="0px",
        block_title_text_color="#1e3a5f",
        panel_background_fill="#fffdf8",
        input_background_fill="#fffdf8",
        input_border_color="#cfc5b1",
        input_shadow="none",
        color_accent="#c8902a",
        color_accent_soft="#f4e4c1",
        link_text_color="#1e3a5f",
        checkbox_label_background_fill="#fffdf8",
        checkbox_label_background_fill_selected="#1e3a5f",
        checkbox_label_text_color_selected="#ffffff",
        checkbox_label_border_color="#cfc5b1",
        checkbox_background_color_selected="#1e3a5f",
        checkbox_border_color_selected="#1e3a5f",
        slider_color="#1e3a5f",
        button_primary_background_fill="#1e3a5f",
        button_primary_background_fill_hover="#2c4d78",
        button_primary_text_color="#ffffff",
        button_primary_shadow="none",
        button_secondary_background_fill="transparent",
        button_secondary_background_fill_hover="#efe8d8",
        button_secondary_border_color="#cfc5b1",
        button_secondary_text_color="#1e3a5f",
        button_secondary_shadow="none",
        button_border_width="1px",
        body_background_fill_dark="#0d1726",
        body_text_color_dark="#e6e9ef",
        body_text_color_subdued_dark="#9aa7bb",
        background_fill_primary_dark="#0d1726",
        background_fill_secondary_dark="#13213a",
        border_color_primary_dark="#25395c",
        block_background_fill_dark="#111e35",
        block_border_color_dark="#25395c",
        block_label_background_fill_dark="#111e35",
        block_label_text_color_dark="#e0a43a",
        block_title_text_color_dark="#e0a43a",
        panel_background_fill_dark="#111e35",
        input_background_fill_dark="#0f1a2e",
        input_border_color_dark="#2c4166",
        color_accent_soft_dark="#2a3550",
        link_text_color_dark="#e0a43a",
        checkbox_label_background_fill_dark="#111e35",
        checkbox_label_background_fill_selected_dark="#e0a43a",
        checkbox_label_text_color_selected_dark="#0d1726",
        checkbox_label_border_color_dark="#2c4166",
        checkbox_background_color_selected_dark="#e0a43a",
        checkbox_border_color_selected_dark="#e0a43a",
        slider_color_dark="#e0a43a",
        button_primary_background_fill_dark="#e0a43a",
        button_primary_background_fill_hover_dark="#ebb75a",
        button_primary_text_color_dark="#0d1726",
        button_secondary_background_fill_dark="transparent",
        button_secondary_background_fill_hover_dark="#1a2a47",
        button_secondary_border_color_dark="#2c4166",
        button_secondary_text_color_dark="#e6e9ef",
    )
    return {"theme": theme, "css": STYLE.read_text(encoding="utf-8"), "footer_links": []}
