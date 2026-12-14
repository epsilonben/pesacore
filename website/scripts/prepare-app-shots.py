"""Prepare blurred app screenshots + PDF ticket image for the public website."""
from __future__ import annotations

from pathlib import Path

import fitz
from PIL import Image, ImageEnhance, ImageFilter

ASSETS = Path(r"C:\Users\EPSILON\.cursor\projects\c-Users-EPSILON-Desktop-dev-pesago\assets")
PDF = Path(
    r"C:\Users\EPSILON\.cursor\projects\c-Users-EPSILON-Desktop-dev-pesago\attachments"
    r"\b1dd5002-bb77-42d3-a212-226e12bfed94\ticket_pesee_PES-260129-0952-91.pdf"
)
OUT = Path(r"C:\Users\EPSILON\Desktop\dev\pesago\website\public\images\app")
OUT.mkdir(parents=True, exist_ok=True)


def blur_boxes(img: Image.Image, boxes: list[tuple[float, float, float, float]], radius: int = 22) -> Image.Image:
    w, h = img.size
    out = img.copy()
    for x0, y0, x1, y1 in boxes:
        left, top, right, bottom = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
        left, top = max(0, left), max(0, top)
        right, bottom = min(w, right), min(h, bottom)
        if right <= left or bottom <= top:
            continue
        region = out.crop((left, top, right, bottom)).filter(ImageFilter.GaussianBlur(radius=radius))
        frost = Image.new("RGBA", region.size, (243, 246, 245, 90))
        region = Image.alpha_composite(region.convert("RGBA"), frost).convert("RGB")
        out.paste(region, (left, top))
    return out


def soften(img: Image.Image) -> Image.Image:
    return ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.03)).enhance(1.04)


def save(img: Image.Image, stem: str, max_w: int = 1600) -> None:
    if img.width > max_w:
        ratio = max_w / img.width
        img = img.resize((max_w, int(img.height * ratio)), Image.Resampling.LANCZOS)
    img = soften(img)
    img.save(OUT / f"{stem}.png", optimize=True)
    img.save(OUT / f"{stem}.webp", quality=84, method=6)
    print("wrote", stem, img.size)


def convert_pdf_ticket() -> None:
    doc = fitz.open(PDF)
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    img = blur_boxes(
        img,
        [
            (0.05, 0.08, 0.95, 0.20),  # company / code / campaign
            (0.05, 0.20, 0.95, 0.42),  # supplier / parties
            (0.05, 0.42, 0.95, 0.72),  # weights
            (0.05, 0.72, 0.95, 0.88),  # signatures / footer ids
        ],
        radius=20,
    )
    pad = 32
    canvas = Image.new("RGB", (img.width + pad * 2, img.height + pad * 2), (243, 246, 245))
    canvas.paste(img, (pad, pad))
    save(canvas, "shot-ticket-pesee", max_w=1100)
    doc.close()


def process(name: str, file: str, boxes: list[tuple[float, float, float, float]], crop_bottom: float = 0.93) -> None:
    img = Image.open(ASSETS / file).convert("RGB")
    w, h = img.size
    img = img.crop((0, 0, w, int(h * crop_bottom)))
    img = blur_boxes(img, boxes, radius=20)
    save(img, name)


def main() -> None:
    convert_pdf_ticket()

    process(
        "shot-dashboard",
        "dashbord_-e8fb5373-ce2a-4ecf-9699-3c4ca4ffb9e7.png",
        [
            (0.12, 0.05, 0.70, 0.105),  # tenant/site
            (0.72, 0.34, 0.98, 0.48),  # alertes chiffres
            (0.18, 0.52, 0.98, 0.92),  # tables ops/mouvements
        ],
    )

    process(
        "shot-stocks",
        "stockpng-bd0970f1-7ada-40d5-88df-5c91923614ab.png",
        [
            (0.12, 0.05, 0.70, 0.105),
            (0.18, 0.26, 0.98, 0.40),
            (0.18, 0.40, 0.98, 0.70),
            (0.18, 0.72, 0.98, 0.92),
        ],
    )

    process(
        "shot-mouvements",
        "stock2-e66624c9-89e9-4e03-9511-29ce94c3975a.png",
        [
            (0.12, 0.05, 0.70, 0.105),
            (0.18, 0.28, 0.98, 0.55),
            (0.18, 0.56, 0.98, 0.92),
        ],
    )

    process(
        "shot-pesee",
        "pesee-f8b88c53-a659-48d3-a696-789f2b8e922f.png",
        [
            (0.12, 0.05, 0.70, 0.105),
            (0.70, 0.12, 0.98, 0.20),
            (0.18, 0.24, 0.98, 0.60),
            (0.52, 0.60, 0.98, 0.90),
        ],
    )

    process(
        "shot-historique",
        "historique-38315437-3d8a-4e0c-858b-d314d276935f.png",
        [
            (0.12, 0.05, 0.70, 0.105),
            (0.18, 0.26, 0.98, 0.92),
        ],
    )

    print("done ->", OUT)


if __name__ == "__main__":
    main()
