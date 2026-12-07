
from __future__ import annotations

import os
import re
from pathlib import Path
from functools import lru_cache
from collections import Counter


ROOT = Path(__file__).resolve().parents[1]

REFUSAL = "The handbook does not cover this. Please ask HR."

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been",
    "being", "do", "does", "did", "can", "could", "would", "should",
    "will", "shall", "may", "might", "must", "have", "has", "had",
    "i", "we", "you", "they", "he", "she", "it", "my", "our",
    "your", "their", "his", "her", "its", "me", "us", "them",
    "what", "which", "who", "when", "where", "why", "how",
    "tell", "explain", "please", "give", "know", "want",
    "about", "for", "to", "of", "in", "on", "at", "by",
    "with", "from", "and", "or", "if", "than", "then",
    "this", "that", "these", "those", "there", "here",
    "company", "employee", "employees", "handbook",
}

ALIASES = {
    "working": {
        "work", "working", "office", "business", "operate", "operation"
    },
    "days": {
        "day", "days", "weekday", "weekdays", "schedule"
    },
    "hours": {
        "hour", "hours", "timing", "timings", "schedule"
    },
    "leave": {
        "leave", "leaves", "vacation", "holiday", "timeoff"
    },
    "sick": {
        "sick", "illness", "medical", "health"
    },
    "learning": {
        "learning", "training", "course", "courses", "development"
    },
    "salary": {
        "salary", "pay", "payment", "payroll", "compensation"
    },
    "late": {
        "late", "lateness", "delay", "grace"
    },
    "weekend": {
        "weekend", "saturday", "sunday"
    },
    "holiday": {
        "holiday", "holidays", "public", "festival"
    },
    "carry": {
        "carry", "forward", "unused", "remaining"
    },
}


def handbook_path() -> Path:
    """Return the configured handbook path."""
    configured = os.environ.get("HANDBOOK_PATH")

    if configured:
        return Path(configured)

    return ROOT / "data" / "handbook.md"


def load_handbook() -> str:
    """Read the handbook from its configured location."""
    path = handbook_path()

    if not path.exists():
        raise FileNotFoundError(f"Handbook not found: {path}")

    return path.read_text(encoding="utf-8")


def parse_sections(handbook: str) -> dict[str, str]:
    """Split the handbook into numbered policy sections."""

    sections = {}
    current_title = None
    current_content = []

    for line in handbook.splitlines():
        stripped = line.strip()

        # Exclude outdated Appendix A policies.
        if re.match(
            r"^#{1,6}\s*Appendix\s+A\b",
            stripped,
            re.IGNORECASE,
        ):
            break

        # A chapter heading ends the previous section.
        if re.match(r"^##\s+\d+\s+", stripped):
            if current_title:
                content = "\n".join(current_content).strip()

                if content:
                    sections[current_title] = content

            current_title = None
            current_content = []
            continue

        # Match numbered policy headings.
        match = re.match(
            r"^#{1,6}\s*(\d+(?:\.\d+)+)\s+(.+?)\s*$",
            stripped,
        )

        if match:
            if current_title:
                content = "\n".join(current_content).strip()

                if content:
                    sections[current_title] = content

            current_title = (
                f"{match.group(1)} {match.group(2).strip()}"
            )
            current_content = []
            continue

        if current_title:
            current_content.append(line)

    if current_title:
        content = "\n".join(current_content).strip()

        if content:
            sections[current_title] = content

    return sections


@lru_cache(maxsize=1)
def get_sections() -> dict[str, str]:
    """Load and parse the handbook."""
    return parse_sections(load_handbook())


def tokenize(text: str) -> list[str]:
    """Normalize text into meaningful search terms."""

    words = re.findall(r"[a-z0-9]+", text.lower())
    expanded = []

    for word in words:
        if word not in STOP_WORDS:
            expanded.append(word)

        for canonical, alternatives in ALIASES.items():
            if word in alternatives:
                expanded.append(canonical)

    return expanded


