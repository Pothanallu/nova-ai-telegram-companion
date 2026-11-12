import re

UPPERCASE_TERMS = {
    "ai", "ml", "genai", "dbms", "sql", "os", "dsa", "oop",
    "oops", "it", "cs", "cse", "tcs", "api", "ui", "ux", "iot", "aws"
}

INVALID_NAME_WORDS = {
    "student", "engineer", "developer", "teacher", "doctor",
    "happy", "sad", "excited", "tired", "working", "learning",
    "preparing", "studying", "nervous", "anxious", "stressed",
    "bored", "fine", "good", "great", "okay", "ok", "ready",
    "back", "here", "done", "cooked", "fried"
}

INVALID_PROFESSION_PHRASES = {
    "student", "bit nervous", "little nervous", "bit tired",
    "little tired", "bit stressed", "huge fan", "big fan",
    "beginner", "fresher"
}


def clean_title(text: str) -> str:
    """Formats text cleanly while keeping tech acronyms uppercase."""
    cleaned = text.strip(" .,;!?\"'")
    words = []
    for word in cleaned.split():
        if word.lower() in UPPERCASE_TERMS:
            words.append(word.upper())
        else:
            words.append(word.capitalize())
    return " ".join(words)


def extract_memories(message: str):
    memories = []

    if not message or not message.strip():
        return memories

    msg = message.lower().strip()

    # ---------------------
    # 1. NAME
    # ---------------------
    name_patterns = [
        r"my name is\s+([a-zA-Z ]+?)(?:[.,;!?]|$)",
        r"you can call me\s+([a-zA-Z ]+?)(?:[.,;!?]|$)",
        r"call me\s+([a-zA-Z ]+?)(?:[.,;!?]|$)",
        r"myself is\s+([a-zA-Z ]+?)(?:[.,;!?]|$)",
        r"myself\s+([a-zA-Z ]+?)(?:[.,;!?]|$)"
    ]

    name_found = False
    for pattern in name_patterns:
        match = re.search(pattern, msg)
        if match:
            raw_name = match.group(1).strip()
            if 1 <= len(raw_name.split()) <= 4 and raw_name not in INVALID_NAME_WORDS:
                memories.append(("name", clean_title(raw_name)))
                name_found = True
            break

    # ---------------------
    # 2. I'M <NAME>
    # ---------------------
    if not name_found:
        match = re.search(r"^(?:hi\s+|hey\s+|hello\s+)?i'm\s+([a-zA-Z ]+?)(?:[.,;!?]|$)", msg)
        if match:
            candidate_raw = match.group(1).strip()
            candidate_words = candidate_raw.split()
            if (
                1 <= len(candidate_words) <= 3
                and candidate_raw not in INVALID_NAME_WORDS
                and not any(w in INVALID_NAME_WORDS for w in candidate_words)
            ):
                memories.append(("name", clean_title(candidate_raw)))

    # ---------------------
    # 3. GOALS
    # ---------------------
    goal_patterns = [
        r"my goal is to\s+([^.,;!?]+)",
        r"my goal is\s+([^.,;!?]+)",
        r"i want to become\s+([^.,;!?]+)",
        r"i want to be\s+([^.,;!?]+)",
        r"my dream is to become\s+([^.,;!?]+)",
        r"i dream of becoming\s+([^.,;!?]+)"
    ]

    for pattern in goal_patterns:
        match = re.search(pattern, msg)
        if match:
            goal_val = clean_title(match.group(1))
            if goal_val:
                memories.append(("goal", goal_val))
            break

    # ---------------------
    # 4. EXAM / INTERVIEW PREPARATION
    # ---------------------
    prep_match = re.search(
        r"(?:i am|i'm|im) preparing for\s+([^.,;!?]+)",
        msg
    )
    if prep_match:
        prep_val = clean_title(prep_match.group(1))
        if prep_val:
            memories.append(("preparing_for", prep_val))
            # If user didn't state a separate goal in the same message, also update goal
            if not any(m[0] == "goal" for m in memories):
                memories.append(("goal", f"Preparing For {prep_val}"))

    # ---------------------
    # 5. INTERESTS
    # ---------------------
    interest_patterns = [
        r"i am interested in\s+([^.,;!?]+)",
        r"i'm interested in\s+([^.,;!?]+)",
        r"my interests are\s+([^.,;!?]+)",
        r"i really like\s+([^.,;!?]+)",
        r"i like\s+([^.,;!?]+)",
        r"i love\s+([^.,;!?]+)",
        r"i enjoy\s+([^.,;!?]+)"
    ]

    for pattern in interest_patterns:
        match = re.search(pattern, msg)
        if match:
            interests_text = match.group(1)
            interests = re.split(r",|\band\b|&", interests_text)
            for item in interests:
                cleaned_item = clean_title(item)
                if cleaned_item and len(cleaned_item.split()) <= 5:
                    memories.append(("interest", cleaned_item))
            break

    # ---------------------
    # 6. SKILLS & FAVORITE SUBJECTS
    # ---------------------
    skill_patterns = [
        r"my favorite subjects are\s+([^.,;!?]+)",
        r"my favorite subject is\s+([^.,;!?]+)",
        r"my skills are\s+([^.,;!?]+)",
        r"i am good at\s+([^.,;!?]+)",
        r"i'm good at\s+([^.,;!?]+)",
        r"i know\s+([^.,;!?]+)"
    ]

    for pattern in skill_patterns:
        match = re.search(pattern, msg)
        if match:
            skills_text = match.group(1)
            # Ignore conversational phrases like "i know that" or "i know right"
            if skills_text.strip() in {"that", "right", "it", "this", "what you mean"}:
                continue

            skills = re.split(r",|\band\b|&", skills_text)
            for skill in skills:
                cleaned_skill = clean_title(skill)
                if cleaned_skill and len(cleaned_skill.split()) <= 4:
                    memories.append(("skill", cleaned_skill))
            break

    # ---------------------
    # 7. CITY
    # ---------------------
    city_match = re.search(
        r"(?:i live in|i am from|i'm from)\s+([^.,;!?]+)",
        msg
    )
    if city_match:
        city_val = clean_title(city_match.group(1))
        if city_val and len(city_val.split()) <= 4:
            memories.append(("city", city_val))

    # ---------------------
    # 8. FAVORITES & HOBBIES
    # ---------------------
    favorite_patterns = {
        "favorite_movie": r"my favorite movie is\s+([^.,;!?]+)",
        "favorite_food": r"my favorite food is\s+([^.,;!?]+)",
        "favorite_genre": r"my favorite genre is\s+([^.,;!?]+)",
        "hobby": r"my hobby is\s+([^.,;!?]+)"
    }

    for memory_type, pattern in favorite_patterns.items():
        match = re.search(pattern, msg)
        if match:
            val = clean_title(match.group(1))
            if val:
                memories.append((memory_type, val))

    # ---------------------
    # 9. EDUCATION STATUS & FIELD
    # ---------------------
    education_patterns = [
        r"\bi am a student\b",
        r"\bi'm a student\b",
        r"\bim a student\b",
        r"\bi am studying\b",
        r"\bi'm studying\b"
    ]

    for pattern in education_patterns:
        if re.search(pattern, msg):
            memories.append(("education_status", "Student"))
            break

    study_match = re.search(
        r"(?:i study|i am studying|i'm studying|i completed my graduation in)\s+([^.,;!?]+)",
        msg
    )
    if study_match:
        field_val = clean_title(study_match.group(1))
        if field_val and len(field_val.split()) <= 6:
            memories.append(("field_of_study", field_val))

    # ---------------------
    # 10. COLLEGE YEAR
    # ---------------------
    year_patterns = {
        "first year": "1st Year",
        "second year": "2nd Year",
        "third year": "3rd Year",
        "final year": "Final Year",
        "fourth year": "Final Year"
    }

    for text, value in year_patterns.items():
        if text in msg:
            memories.append(("college_year", value))
            break

    # ---------------------
    # 11. PROFESSION / EMPLOYMENT
    # ---------------------
    job_patterns = [
        r"i work as an\s+([^.,;!?]+)",
        r"i work as a\s+([^.,;!?]+)",
        r"my profession is\s+([^.,;!?]+)",
        r"i am an\s+([a-zA-Z ]+?)(?:[.,;!?]|$)",
        r"i am a\s+([a-zA-Z ]+?)(?:[.,;!?]|$)"
    ]

    for pattern in job_patterns:
        match = re.search(pattern, msg)
        if match:
            raw_prof = match.group(1).strip()
            if (
                1 <= len(raw_prof.split()) <= 4
                and raw_prof not in INVALID_PROFESSION_PHRASES
                and not any(w in INVALID_NAME_WORDS for w in raw_prof.split())
            ):
                memories.append(("profession", clean_title(raw_prof)))
            break

    # ---------------------
    # 12. COMPANY
    # ---------------------
    company_match = re.search(
        r"(?:i work at|i got selected in|i am joining)\s+([^.,;!?]+)",
        msg
    )
    if company_match:
        comp_val = clean_title(company_match.group(1))
        if comp_val and len(comp_val.split()) <= 5:
            memories.append(("company", comp_val))

    return memories