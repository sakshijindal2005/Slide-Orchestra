import os
import subprocess
import shutil
import tempfile
from utils.config import CACHE_DIR


def generate_thumbnail(file_path, slide_number, width=320, height=180):
    """Generate thumbnail for specific slide using LibreOffice."""
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        file_name = os.path.basename(file_path).replace(".pptx", "")
        thumb_path = os.path.join(
            CACHE_DIR, f"{file_name}_{slide_number}.png"
        )

        if os.path.exists(thumb_path):
            return thumb_path

        soffice = r"C:\Program Files\LibreOffice\program\soffice.exe"

        with tempfile.TemporaryDirectory() as tmp:
            # Extract single slide
            from pptx import Presentation
            src_prs = Presentation(file_path)
            total = len(src_prs.slides)

            if slide_number > total:
                return None

            single_prs = Presentation(file_path)
            xml_slides = single_prs.slides._sldIdLst

            to_remove = []
            for j in range(total):
                if j != slide_number - 1:
                    to_remove.append(xml_slides[j])

            for sld in reversed(to_remove):
                rId = sld.get(
                    '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
                )
                if rId:
                    try:
                        single_prs.part.drop_rel(rId)
                    except:
                        pass
                xml_slides.remove(sld)

            single_path = os.path.join(tmp, "single.pptx")
            single_prs.save(single_path)

            # Convert to PNG using LibreOffice
            subprocess.run([
                soffice,
                "--headless",
                "--convert-to", "png",
                "--outdir", tmp,
                single_path
            ], capture_output=True, timeout=30)

            # Find generated PNG
            for f in os.listdir(tmp):
                if f.endswith(".png"):
                    src_png = os.path.join(tmp, f)
                    shutil.copy2(src_png, thumb_path)
                    return thumb_path

        return _generate_text_thumbnail(file_path, slide_number)

    except Exception as e:
        print(f"Thumbnail error: {e}")
        return _generate_text_thumbnail(file_path, slide_number)


def _generate_text_thumbnail(file_path, slide_number):
    """Fallback text thumbnail."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        from pptx import Presentation

        width, height = 320, 180
        img = Image.new("RGB", (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)

        draw.rectangle([0, 0, width, 35], fill=(0, 48, 135))
        draw.rectangle([0, 35, width, 38], fill=(245, 168, 0))

        try:
            font_title = ImageFont.truetype("arial.ttf", 13)
            font_body = ImageFont.truetype("arial.ttf", 11)
        except:
            font_title = ImageFont.load_default()
            font_body = ImageFont.load_default()

        prs = Presentation(file_path)
        slide = prs.slides[slide_number - 1]
        texts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                texts.append(shape.text.strip())

        title = texts[0][:35] if texts else "Slide"
        draw.text((8, 10), title, fill=(255, 255, 255), font=font_title)

        y = 48
        for text in texts[1:4]:
            draw.text(
                (8, y), f"• {text[:40]}",
                fill=(50, 50, 50), font=font_body
            )
            y += 20

        draw.text(
            (width - 28, height - 18),
            f"#{slide_number}",
            fill=(150, 150, 150),
            font=font_body
        )

        os.makedirs(CACHE_DIR, exist_ok=True)
        file_name = os.path.basename(file_path).replace(".pptx", "")
        thumb_path = os.path.join(
            CACHE_DIR, f"{file_name}_{slide_number}.png"
        )
        img.save(thumb_path)
        return thumb_path

    except Exception as e:
        print(f"Fallback thumbnail error: {e}")
        return None


def get_thumbnail_path(file_path, slide_number):
    """Get thumbnail path if it exists."""
    file_name = os.path.basename(file_path).replace(".pptx", "")
    thumb_path = os.path.join(
        CACHE_DIR, f"{file_name}_{slide_number}.png"
    )
    if os.path.exists(thumb_path):
        return thumb_path
    return None


def generate_all_thumbnails(file_path):
    """Generate thumbnails for all slides in a file."""
    try:
        from pptx import Presentation
        prs = Presentation(file_path)
        total = len(prs.slides)
        for i in range(1, total + 1):
            generate_thumbnail(file_path, i)
        return total
    except Exception as e:
        print(f"Error generating all thumbnails: {e}")
        return 0