import io
import os

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURAS_DIR = os.path.join(BASE_DIR, "figuras")
LOGO_PRETA_PATH = os.path.join(FIGURAS_DIR, "logo_preto_branco.png")

LABEL_DPI = 300
MM_PER_INCH = 25.4
LABEL_WIDTH_MM = 62
LABEL_HEIGHT_MM = 29
LABEL_WIDTH_PX = round((LABEL_WIDTH_MM / MM_PER_INCH) * LABEL_DPI)
LABEL_HEIGHT_PX = round((LABEL_HEIGHT_MM / MM_PER_INCH) * LABEL_DPI)


def _mm(value: float) -> int:
    return round((value / MM_PER_INCH) * LABEL_DPI)


def _pt(value: float) -> int:
    return round((value / 72) * LABEL_DPI)


def _font(size: int, bold: bool = False):
    candidates = ["arialbd.ttf", "Arial Bold.ttf"] if bold else ["arial.ttf", "Arial.ttf"]
    candidates += ["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except IOError:
            continue
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int, max_lines: int):
    words = (text or "").strip().split()
    if not words:
        return []

    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if _text_size(draw, candidate, font)[0] <= max_width:
            current = candidate
            continue

        if current:
            lines.append(current)
        current = word
        if len(lines) == max_lines:
            break

    if current and len(lines) < max_lines:
        lines.append(current)

    if len(lines) == max_lines and len(" ".join(lines).split()) < len(words):
        last = lines[-1]
        while last and _text_size(draw, f"{last}...", font)[0] > max_width:
            last = last[:-1].rstrip()
        lines[-1] = f"{last}..." if last else "..."

    return lines


def _fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int, bold: bool = False):
    for size in range(start_size, min_size - 1, -2):
        font = _font(size, bold=bold)
        if _text_size(draw, text, font)[0] <= max_width:
            return font
    return _font(min_size, bold=bold)


def _ellipsize_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> str:
    clean_text = " ".join((text or "").strip().split())
    if not clean_text or _text_size(draw, clean_text, font)[0] <= max_width:
        return clean_text

    ellipsis = "..."
    while clean_text and _text_size(draw, f"{clean_text}{ellipsis}", font)[0] > max_width:
        clean_text = clean_text[:-1].rstrip()
    return f"{clean_text}{ellipsis}" if clean_text else ellipsis


def _fit_line(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_pt: float, min_pt: float, bold: bool = False):
    font = _fit_font(draw, text, max_width, _pt(start_pt), _pt(min_pt), bold=bold)
    return _ellipsize_text(draw, text, font, max_width), font


def _wrap_and_fit_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int, max_lines: int):
    return [_ellipsize_text(draw, line, font, max_width) for line in _wrap_text(draw, text, font, max_width, max_lines)]


def _scaled_text_layout(draw: ImageDraw.ImageDraw, items, max_height: int):
    scale = 1.0
    best_layout = []
    while scale >= 0.58:
        gap = max(_mm(0.55), round(_mm(1.05) * scale))
        layout = []
        total_height = 0

        for item in items:
            font = _font(_pt(item["pt"] * scale), bold=item["bold"])
            lines = _wrap_and_fit_lines(draw, item["text"], font, item["width"], item["max_lines"])
            for line in lines:
                _, line_height = _text_size(draw, line, font)
                layout.append((line, font, item["fill"], line_height))
                total_height += line_height

        if layout:
            total_height += gap * (len(layout) - 1)
        best_layout = [(line, font, fill, line_height, gap) for line, font, fill, line_height in layout]
        if total_height <= max_height:
            return best_layout
        scale -= 0.03

    return best_layout


def _draw_left_lines(draw, lines, x, y, font, fill, line_gap=8):
    for line in lines:
        _, height = _text_size(draw, line, font)
        draw.text((x, y), line, fill=fill, font=font)
        y += height + line_gap
    return y


