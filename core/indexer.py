import json
import os
import pickle
import numpy as np
import faiss

from core.ppt_reader import (
    read_pptx,
    get_all_pptx_files
)

from core.embedding_engine import (
    generate_embedding
)

from utils.config import (
    INDEX_FILE,
    INDEX_DIR,
    CACHE_DIR
)


# ----------------------------------------
# FILE PATHS
# ----------------------------------------

FAISS_INDEX_FILE = os.path.join(
    INDEX_DIR,
    "faiss.index"
)

SLIDE_MAPPING_FILE = os.path.join(
    INDEX_DIR,
    "slide_mapping.pkl"
)


# ----------------------------------------
# BUILD INDEX
# ----------------------------------------

def build_index(folder_path, progress_callback=None):
    """
    Build:
    1. JSON slide index
    2. Embeddings
    3. FAISS semantic index
    """

    os.makedirs(INDEX_DIR, exist_ok=True)
    os.makedirs(CACHE_DIR, exist_ok=True)

    pptx_files = get_all_pptx_files(folder_path)

    index = {}

    all_embeddings = []
    slide_mapping = []

    total = len(pptx_files)

    for i, file_path in enumerate(pptx_files):

        if progress_callback:
            progress_callback(
                i + 1,
                total,
                file_path
            )

        print(f"\nProcessing: {file_path}")

        slides_data = read_pptx(file_path)

        index[file_path] = slides_data

        # ----------------------------------------
        # GENERATE EMBEDDINGS
        # ----------------------------------------

        for slide in slides_data:

            text = slide.get("text", "")

            if not text.strip():
                continue

            print(
                f"Generating embedding for "
                f"slide {slide['slide_number']}"
            )

            embedding = generate_embedding(text)

            # Store embedding inside slide
            slide["embedding"] = (
                embedding.tolist()
            )

            all_embeddings.append(embedding)

            slide_mapping.append({
                "file_path": file_path,
                "slide_number": slide["slide_number"],
                "title": slide.get(
                    "title",
                    ""
                ),
                "text": text
            })

    # ----------------------------------------
    # SAVE JSON INDEX
    # ----------------------------------------

    print("\nSaving JSON index...")

    with open(
        INDEX_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            index,
            f,
            indent=2,
            ensure_ascii=False
        )

    # ----------------------------------------
    # BUILD FAISS INDEX
    # ----------------------------------------

    if all_embeddings:

        print("\nCreating FAISS index...")

        embeddings_np = np.array(
            all_embeddings
        ).astype("float32")

        dimension = embeddings_np.shape[1]

        faiss_index = faiss.IndexFlatL2(
            dimension
        )

        faiss_index.add(embeddings_np)

        print("Saving FAISS index...")

        # Save FAISS index
        faiss.write_index(
            faiss_index,
            FAISS_INDEX_FILE
        )

        print("Saving slide mapping...")

        # Save slide mapping
        with open(
            SLIDE_MAPPING_FILE,
            "wb"
        ) as f:

            pickle.dump(
                slide_mapping,
                f
            )

    print("\nIndexing completed successfully!")

    return index


# ----------------------------------------
# LOAD JSON INDEX
# ----------------------------------------

def load_index():

    if not os.path.exists(INDEX_FILE):
        return {}

    with open(
        INDEX_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


# ----------------------------------------
# LOAD FAISS INDEX
# ----------------------------------------

def load_faiss_index():

    if not os.path.exists(
        FAISS_INDEX_FILE
    ):
        return None

    return faiss.read_index(
        FAISS_INDEX_FILE
    )


# ----------------------------------------
# LOAD SLIDE MAPPING
# ----------------------------------------

def load_slide_mapping():

    if not os.path.exists(
        SLIDE_MAPPING_FILE
    ):
        return []

    with open(
        SLIDE_MAPPING_FILE,
        "rb"
    ) as f:

        return pickle.load(f)


# ----------------------------------------
# CHECK INDEX EXISTS
# ----------------------------------------

def index_exists():

    return os.path.exists(INDEX_FILE)