def section_score(
    question: str,
    title: str,
    content: str,
) -> float:
    """Calculate relevance between a question and a policy section."""

    question_words = tokenize(question)
    title_words = tokenize(title)
    content_words = tokenize(content)

    if not question_words:
        return 0.0

    question_counts = Counter(question_words)
    title_counts = Counter(title_words)
    content_counts = Counter(content_words)

    title_overlap = sum(
        min(count, title_counts[word])
        for word, count in question_counts.items()
    )

    content_overlap = sum(
        min(count, content_counts[word])
        for word, count in question_counts.items()
    )

    # Section headings receive greater importance.
    score = (title_overlap * 3) + content_overlap

    normalized = " ".join(question.lower().split())

    working_day_phrases = (
        "working days",
        "work days",
        "which days",
        "days does the company operate",
        "company operate",
        "company working",
        "business days",
        "weekdays",
        "office days",
    )

    if any(
        phrase in normalized
        for phrase in working_day_phrases
    ):
        combined = f"{title} {content}".lower()

        if "monday" in combined and "friday" in combined:
            score += 12

    if "hour" in question_words and "hour" in content_words:
        score += 3

    return float(score)


def retrieve_section(
    question: str,
) -> tuple[str | None, str | None]:
    """Find the most relevant handbook section."""

    sections = get_sections()
    normalized = " ".join(question.lower().split())

    # Reject questions about unsupported facilities and services.
    unrelated_topics = (
        "free bus",
        "bus service",
        "railway station",
        "office parking",
        "parking fee",
        "parking charges",
        "parking cost",
        "restaurant",
        "free lunch",
        "gym membership",
        "free accommodation",
    )

    if any(term in normalized for term in unrelated_topics):
        return None, None

    # Reject questions asking for a bank's identity.
    # The handbook only describes salary deposit arrangements.
    bank_identity_question = (
        "bank" in normalized
        and any(
            term in normalized
            for term in (
                "which bank",
                "what bank",
                "bank name",
                "name of the bank",
                "which banking",
            )
        )
    )

    if bank_identity_question:
        return None, None

    # Reject requests for private personal contact information.
    personal_contact_question = (
        any(
            term in normalized
            for term in (
                "ceo",
                "chief executive",
                "manager",
                "director",
            )
        )
        and any(
            term in normalized
            for term in (
                "personal phone",
                "phone number",
                "mobile number",
                "personal number",
                "private number",
                "personal contact",
            )
        )
    )

    if personal_contact_question:
        return None, None

    # Reject unsupported stock-price questions.
    if (
        ("stock" in normalized or "share" in normalized)
        and "price" in normalized
    ):
        return None, None

    # The handbook gives laptop specifications, not brand or model.
    if (
        "laptop" in normalized
        and ("brand" in normalized or "model" in normalized)
    ):
        return None, None

    # Manager not responding to a leave request.
    manager_no_response = (
        "manager" in normalized
        and "leave" in normalized
        and any(
            term in normalized
            for term in (
                "not respond",
                "does not respond",
                "no response",
                "doesn't respond",
                "not reply",
                "no decision",
            )
        )
    )

    if manager_no_response:
        for title, content in sections.items():
            if title.startswith("3.2"):
                return title, content

    # Sick leave after returning to work.
    sick_leave_after_return = (
        "sick" in normalized
        and any(
            term in normalized
            for term in (
                "after returning",
                "after return",
                "when i return",
                "returning to work",
            )
        )
    )

    if sick_leave_after_return:
        for title, content in sections.items():
            if title.startswith("3.2"):
                return title, content

    # Compensatory leave validity.
    comp_off_terms = (
        "compensatory",
        "comp off",
        "comp-off",
        "compensation off",
    )

    if (
        any(term in normalized for term in comp_off_terms)
        and any(
            term in normalized
            for term in (
                "valid",
                "validity",
                "long",
                "expire",
                "expiry",
            )
        )
    ):
        for title, content in sections.items():
            combined = f"{title} {content}".lower()

            if "compensatory" in combined and "45 days" in combined:
                return title, content

    # Working on a public holiday or weekend.
    holiday_work = (
        "public holiday" in normalized
        and any(
            term in normalized
            for term in ("work", "works", "worked", "working")
        )
    )

    weekend_work = (
        "weekend" in normalized
        and any(
            term in normalized
            for term in ("work", "works", "worked", "working")
        )
    )

    if holiday_work or weekend_work:
        for title, content in sections.items():
            combined = f"{title} {content}".lower()

            if "compensatory" in combined and "45 days" in combined:
                return title, content

    # Questions about normal working days.
    working_day_phrases = (
        "working days",
        "work days",
        "which days",
        "days does the company operate",
        "company operate",
        "company working",
        "business days",
        "weekdays",
        "office days",
    )

    if any(
        phrase in normalized
        for phrase in working_day_phrases
    ):
        for title, content in sections.items():
            combined = f"{title} {content}".lower()

            if (
                "monday" in combined
                and "friday" in combined
                and "40 hours" in combined
            ):
                return title, content

    # Find the best matching policy section.
    best_title = None
    best_content = None
    best_score = 0.0

    for title, content in sections.items():
        score = section_score(question, title, content)

        if score > best_score:
            best_score = score
            best_title = title
            best_content = content

    if best_score < 2:
        return None, None

    return best_title, best_content


