import io
import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURAS_DIR = os.path.join(BASE_DIR, 'figuras')

def gerar_credencial(nome: str, instituicao: str, cidade: str, pais: str) -> bytes:
    """Gera uma imagem PNG da credencial do participante."""
    layout_path = os.path.join(FIGURAS_DIR, 'layout.png')
    logo_path = os.path.join(FIGURAS_DIR, 'logo.png')

    img = Image.new('RGB', (800, 400), color=(255, 255, 255))

    if os.path.exists(layout_path):
        layout = Image.open(layout_path).convert('RGBA')
        layout = layout.resize((800, 400))
        overlay = Image.new('RGBA', (800, 400), (255, 255, 255, 180))
        layout = Image.alpha_composite(layout, overlay)
        img = layout.convert('RGB')

    draw = ImageDraw.Draw(img)

    try:
        font_name = ImageFont.truetype("arial.ttf", 28)
        font_info = ImageFont.truetype("arial.ttf", 20)
        font_title = ImageFont.truetype("arialbd.ttf", 14)
    except IOError:
        font_name = ImageFont.load_default()
        font_info = font_name
        font_title = font_name

    # Título
    draw.text((40, 30), "CREDENCIAL — VILA CAFÉ INTERNACIONAL 2026", fill=(46, 59, 35), font=font_title)
    draw.line([(40, 55), (760, 55)], fill=(194, 109, 82), width=2)

    # Dados
    y = 80
    draw.text((40, y), nome.upper(), fill=(0, 0, 0), font=font_name)
    y += 50
    if instituicao:
        draw.text((40, y), f"Instituição/Empresa: {instituicao}", fill=(60, 60, 60), font=font_info)
        y += 35
    draw.text((40, y), f"Cidade: {cidade}", fill=(60, 60, 60), font=font_info)
    y += 35
    draw.text((40, y), f"País: {pais}", fill=(60, 60, 60), font=font_info)
    y += 35
    draw.text((40, y), "14 a 17 de maio de 2026 • Patos de Minas, MG", fill=(92, 64, 51), font=font_info)

    # Logo marca d'água (canto inferior direito)
    if os.path.exists(logo_path):
        logo = Image.open(logo_path).convert('RGBA')
        logo.thumbnail((150, 150))
        alpha = logo.split()[3]
        alpha = alpha.point(lambda p: int(p * 0.4))
        logo.putalpha(alpha)
        pos_x = 800 - logo.width - 30
        pos_y = 400 - logo.height - 30
        img.paste(logo, (pos_x, pos_y), logo)

    # Borda
    draw.rectangle([(0, 0), (799, 399)], outline=(46, 59, 35), width=5)

    img_bytes = io.BytesIO()
    img.convert('RGB').save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes.read()
