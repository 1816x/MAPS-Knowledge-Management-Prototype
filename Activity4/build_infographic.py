"""Build a precise editorial infographic from the verified evaluation counts."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE / "assets/fonts"
REG = str(FONT_DIR / "Outfit-Regular.ttf")
SEM = str(FONT_DIR / "Outfit-SemiBold.ttf")
W, H = 1800, 1120
ink, muted, teal, orange, bg = "#213036", "#53656A", "#147C7B", "#B76A43", "#F8F7F3"


def font(size: int, bold: bool = False):
    return ImageFont.truetype(SEM if bold else REG, size)


def main() -> None:
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((90, 78, 100, 250), fill=teal)
    d.text((140, 84), "EVALUATING SEARCH", font=font(26, True), fill=teal)
    d.text((140, 125), "From results to decisions", font=font(67, True), fill=ink)
    d.text((140, 218), "Aster Systems  /  IR-01  /  Top-5  /  37 eligible documents",
           font=font(28), fill=muted)
    d.line((140, 285, 1660, 285), fill="#CAD8D4", width=3)

    # Exact counts and rates from the fixed judgment set.
    metrics = [
        (".60", "PRECISION", "3 of 5 useful results", "Two clicks may lead to another issue.", teal),
        (".75", "RECALL", "3 of 4 useful documents", "Recovery guide TG-01 was missed.", orange),
        (".667", "F1-SCORE", "Balance of both", "One number cannot replace diagnosis.", ink),
    ]
    x_positions = [140, 665, 1190]
    for x, (value, label, line1, line2, color) in zip(x_positions, metrics):
        d.text((x, 325), value, font=font(86, True), fill=color)
        d.text((x, 435), label, font=font(24, True), fill=ink)
        d.text((x, 485), line1, font=font(26), fill=ink)
        d.text((x, 530), line2, font=font(22), fill=muted)
    d.line((140, 600, 1660, 600), fill="#CAD8D4", width=3)

    d.text((140, 642), "WHAT CHANGES IN THE ORGANIZATION", font=font(27, True), fill=teal)
    decisions = [
        ("01", "Support", "Filters alert and export tickets", "that do not describe this fault."),
        ("02", "Operations", "Finds recovery runbook TG-01 before", "repeating diagnosis or improvising."),
        ("03", "Knowledge management", "Labels and a fresh evaluation show", "whether the adjustment worked."),
    ]
    for i, (num, area, line1, line2) in enumerate(decisions):
        y = 705 + i * 96
        d.text((140, y), num, font=font(27, True), fill=orange)
        d.text((222, y), area, font=font(28, True), fill=ink)
        d.text((715, y - 8), line1, font=font(25), fill=ink)
        d.text((715, y + 29), line2, font=font(25), fill=ink)
    d.line((140, 1028, 1660, 1028), fill="#CAD8D4", width=2)
    d.text((140, 1050), "Label  →  Measure  →  Review false positives and misses  →  Adjust  →  Repeat",
           font=font(24, True), fill=teal)
    out = HERE / "evidencias" / "infografia_valor_organizacional.png"
    out.parent.mkdir(exist_ok=True)
    im.save(out)
    print(out)


if __name__ == "__main__":
    main()
