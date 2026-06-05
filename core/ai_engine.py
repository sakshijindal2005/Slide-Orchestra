from groq import Groq
import json
import numpy as np
import re

from utils.config import GROQ_API_KEY, AI_MODEL
from core.embedding_engine import generate_embedding
from core.indexer import load_faiss_index, load_slide_mapping

client = Groq(api_key=GROQ_API_KEY)

STOPWORDS = {
    "is", "of", "the", "and", "a", "an",
    "to", "in", "for", "on", "with",
    "by", "at", "from", "this", "that",
    "it", "as", "be", "are", "about",
    "find", "show", "slides", "all"
}

BAD_SLIDES = [
    "thank you",
    "safe harbor",
    "forward looking statements",
    "legal disclaimer",
    "confidential"
]

AGENDA_PATTERNS = [
    "agenda",
    "contents",
    "table of contents",
    "index",
    "overview",
    "introduction",
    "investor presentation",
    "engineering the change",
    "purposeful agile",
    "thank you",
    "message from the ceo",
    "message from ceo",
    "managing director",
    "dear stakeholders",
    "chairman message"
]

def preprocess_prompt(prompt):
    return [
        w.lower()
        for w in prompt.split()
        if len(w) > 2 and w.lower() not in STOPWORDS
    ]


def score_slide(prompt, slide_text):
    text_lower = slide_text.lower()
    prompt_words = preprocess_prompt(prompt)
    query = prompt.lower()
    score = 0

    # Exact phrase match
    if query in text_lower:
        score += 30

    # Keyword matching
    for word in prompt_words:
        if word in text_lower:
            score += 5

    # Number matching
    query_numbers = re.findall(r'\d+%|\d+\.\d+|\d+', query)
    for number in query_numbers:
        if number in text_lower:
            score += 20

    # Penalize very short slides
    if len(slide_text) < 50:
        score -= 10

    # Strong penalty for agenda/title/contents slides
    for pattern in AGENDA_PATTERNS:
        if pattern in text_lower:
            score -= 50

    return score


def semantic_search(prompt, top_k=15):
    faiss_index = load_faiss_index()
    slide_mapping = load_slide_mapping()

    if faiss_index is None:
        return []

    query_embedding = generate_embedding(prompt)
    query_embedding = np.array([query_embedding]).astype("float32")

    distances, indices = faiss_index.search(query_embedding, top_k)

    print("\nSEMANTIC SEARCH RESULTS:")
    results = []

    for distance, idx in zip(distances[0], indices[0]):
        print(f"  idx={idx} distance={distance:.3f}")

        if distance > 1.3:
            continue

        if idx < len(slide_mapping):
            slide = slide_mapping[idx]

            # Better scoring based on distance
            if distance < 1.0:
                semantic_score = 30
            elif distance < 1.1:
                semantic_score = 20
            elif distance < 1.2:
                semantic_score = 10
            else:
                semantic_score = 5

            # Skip agenda/title slides from semantic results too
            text_lower = slide["text"].lower()
            is_bad = any(
                pattern in text_lower
                for pattern in AGENDA_PATTERNS
            )

            if not is_bad:
                results.append({
                    "file_path": slide["file_path"],
                    "slide_number": slide["slide_number"],
                    "title": slide.get("title", ""),
                    "text": slide["text"],
                    "semantic_score": semantic_score
                })

    return results


def collect_relevant_slides(prompt, index, text_limit=300):
    filtered_slides = []
    all_slides = []

    semantic_results = semantic_search(prompt, top_k=15)
    prompt_words = preprocess_prompt(prompt)

    for file_path, slides in index.items():
        for slide in slides:
            if not slide["text"].strip():
                continue

            text_lower = slide["text"].lower()

            if any(bad in text_lower for bad in BAD_SLIDES):
                continue

            if len(slide["text"].strip()) < 30:
                continue

            score = score_slide(prompt, slide["text"])

            matched_keywords = [
                word for word in prompt_words
                if word in text_lower
            ]

            slide_data = {
                "file_path": file_path,
                "slide_number": slide["slide_number"],
                "title": slide.get("title", ""),
                "text": slide["text"][:text_limit],
                "score": score,
                "matched_keywords": matched_keywords
            }

            all_slides.append(slide_data)

            if score >= 5 and len(matched_keywords) >= 1:
                filtered_slides.append(slide_data)

    # Always add semantic results first — they are most relevant
    final_slides = []
    seen = set()

    # Add semantic results first
    for semantic_slide in semantic_results:
        key = f"{semantic_slide['file_path']}_{semantic_slide['slide_number']}"
        if key not in seen:
            seen.add(key)
            # Find full slide data
            matching = [
                s for s in all_slides
                if s["file_path"] == semantic_slide["file_path"]
                and s["slide_number"] == semantic_slide["slide_number"]
            ]
            if matching:
                slide = matching[0]
                slide["semantic_score"] = semantic_slide["semantic_score"]
                final_slides.append(slide)
            else:
                final_slides.append(semantic_slide)

    # Add keyword matched slides
    for slide in filtered_slides:
        key = f"{slide['file_path']}_{slide['slide_number']}"
        if key not in seen:
            seen.add(key)
            final_slides.append(slide)

    # Sort by combined score
    final_slides.sort(
        key=lambda x: (
            x.get("score", 0) + x.get("semantic_score", 0)
        ),
        reverse=True
    )

    print("\nTOP MATCHES:")
    for slide in final_slides[:10]:
        print(
            f"  Slide {slide['slide_number']} | "
            f"Score: {slide.get('score', 0)} | "
            f"Semantic: {slide.get('semantic_score', 0)} | "
            f"Keywords: {slide.get('matched_keywords', [])}"
        )
    if final_slides:
        return final_slides[:20]

    # Fallback
    all_slides.sort(key=lambda x: x.get("score", 0), reverse=True)
    return all_slides[:20]

