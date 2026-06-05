from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os
import copy
import shutil
import zipfile
import tempfile
import re
from collections import defaultdict


def export_merged_pptx(matched_slides, output_path):
    """Export using LibreOffice for perfect formatting."""
    import tempfile
    import shutil
    import os
    import subprocess
    from pptx import Presentation

    if not matched_slides:
        return

    output_path = os.path.abspath(output_path)
    soffice = r"C:\Program Files\LibreOffice\program\soffice.exe"

    with tempfile.TemporaryDirectory() as tmp:
        single_files = []

        # Extract each slide as individual PPTX
        for i, item in enumerate(matched_slides):
            src_file = os.path.abspath(item["file_path"])
            slide_num = item["slide_number"]

            try:
                src_prs = Presentation(src_file)
                total = len(src_prs.slides)

                if slide_num > total:
                    continue

                single_prs = Presentation(src_file)
                xml_slides = single_prs.slides._sldIdLst

                to_remove = []
                for j in range(total):
                    if j != slide_num - 1:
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

                single_path = os.path.join(tmp, f"s{i:03d}.pptx")
                single_prs.save(single_path)
                single_files.append(single_path)
                print(f"✅ Extracted slide {slide_num} from {os.path.basename(src_file)}")

            except Exception as e:
                print(f"❌ Extract error: {e}")

        if not single_files:
            return

        if len(single_files) == 1:
            shutil.copy2(single_files[0], output_path)
            print(f"✅ Saved: {output_path}")
            return

        # Write LibreOffice Basic macro for merging
        macro_content = """import sys
import os
import subprocess

files = {files_list}

# Use soffice to merge via impress
# Convert all to PDF first then combine
soffice = r"C:\\Program Files\\LibreOffice\\program\\soffice.exe"

# Method: use first file as base and insert slides
""".format(files_list=str(single_files))

        # Use LibreOffice to convert each single file to images
        # then create final presentation with images as slides
        # This preserves 100% visual appearance

        slide_images = []
        for sf in single_files:
            result = subprocess.run([
                soffice,
                "--headless",
                "--convert-to", "png",
                "--outdir", tmp,
                sf
            ], capture_output=True, timeout=60)

            # Find generated PNG
            base_name = os.path.basename(sf).replace(".pptx", "")
            for f in os.listdir(tmp):
                if f.startswith(base_name) and f.endswith(".png"):
                    img_path = os.path.join(tmp, f)
                    slide_images.append(img_path)
                    print(f"✅ Rendered: {f}")
                    break

        if slide_images:
            # Create new presentation with slide images
            from pptx import Presentation
            from pptx.util import Inches, Emu

            # Get dimensions from first source file
            first_src = Presentation(matched_slides[0]["file_path"])
            slide_w = first_src.slide_width
            slide_h = first_src.slide_height

            final_prs = Presentation()
            final_prs.slide_width = slide_w
            final_prs.slide_height = slide_h

            for img_path in sorted(slide_images):
                slide = final_prs.slides.add_slide(
                    final_prs.slide_layouts[6]
                )
                # Add image to fill entire slide
                slide.shapes.add_picture(
                    img_path,
                    0, 0,
                    slide_w, slide_h
                )
                print(f"✅ Added image slide: {os.path.basename(img_path)}")

            final_prs.save(output_path)
            print(f"✅ Final saved: {output_path}")
        else:
            print("PNG conversion failed, using python-pptx fallback")
            import copy
            base_prs = Presentation(single_files[0])

            for sf in single_files[1:]:
                try:
                    src_prs = Presentation(sf)
                    if not src_prs.slides:
                        continue
                    src_slide = src_prs.slides[0]
                    layouts = base_prs.slide_layouts
                    blank = layouts[len(layouts)-1]
                    for l in layouts:
                        if 'blank' in l.name.lower():
                            blank = l
                            break
                    new_slide = base_prs.slides.add_slide(blank)
                    sp = new_slide.shapes._spTree
                    for c in list(sp):
                        sp.remove(c)
                    for el in list(src_slide.shapes._spTree):
                        sp.append(copy.deepcopy(el))
                except Exception as e:
                    print(f"❌ Merge error: {e}")

            base_prs.save(output_path)
            print(f"✅ Fallback saved: {output_path}")


