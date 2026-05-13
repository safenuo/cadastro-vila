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
    candidates = (
        ["arialbd.ttf", "Arial Bold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["arial.ttf", "Arial.ttf", "LiberationSans-Regular.ttf", "LiberationSans.ttf", "DejaVuSans.ttf"]
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except IOError:
            continue
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def _fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, max_pt: int, min_pt: int, bold: bool = False):
    clean_text = " ".join((text or "").strip().split())
    for pt_size in range(max_pt, min_pt - 1, -1):
        font = _font(_pt(pt_size), bold=bold)
        if _text_size(draw, clean_text, font)[0] <= max_width:
            return font
    return _font(_pt(min_pt), bold=bold)


def _truncate_to_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> str:
    clean_text = " ".join((text or "").strip().split())
    if not clean_text or _text_size(draw, clean_text, font)[0] <= max_width:
        return clean_text

    ellipsis = "..."
    while clean_text and _text_size(draw, f"{clean_text}{ellipsis}", font)[0] > max_width:
        clean_text = clean_text[:-1].rstrip()
    return f"{clean_text}{ellipsis}" if clean_text else ellipsis


def _fit_text_line(draw: ImageDraw.ImageDraw, text: str, max_width: int, max_pt: int, min_pt: int, bold: bool = False):
    font = _fit_font(draw, text, max_width, max_pt, min_pt, bold=bold)
    return _truncate_to_width(draw, text, font, max_width), font


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int, max_lines: int):
    words = " ".join((text or "").strip().split()).split()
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
        else:
            lines.append(_truncate_to_width(draw, word, font, max_width))
            current = ""

        if len(lines) == max_lines:
            break

    if current and len(lines) < max_lines:
        lines.append(current)

    used_words = " ".join(lines).replace("...", "").split()
    if len(lines) == max_lines and len(used_words) < len(words):
        lines[-1] = _truncate_to_width(draw, f"{lines[-1]} {' '.join(words[len(used_words):])}", font, max_width)

    return lines


def _line_height(draw: ImageDraw.ImageDraw, font: ImageFont.ImageFont) -> int:
    return max(_text_size(draw, "Ag", font)[1], 1)


def _first_last_name(text: str) -> str:
    parts = " ".join((text or "").strip().split()).split()
    if len(parts) <= 2:
        return " ".join(parts)
    return f"{parts[0]} {parts[-1]}"


def _fit_name_line(draw: ImageDraw.ImageDraw, text: str, max_width: int):
    full_name = " ".join((text or "").strip().split())
    full_font = _fit_font(draw, full_name, max_width, 16, 12, bold=True)
    if _text_size(draw, full_name, full_font)[0] <= max_width:
        return full_name, full_font

    short_name = _first_last_name(full_name)
    short_font = _fit_font(draw, short_name, max_width, 16, 12, bold=True)
    return _truncate_to_width(draw, short_name, short_font, max_width), short_font


def _draw_text_line(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_width: int, max_pt: int, min_pt: int, fill, bold: bool = False):
    fitted_text, font = _fit_text_line(draw, text, max_width, max_pt, min_pt, bold=bold)
    if fitted_text:
        draw.text((x, y), fitted_text, fill=fill, font=font)


def _institution_layout(draw: ImageDraw.ImageDraw, text: str, max_width: int, max_bottom: int):
    start_y = _mm(10.0)
    city_country_reserved = _mm(9.4)
    gap = _mm(0.7)
    for pt_size in range(12, 7, -1):
        font = _font(_pt(pt_size))
        lines = _wrap_text(draw, text, font, max_width, 2)
        if not lines:
            return [], font, start_y, gap
        total_height = len(lines) * _line_height(draw, font) + max(len(lines) - 1, 0) * gap
        if start_y + total_height + city_country_reserved <= max_bottom:
            return lines, font, start_y, gap

    font = _font(_pt(8))
    lines = _wrap_text(draw, text, font, max_width, 2)
    return lines, font, start_y, gap


def _draw_institution_block(draw: ImageDraw.ImageDraw, text: str, x: int, max_width: int, fill, max_bottom: int) -> int:
    lines, font, y, gap = _institution_layout(draw, text, max_width, max_bottom)
    for line in lines:
        draw.text((x, y), line, fill=fill, font=font)
        y += _line_height(draw, font) + gap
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


def gerar_credencial(nome: str, instituicao: str, cidade: str, pais: str, estado: str = "", sigla: str = "") -> bytes:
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
    sigla_text = (sigla or "").strip()
    instituicao_text = sigla_text.upper() if sigla_text else (instituicao or "").strip()
    cidade_text = (cidade or "").strip()
    pais_text = (pais or "").strip()

    text_fill = (28, 28, 28, 255)
    fitted_name, name_font = _fit_name_line(draw, nome_text, full_text_width)
    if fitted_name:
        draw.text((text_left, _mm(3.5)), fitted_name, fill=text_fill, font=name_font)
    if sigla_text:
        _draw_text_line(draw, instituicao_text, text_left, _mm(10.0), full_text_width, 12, 10, text_fill)
        city_y = _mm(15.8)
    else:
        next_y = _draw_institution_block(draw, instituicao_text, text_left, full_text_width, text_fill, _mm(27.4))
        city_y = max(_mm(15.8), next_y + _mm(0.5))
    country_y = city_y + _mm(5.6)
    _draw_text_line(draw, cidade_text, text_left, city_y, lower_text_width, 12, 6, text_fill)
    _draw_text_line(draw, pais_text, text_left, country_y, lower_text_width, 12, 6, text_fill)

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
