def search_slides(index, keyword):
    """Search for keyword in all slides across all PPTs."""
    results = []
    keyword_lower = keyword.lower()

    for file_path, slides in index.items():
        for slide in slides:
            if keyword_lower in slide["text"].lower():
                results.append({
                    "file_path": file_path,
                    "slide_number": slide["slide_number"],
                    "text": slide["text"]
                })

    return results


def search_multiple_keywords(index, keywords, mode="OR"):
    """
    Search for multiple keywords.
    mode = OR  → slide matches if ANY keyword found
    mode = AND → slide matches if ALL keywords found
    """
    results = []
    keywords_lower = [k.lower() for k in keywords]

    for file_path, slides in index.items():
        for slide in slides:
            text_lower = slide["text"].lower()

            if mode == "OR":
                match = any(kw in text_lower for kw in keywords_lower)
            else:
                match = all(kw in text_lower for kw in keywords_lower)

            if match:
                results.append({
                    "file_path": file_path,
                    "slide_number": slide["slide_number"],
                    "text": slide["text"]
                })

    return results