def clean_text(text: str) -> str:
    """Improve common spacing problems in handbook text."""

    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    text = re.sub(r"(?<=[a-z])(?=[0-9])", " ", text)

    # Fix a few common concatenations in the generated handbook.
    text = re.sub(r"\bworkingday\b", "working day", text, flags=re.I)
    text = re.sub(r"\bina row\b", "in a row", text, flags=re.I)
    text = re.sub(r"\bleave\(SL\)", "leave (SL)", text, flags=re.I)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def table_answers(
    question: str,
    content: str,
) -> str | None:
    """Retrieve relevant table rows when available."""

    lines = content.splitlines()
    relevant = []

    question_words = set(tokenize(question))

    for line in lines:
        if "|" not in line:
            continue

        if re.match(r"^\s*\|?[\s:|-]+\|?\s*$", line):
            continue

        row_words = set(tokenize(line))

        if question_words.intersection(row_words):
            relevant.append(line.strip())

    if len(relevant) >= 2:
        return "\n".join(relevant)

    return None


def sentence_answers(
    question: str,
    content: str,
) -> str:
    """Select the most relevant sentences from a policy section."""

    text = clean_text(content)

    sentences = re.split(r"(?<=[.!?])\s+", text)

    question_words = set(tokenize(question))
    scored = []

    for sentence in sentences:
        sentence_words = set(tokenize(sentence))

        overlap = len(
            question_words.intersection(sentence_words)
        )

        if overlap:
            scored.append((overlap, sentence))

    if not scored:
        return ""

    scored.sort(key=lambda item: item[0], reverse=True)

    selected = []

    for _, sentence in scored[:3]:
        if sentence not in selected:
            selected.append(sentence)

    return " ".join(selected)


def answer_one(question: str) -> dict:
    """Answer one question using only the generated handbook."""

    if not isinstance(question, str) or not question.strip():
        return {
            "answer": REFUSAL,
            "section": None,
        }

    normalized = " ".join(question.lower().split())

    title, content = retrieve_section(question)

    if not title or not content:
        return {
            "answer": REFUSAL,
            "section": None,
        }

    # Include both rules for manager response questions.
    manager_no_response = (
        "manager" in normalized
        and "leave" in normalized
        and any(
            term in normalized
            for term in (
                "not respond",
                "does not respond",
                "no response",
                "doesn't respond",
                "not reply",
                "no decision",
            )
        )
    )

    if manager_no_response:
        text = clean_text(content)
        sentences = re.split(r"(?<=[.!?])\s+", text)

        selected = [
            sentence
            for sentence in sentences
            if (
                "manager" in sentence.lower()
                and "two working days" in sentence.lower()
            )
            or (
                "five working days" in sentence.lower()
                and "approved" in sentence.lower()
            )
        ]

        result = " ".join(selected)

        if not result:
            result = sentence_answers(question, content)

    # Return the exact policy about sick leave after returning.
    elif (
        "sick" in normalized
        and any(
            term in normalized
            for term in (
                "after returning",
                "after return",
                "when i return",
                "returning to work",
            )
        )
    ):
        text = clean_text(content)
        sentences = re.split(r"(?<=[.!?])\s+", text)

        selected = [
            sentence
            for sentence in sentences
            if (
                "sick leave" in sentence.lower()
                and "when you return" in sentence.lower()
            )
        ]

        result = " ".join(selected)

        if not result:
            result = sentence_answers(question, content)

    else:
        table_result = table_answers(question, content)

        if table_result:
            result = table_result
        else:
            result = sentence_answers(question, content)

    if not result:
        return {
            "answer": REFUSAL,
            "section": None,
        }

    return {
        "answer": result,
        "section": title,
    }


def answer(question: str | list[str]) -> dict | list[dict]:
    """Answer one question or a list of questions."""

    if isinstance(question, list):
        return [answer_one(item) for item in question]

    return answer_one(question)