def find_relevant_slides(prompt, index):
    """Find relevant slides without duplicates."""

    slides = collect_relevant_slides(
        prompt, index, text_limit=200
    )

    good_slides = []
    seen_titles = set()
    seen_content = set()

    for slide in slides:
        text = slide.get("text", "")
        text_lower = text.lower()

        # Skip bad slides
        skip = False
        for pattern in AGENDA_PATTERNS:
            if pattern in text_lower:
                skip = True
                break

        if len(text.strip()) < 40:
            skip = True

        if skip:
            continue

        # Get title — first line of text
        lines = [l.strip() for l in text.strip().split('\n') if l.strip()]
        title = lines[0].lower() if lines else ""

        # Skip if same title seen before
        if title and title in seen_titles:
            print(f"  Skipping duplicate title: {title[:50]}")
            continue

        # Skip if same content fingerprint
        fingerprint = text_lower[:150].strip()
        if fingerprint in seen_content:
            print(f"  Skipping duplicate content: Slide {slide['slide_number']}")
            continue

        if title:
            seen_titles.add(title)
        seen_content.add(fingerprint)
        good_slides.append(slide)

    result = []
    for slide in good_slides[:10]:
        result.append({
            "file_path": slide["file_path"],
            "slide_number": slide["slide_number"]
        })

    print(f"\nFINAL SLIDES SELECTED: {result}")
    return result
def answer_question(prompt, index):
    slides_to_search = collect_relevant_slides(
        prompt, index, text_limit=300
    )

    full_prompt = f"""You are a helpful assistant answering questions using PowerPoint slide content.

The topic can be ANYTHING — business, cooking, sports, movies, science, etc.

User Question: "{prompt}"

Instructions:
- Use ONLY the provided slides to answer
- Do NOT make up information
- Mention exact numbers or facts if found
- Mention which slide the info came from
- If answer not found say: "Information not found in the slides."

Slides:
{json.dumps(slides_to_search, indent=2)}"""

    response = client.chat.completions.create(
        model=AI_MODEL,
        messages=[{"role": "user", "content": full_prompt}]
    )

    return response.choices[0].message.content.strip()


def summarize_and_generate_content(prompt, matched_slides):
    slides_text = ""
    for i, slide in enumerate(matched_slides[:10]):
        slides_text += (
            f"\nSlide {i+1} "
            f"(from {slide.get('file_path', '')}, "
            f"slide {slide.get('slide_number', '')}):\n"
        )
        slides_text += slide["text"][:300] + "\n"
        slides_text += "-" * 40

    summary_prompt = f"""You are an expert presentation creator.

The user asked: "{prompt}"

The topic can be ANYTHING — business, cooking, sports, movies, science, etc.

Based on the following slide content create a summarized presentation.
Return ONLY a valid JSON object like this:
{{
  "title": "Presentation Title",
  "slides": [
    {{
      "title": "Slide Title",
      "content": ["Point 1", "Point 2", "Point 3"],
      "source": "Brief source info"
    }}
  ]
}}
No explanation, no markdown, just pure JSON.
Maximum 5 slides in output.

Slide content:
{slides_text}"""

    response = client.chat.completions.create(
        model=AI_MODEL,
        messages=[{"role": "user", "content": summary_prompt}]
    )

    response_text = response.choices[0].message.content.strip()

    if response_text.startswith("```"):
        response_text = response_text.split("```")[1]
        if response_text.startswith("json"):
            response_text = response_text[4:]

    return json.loads(response_text)


def is_question(prompt):
    question_words = [
        "what", "how much", "how many", "when",
        "where", "who", "which", "tell me",
        "show me", "give me", "why", "can you"
    ]
    prompt_lower = prompt.lower()
    return any(
        prompt_lower.startswith(word)
        for word in question_words
    )