def _paste_logo_bottom_right(img: Image.Image, draw: ImageDraw.ImageDraw):
    logo_max_w = _mm(8.8)
    logo_max_h = _mm(10.8)
    margin_right = _mm(3.1)
    margin_bottom = _mm(2.8)

    if os.path.exists(LOGO_PRETA_PATH):
        source = Image.open(LOGO_PRETA_PATH).convert("RGBA")
        alpha = source.getchannel("A")
        grayscale = source.convert("LA").getchannel("L")
        if alpha.getextrema() == (255, 255):
            alpha = Image.eval(grayscale, lambda pixel: 0 if pixel > 245 else 255)
        logo = Image.merge("RGBA", (grayscale, grayscale, grayscale, alpha))
        logo.thumbnail((logo_max_w, logo_max_h), Image.LANCZOS)
        x = LABEL_WIDTH_PX - margin_right - logo.width
        y = LABEL_HEIGHT_PX - margin_bottom - logo.height
        img.paste(logo, (x, y), logo)
        return

    fallback_font = _font(_pt(3.2), bold=True)
    text = "VILLA"
    width, height = _text_size(draw, text, fallback_font)
    x = LABEL_WIDTH_PX - margin_right - width
    y = LABEL_HEIGHT_PX - margin_bottom - height
    draw.text((x, y), text, fill=(0, 0, 0, 255), font=fallback_font)


def gerar_credencial(nome: str, instituicao: str, cidade: str, pais: str, estado: str = "") -> bytes:
    """Gera uma etiqueta PNG 62 mm x 29 mm com fundo transparente."""
    img = Image.new("RGBA", (LABEL_WIDTH_PX, LABEL_HEIGHT_PX), color=(255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    text_left = _mm(3.2)
    text_right = _mm(3.2)
    logo_reserved_width = _mm(8.8 + 3.1 + 1)
    full_text_width = LABEL_WIDTH_PX - text_left - text_right
    lower_text_width = LABEL_WIDTH_PX - text_left - logo_reserved_width

    _paste_logo_bottom_right(img, draw)

    del estado
    nome_text = (nome or "").strip()
    instituicao_text = (instituicao or "").strip()
    cidade_text = (cidade or "").strip()
    pais_text = (pais or "").strip()

    items = [
        {"text": nome_text, "pt": 10.8, "bold": True, "width": full_text_width, "max_lines": 2, "fill": (28, 28, 28, 255)},
        {"text": instituicao_text, "pt": 10.0, "bold": False, "width": full_text_width, "max_lines": 2, "fill": (28, 28, 28, 255)},
        {"text": cidade_text, "pt": 10.0, "bold": False, "width": lower_text_width, "max_lines": 1, "fill": (28, 28, 28, 255)},
        {"text": pais_text, "pt": 10.0, "bold": False, "width": lower_text_width, "max_lines": 1, "fill": (28, 28, 28, 255)},
    ]
    y = _mm(3.4)
    for text, font, fill, line_height, gap in _scaled_text_layout(draw, items, _mm(23)):
        draw.text((text_left, y), text, fill=fill, font=font)
        y += line_height + gap

    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG", dpi=(LABEL_DPI, LABEL_DPI))
    img_bytes.seek(0)
    return img_bytes.read()


def gerar_credencial_pdf(credencial_png: bytes) -> bytes:
    """Gera um PDF de pagina unica 62 mm x 29 mm com a etiqueta preenchendo a pagina."""
    page_width = LABEL_WIDTH_MM * mm
    page_height = LABEL_HEIGHT_MM * mm
    pdf_bytes = io.BytesIO()
    pdf = canvas.Canvas(pdf_bytes, pagesize=(page_width, page_height))
    image = ImageReader(io.BytesIO(credencial_png))
    pdf.drawImage(image, 0, 0, width=page_width, height=page_height, preserveAspectRatio=False, mask="auto")
    pdf.showPage()
    pdf.save()
    pdf_bytes.seek(0)
    return pdf_bytes.read()