def export_ai_generated_pptx(ai_content, output_path, matched_slides=None):
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    BLUE = RGBColor(0, 48, 135)
    YELLOW = RGBColor(245, 168, 0)
    GREEN = RGBColor(0, 131, 62)
    WHITE = RGBColor(255, 255, 255)
    DARK = RGBColor(26, 26, 46)
    GRAY = RGBColor(107, 114, 128)

    available_images = []
    if matched_slides:
        for slide in matched_slides:
            for img_path in slide.get("images", []):
                if os.path.exists(img_path):
                    available_images.append(img_path)

    # Title slide
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    bg = slide.shapes.add_shape(
        1, Inches(0), Inches(0),
        Inches(13.33), Inches(7.5)
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = BLUE
    bg.line.fill.background()

    bar = slide.shapes.add_shape(
        1, Inches(0), Inches(6.8),
        Inches(13.33), Inches(0.15)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = YELLOW
    bar.line.fill.background()

    bar2 = slide.shapes.add_shape(
        1, Inches(0), Inches(6.95),
        Inches(13.33), Inches(0.15)
    )
    bar2.fill.solid()
    bar2.fill.fore_color.rgb = GREEN
    bar2.line.fill.background()

    title_box = slide.shapes.add_textbox(
        Inches(1.5), Inches(2.2),
        Inches(10), Inches(1.8)
    )
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = ai_content.get("title", "AI Summary")
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE
    from pptx.enum.text import PP_ALIGN
    p.alignment = PP_ALIGN.CENTER

    sub_box = slide.shapes.add_textbox(
        Inches(1.5), Inches(4.2),
        Inches(10), Inches(0.6)
    )
    tf2 = sub_box.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = "AI Generated Summary  |  Slide Orchestra  |  L&T Enterprise"
    p2.font.size = Pt(13)
    p2.font.color.rgb = YELLOW
    p2.alignment = PP_ALIGN.CENTER

    image_index = 0

    for slide_data in ai_content.get("slides", []):
        slide = prs.slides.add_slide(prs.slide_layouts[6])

        bg = slide.shapes.add_shape(
            1, Inches(0), Inches(0),
            Inches(13.33), Inches(7.5)
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = WHITE
        bg.line.fill.background()

        header = slide.shapes.add_shape(
            1, Inches(0), Inches(0),
            Inches(13.33), Inches(1.4)
        )
        header.fill.solid()
        header.fill.fore_color.rgb = BLUE
        header.line.fill.background()

        accent = slide.shapes.add_shape(
            1, Inches(0), Inches(1.4),
            Inches(13.33), Inches(0.08)
        )
        accent.fill.solid()
        accent.fill.fore_color.rgb = YELLOW
        accent.line.fill.background()

        left_bar = slide.shapes.add_shape(
            1, Inches(0), Inches(1.48),
            Inches(0.12), Inches(5.72)
        )
        left_bar.fill.solid()
        left_bar.fill.fore_color.rgb = BLUE
        left_bar.line.fill.background()

        title_box = slide.shapes.add_textbox(
            Inches(0.3), Inches(0.25),
            Inches(12.5), Inches(0.9)
        )
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = slide_data.get("title", "")
        p.font.size = Pt(26)
        p.font.bold = True
        p.font.color.rgb = WHITE

        points = slide_data.get("content", [])
        has_image = (
            available_images and
            image_index < len(available_images)
        )

        if has_image:
            content_box = slide.shapes.add_textbox(
                Inches(0.3), Inches(1.7),
                Inches(7.5), Inches(5.3)
            )
            tf2 = content_box.text_frame
            tf2.word_wrap = True

            for i, point in enumerate(points):
                if i == 0:
                    p = tf2.paragraphs[0]
                else:
                    p = tf2.add_paragraph()
                p.text = f"▸   {point}"
                p.font.size = Pt(15)
                p.font.color.rgb = DARK
                p.space_after = Pt(14)

            try:
                img_path = available_images[image_index]
                slide.shapes.add_picture(
                    img_path,
                    Inches(8.0), Inches(1.7),
                    Inches(4.8), Inches(4.5)
                )
                image_index += 1
            except Exception as e:
                print(f"Image insert error: {e}")
        else:
            content_box = slide.shapes.add_textbox(
                Inches(0.3), Inches(1.7),
                Inches(12.8), Inches(5.3)
            )
            tf2 = content_box.text_frame
            tf2.word_wrap = True

            for i, point in enumerate(points):
                if i == 0:
                    p = tf2.paragraphs[0]
                else:
                    p = tf2.add_paragraph()
                p.text = f"▸   {point}"
                p.font.size = Pt(16)
                p.font.color.rgb = DARK
                p.space_after = Pt(16)

        source = slide_data.get("source", "")
        if source:
            footer = slide.shapes.add_textbox(
                Inches(0.3), Inches(7.0),
                Inches(10), Inches(0.3)
            )
            tf3 = footer.text_frame
            p3 = tf3.paragraphs[0]
            p3.text = f"Source: {source}"
            p3.font.size = Pt(9)
            p3.font.color.rgb = GRAY

        footer_bar = slide.shapes.add_shape(
            1, Inches(0), Inches(7.2),
            Inches(13.33), Inches(0.3)
        )
        footer_bar.fill.solid()
        footer_bar.fill.fore_color.rgb = GREEN
        footer_bar.line.fill.background()

        footer_text = slide.shapes.add_textbox(
            Inches(0.3), Inches(7.22),
            Inches(6), Inches(0.25)
        )
        tf4 = footer_text.text_frame
        p4 = tf4.paragraphs[0]
        p4.text = "L&T Technology Services  |  Slide Orchestra AI"
        p4.font.size = Pt(8)
        p4.font.color.rgb = WHITE

    prs.save(output_path)
    print(f"AI generated PPT saved to {output_path}")