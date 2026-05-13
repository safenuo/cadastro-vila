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
LABEL_WIDTH_MM = 100
LABEL_HEIGHT_MM = 62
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


def _draw_left_lines(draw, lines, x, y, font, fill, line_gap=8):
    for line in lines:
        _, height = _text_size(draw, line, font)
        draw.text((x, y), line, fill=fill, font=font)
        y += height + line_gap
    return y


def _paste_logo(img: Image.Image, draw: ImageDraw.ImageDraw):
    logo_max_w = _mm(16)
    logo_max_h = _mm(16)
    y = _mm(6)

    if os.path.exists(LOGO_PRETA_PATH):
        source = Image.open(LOGO_PRETA_PATH).convert("RGBA")
        alpha = source.getchannel("A")
        grayscale = source.convert("LA").getchannel("L")
        if alpha.getextrema() == (255, 255):
            alpha = Image.eval(grayscale, lambda pixel: 0 if pixel > 245 else 255)
        logo = Image.merge("RGBA", (grayscale, grayscale, grayscale, alpha))
        logo.thumbnail((logo_max_w, logo_max_h), Image.LANCZOS)
        x = (LABEL_WIDTH_PX - logo.width) // 2
        img.paste(logo, (x, y), logo)
        return y + logo.height

    fallback_font = _font(_pt(14), bold=True)
    text = "VILLA"
    width, height = _text_size(draw, text, fallback_font)
    draw.text(((LABEL_WIDTH_PX - width) / 2, y), text, fill=(0, 0, 0, 255), font=fallback_font)
    return y + height


def gerar_credencial(nome: str, instituicao: str, cidade: str, pais: str) -> bytes:
    """Gera uma etiqueta PNG 100 mm x 62 mm com fundo transparente."""
    img = Image.new("RGBA", (LABEL_WIDTH_PX, LABEL_HEIGHT_PX), color=(255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    margin_x = _mm(9)
    max_text_width = LABEL_WIDTH_PX - (margin_x * 2)

    logo_bottom = _paste_logo(img, draw)

    nome_text = (nome or "").strip()
    instituicao_text = (instituicao or "").strip()
    cidade_text = (cidade or "").strip()

    name_font = _fit_font(draw, nome_text, max_text_width, _pt(18), _pt(13), bold=False)
    info_font = _font(_pt(12))
    city_font = _font(_pt(12))

    name_lines = _wrap_text(draw, nome_text, name_font, max_text_width, 2)
    instituicao_lines = _wrap_text(draw, instituicao_text, info_font, max_text_width, 1)
    cidade_lines = _wrap_text(draw, cidade_text, city_font, max_text_width, 1)

    y = logo_bottom + _mm(4)
    name_line_gap = max(0, _mm(7) - _text_size(draw, "Ag", name_font)[1])
    info_line_gap = max(0, _mm(5) - _text_size(draw, "Ag", info_font)[1])
    y = _draw_left_lines(draw, name_lines, margin_x, y, name_font, (0, 0, 0, 255), line_gap=name_line_gap)

    if instituicao_lines:
        y += _mm(4)
        y = _draw_left_lines(draw, instituicao_lines, margin_x, y, info_font, (40, 40, 40, 255), line_gap=info_line_gap)

    if cidade_lines:
        y += _mm(5)
        _draw_left_lines(draw, cidade_lines, margin_x, y, city_font, (65, 65, 65, 255), line_gap=info_line_gap)

    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG", dpi=(LABEL_DPI, LABEL_DPI))
    img_bytes.seek(0)
    return img_bytes.read()


def gerar_credencial_pdf(credencial_png: bytes) -> bytes:
    """Gera um PDF de pagina unica 100 mm x 62 mm com a etiqueta preenchendo a pagina."""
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
