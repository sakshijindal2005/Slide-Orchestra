import os
from pptx import Presentation
from utils.config import CACHE_DIR


def extract_table_text(table):
    """Extract text from tables."""

    rows_data = []

    for row in table.rows:
        row_text = []

        for cell in row.cells:
            text = cell.text.strip()

            if text:
                row_text.append(text)

        if row_text:
            rows_data.append(" | ".join(row_text))

    return "\n".join(rows_data)


def extract_slide_title(slide):
    """Try to detect slide title."""

    for shape in slide.shapes:

        if hasattr(shape, "text"):

            text = shape.text.strip()

            # Usually first large text box is title
            if text and len(text) < 100:
                return text

    return "Untitled Slide"


def read_pptx(file_path):
    """Read PPTX and extract rich slide data."""

    try:
        prs = Presentation(file_path)

        slides_data = []

        for slide_number, slide in enumerate(prs.slides, start=1):

            slide_text = []
            slide_images = []

            title = extract_slide_title(slide)

            for shape in slide.shapes:

                # -------------------------
                # TEXT EXTRACTION
                # -------------------------
                if hasattr(shape, "text"):

                    text = shape.text.strip()

                    if text:
                        slide_text.append(text)

                # -------------------------
                # TABLE EXTRACTION
                # -------------------------
                if shape.has_table:

                    table_text = extract_table_text(
                        shape.table
                    )

                    if table_text:
                        slide_text.append(table_text)

                # -------------------------
                # IMAGE EXTRACTION
                # -------------------------
                if shape.shape_type == 13:

                    try:
                        image = shape.image

                        image_bytes = image.blob
                        image_ext = image.ext

                        os.makedirs(
                            CACHE_DIR,
                            exist_ok=True
                        )

                        img_filename = (
                            f"{os.path.basename(file_path)}"
                            f"_{slide_number}"
                            f"_{len(slide_images)}"
                            f".{image_ext}"
                        )

                        img_path = os.path.join(
                            CACHE_DIR,
                            img_filename
                        )

                        with open(img_path, "wb") as f:
                            f.write(image_bytes)

                        slide_images.append(img_path)

                    except Exception as e:
                        print(
                            f"Image extraction error: {e}"
                        )

            # -------------------------
            # FINAL SLIDE DATA
            # -------------------------
            slide_content = "\n".join(slide_text)

            slides_data.append({
                "slide_number": slide_number,
                "title": title,
                "text": slide_content,
                "file_path": file_path,
                "images": slide_images,
                "text_length": len(slide_content)
            })

        return slides_data

    except Exception as e:
        print(f"Error reading {file_path}: {e}")

        return []


def get_all_pptx_files(folder_path):
    """Get all PPTX files."""

    pptx_files = []

    for root, dirs, files in os.walk(folder_path):

        for file in files:

            if file.endswith(".pptx"):

                pptx_files.append(
                    os.path.join(root, file)
                )

    return pptx_files