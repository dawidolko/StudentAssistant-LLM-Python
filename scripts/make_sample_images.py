"""
Generates the six sample images in data/images with Pillow: a timetable, an exam notice, the dean's office hours, a
grant poster, a floor plan with room numbers and a handwritten-looking note. Drawing them keeps the project free of
other people's photos. Arial is used on macOS and Windows, DejaVu Sans on Linux; the note uses a handwriting font
when the system has one.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "images"
SANS = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
]
BOLD = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
HAND = ["/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf", "C:/Windows/Fonts/segoepr.ttf"]


def font(size: int, kind: list[str] = SANS) -> ImageFont.FreeTypeFont:
    for path in kind + SANS:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def timetable() -> Image.Image:
    image = Image.new("RGB", (1000, 560), "white")
    draw = ImageDraw.Draw(image)
    draw.text((30, 20), "Plan zajęć – Informatyka, II rok, semestr zimowy", font=font(30, BOLD), fill="#1e293b")
    days = ["Godzina", "Poniedziałek", "Wtorek", "Środa", "Czwartek"]
    rows = [
        ["8:00–9:30", "Bazy danych (W) s. 101", "Sieci komputerowe (L) s. 214", "", "Analiza matematyczna (W) s. 12"],
        ["9:45–11:15", "Bazy danych (L) s. 210", "", "Programowanie w Pythonie (L) s. 205", "Analiza (Ćw) s. 12"],
        ["11:30–13:00", "", "Sieci komputerowe (W) s. 101", "Język angielski s. 7", ""],
        ["13:15–14:45", "Systemy operacyjne (W) s. 101", "Systemy operacyjne (L) s. 214", "", "WF – hala sportowa"],
    ]
    widths = [130, 215, 215, 215, 195]
    y = 80
    for line in [days, *rows]:
        x = 20
        for index, cell in enumerate(line):
            draw.rectangle(
                (x, y, x + widths[index], y + 100 if line is not days else y + 44),
                outline="#94a3b8",
                width=2,
                fill="#e0e7ff" if line is days else "white",
            )
            words, row_text, out = cell.split(), "", []
            for word in words:
                if draw.textlength(f"{row_text} {word}", font=font(19)) > widths[index] - 14:
                    out.append(row_text)
                    row_text = word
                else:
                    row_text = f"{row_text} {word}".strip()
            out.append(row_text)
            for number, text in enumerate(out):
                draw.text(
                    (x + 7, y + 8 + number * 24), text, font=font(19, BOLD if line is days else SANS), fill="#111827"
                )
            x += widths[index]
        y += 44 if line is days else 100
    return image


def notice(title: str, lines: list[str], accent: str, size=(900, 600)) -> Image.Image:
    image = Image.new("RGB", size, "#fdfbf6")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, size[0], 90), fill=accent)
    draw.text((40, 25), title, font=font(38, BOLD), fill="white")
    y = 130
    for line in lines:
        draw.text((40, y), line, font=font(26), fill="#1f2937")
        y += 44
    return image


def floor_plan() -> Image.Image:
    image = Image.new("RGB", (1000, 560), "#f8fafc")
    draw = ImageDraw.Draw(image)
    draw.text((30, 20), "Budynek A – parter", font=font(30, BOLD), fill="#0f172a")
    rooms = [
        ((40, 90, 300, 260), "Dziekanat\npok. A-012"),
        ((300, 90, 560, 260), "Sala wykładowa\nA-101"),
        ((560, 90, 820, 260), "Biblioteka\nA-020"),
        ((40, 360, 300, 520), "Portiernia"),
        ((300, 360, 560, 520), "Laboratorium\nA-014"),
        ((560, 360, 820, 520), "Biuro Erasmus+\nA-016"),
    ]
    for box, label in rooms:
        draw.rectangle(box, outline="#334155", width=4, fill="white")
        draw.multiline_text((box[0] + 20, box[1] + 50), label, font=font(24, BOLD), fill="#1e3a8a", spacing=8)
    draw.rectangle((40, 260, 960, 360), fill="#e2e8f0")
    draw.text((380, 295), "korytarz  →  wyjście / schody", font=font(22), fill="#475569")
    draw.rectangle((820, 90, 960, 520), outline="#334155", width=4, fill="#fef3c7")
    draw.multiline_text((838, 270), "Wejście\ngłówne", font=font(22, BOLD), fill="#92400e", spacing=6)
    return image


def handwritten() -> Image.Image:
    image = Image.new("RGB", (900, 600), "#fffbea")
    draw = ImageDraw.Draw(image)
    for y in range(90, 600, 48):
        draw.line((0, y, 900, y), fill="#bfdbfe", width=2)
    draw.line((80, 0, 80, 600), fill="#fca5a5", width=2)
    lines = [
        "Na jutro:",
        "– oddać sprawozdanie z baz danych",
        "  (do 23:59 przez Moodle!)",
        "– kolokwium z sieci przesunięte",
        "  na piątek, sala 214, 10:00",
        "– zapytać w dziekanacie o IOS",
        "– kupić hologram do legitymacji",
    ]
    for index, line in enumerate(lines):
        draw.text((100, 50 + index * 48), line, font=font(34, HAND), fill="#1e3a8a")
    return image.rotate(-1.5, expand=False, fillcolor="#fffbea").filter(ImageFilter.GaussianBlur(0.4))


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    images = {
        "plan_zajec.png": timetable(),
        "ogloszenie_egzamin.png": notice(
            "OGŁOSZENIE – egzamin poprawkowy",
            [
                "Przedmiot: Analiza matematyczna I",
                "Prowadzący: dr Jan Przykładowy",
                "Termin: 26 lutego, godz. 10:00",
                "Sala: A-101 (budynek A, parter)",
                "Proszę zabrać legitymację studencką.",
                "Zapisy w USOS-P do 22 lutego.",
            ],
            "#b91c1c",
        ),
        "godziny_dziekanatu.png": notice(
            "Dziekanat – godziny przyjęć",
            [
                "Poniedziałek – czwartek: 9:00–14:00",
                "Piątek: nieczynne dla studentów",
                "Pokój A-012, budynek A",
                "dziekanat@akademia-przykladowa.example",
                "Przerwa świąteczna: 23 grudnia – 2 stycznia",
            ],
            "#1d4ed8",
        ),
        "plakat_stypendium.png": notice(
            "Stypendium rektora 2027/2028",
            [
                "Dla 10% najlepszych studentów kierunku",
                "Średnia ocen co najmniej 4,5",
                "lub osiągnięcia naukowe, artystyczne, sportowe",
                "Od 800 do 1400 zł miesięcznie, przez 9 miesięcy",
                "Wnioski w USOS-P do 10 października",
            ],
            "#047857",
        ),
        "plan_budynku.png": floor_plan(),
        "notatka_odreczna.png": handwritten(),
    }
    for name, image in images.items():
        image.save(OUTPUT / name)
    print(f"{len(images)} images in {OUTPUT}")


if __name__ == "__main__":
    main()
