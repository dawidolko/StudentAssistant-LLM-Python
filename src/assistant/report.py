"""
SVG charts written by the app: a horizontal bar chart of counts (files cited in a chat, paragraphs cited in RAG
answers) and the grouped bars of the evaluation. matplotlib runs headless, so the same code works in Docker. The
colours follow the navy and amber of the web app.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY = "#1e3a5f"
PALETTE = ["#d4a13a", NAVY, "#7a8ca5", "#b5523b"]


def save_chart_counts(counts: dict[str, int], path: Path, title: str, unit: str) -> Path:
    names = list(counts) or ["(none)"]
    values = [counts.get(name, 0) for name in names]
    figure, axis = plt.subplots(figsize=(8, max(2.2, 0.55 * len(names) + 1)))
    bars = axis.barh(names, values, color=NAVY)
    axis.invert_yaxis()
    axis.set_xlabel(unit)
    axis.set_title(title)
    axis.xaxis.get_major_locator().set_params(integer=True)
    axis.spines[["top", "right"]].set_visible(False)
    for bar, value in zip(bars, values, strict=True):
        axis.annotate(
            f"{value}",
            (bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(4, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
        )
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, format=path.suffix.lstrip(".") or "svg")
    plt.close(figure)
    return path


def save_grouped(rows: dict[str, dict[str, float]], path: Path, title: str) -> Path:
    variants = list(rows)
    metrics = list(next(iter(rows.values())))
    figure, axis = plt.subplots(figsize=(9, 4))
    width = 0.8 / len(variants)
    for offset, variant in enumerate(variants):
        positions = [index + offset * width for index in range(len(metrics))]
        axis.bar(
            positions,
            [rows[variant][metric] for metric in metrics],
            width,
            label=variant,
            color=PALETTE[offset % len(PALETTE)],
        )
    axis.set_xticks([index + width * (len(variants) - 1) / 2 for index in range(len(metrics))], metrics)
    axis.set_ylim(0, 1.05)
    axis.set_title(title)
    axis.legend(fontsize=9)
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path)
    plt.close(figure)
    return path
