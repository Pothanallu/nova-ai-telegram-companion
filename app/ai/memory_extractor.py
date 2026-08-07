import re

def extract_memories(message):

    memories = []

    msg = message.lower().strip()

    # ---------------------
    # NAME
    # ---------------------

    name_patterns = [
        r"my name is\s+([a-zA-Z ]+)",
        r"call me\s+([a-zA-Z ]+)",
        r"you can call me\s+([a-zA-Z ]+)",
        r"myself is\s+([a-zA-Z ]+)",
        r"myself\s+([a-zA-Z ]+)"
    ]

    for pattern in name_patterns:

        match = re.search(pattern, msg)

        if match:

            name = match.group(1).strip().title()

            if 1 <= len(name.split()) <= 4:

                memories.append(
                    (
                        "name",
                        name
                    )
                )

            break


    # ---------------------
    # I'M <NAME>
    # ---------------------

    match = re.search(
        r"i'm\s+([a-zA-Z ]+)$",
        msg
    )

    if match:

        candidate = match.group(1).strip().title()

        invalid_words = {
            "Student",
            "Engineer",
            "Developer",
            "Teacher",
            "Doctor",
            "Happy",
            "Sad",
            "Excited",
            "Tired",
            "Working",
            "Learning",
            "Preparing",
            "Studying"
        }

        if (
            len(candidate.split()) <= 3
            and candidate not in invalid_words
        ):

            memories.append(
                (
                    "name",
                    candidate
                )
            )

    # ---------------------
    # GOALS
    # ---------------------

    goal_patterns = [
        r"i want to become\s+(.+)",
        r"i want to be\s+(.+)",
        r"my goal is\s+(.+)",
        r"my dream is to become\s+(.+)",
        r"i dream of becoming\s+(.+)",
        r"i am preparing for\s+(.+)",
        r"i'm preparing for\s+(.+)"
    ]

    for pattern in goal_patterns:

        match = re.search(pattern, msg)

        if match:

            memories.append(
                (
                    "goal",
                    match.group(1).strip().title()
                )
            )

            break

    # ---------------------
    # INTERESTS
    # ---------------------

    interest_patterns = [
        r"i like\s+(.+)",
        r"i love\s+(.+)",
        r"i enjoy\s+(.+)",
        r"i am interested in\s+(.+)",
        r"i'm interested in\s+(.+)"
    ]

    for pattern in interest_patterns:

        match = re.search(pattern, msg)

        if match:

            interests_text = match.group(1)

            interests = re.split(
                r",| and | & ",
                interests_text
            )

            for interest in interests:

                interest = interest.strip().title()

                if interest:
                    memories.append(
                        (
                            "interest",
                            interest
                        )
                    )

            break

    # ---------------------
    # SKILLS
    # ---------------------

    skill_patterns = [
        r"i know\s+(.+)",
        r"i am good at\s+(.+)",
        r"i'm good at\s+(.+)",
        r"my skills are\s+(.+)"
    ]

    for pattern in skill_patterns:

        match = re.search(pattern, msg)

        if match:

            skills = re.split(
                r",| and | & ",
                match.group(1)
            )

            for skill in skills:

                skill = skill.strip().title()

                if skill:
                    memories.append(
                        (
                            "skill",
                            skill
                        )
                    )

            break

    # ---------------------
    # CITY
    # ---------------------

    match = re.search(
        r"i live in\s+(.+)",
        msg
    )

    if match:

        memories.append(
            (
                "city",
                match.group(1).strip().title()
            )
        )

    # ---------------------
    # PROFESSION
    # ---------------------

    match = re.search(
        r"i am a\s+(.+)",
        msg
    )

    if match:

        profession = match.group(1).strip().title()

        if len(profession.split()) <= 5:

            memories.append(
                (
                    "profession",
                    profession
                )
            )

    # ---------------------
    # FAVORITES
    # ---------------------

    favorite_patterns = {
        "favorite_movie":
            r"my favorite movie is\s+(.+)",

        "favorite_food":
            r"my favorite food is\s+(.+)",

        "favorite_genre":
            r"my favorite genre is\s+(.+)",

        "hobby":
            r"my hobby is\s+(.+)"
    }

    for memory_type, pattern in favorite_patterns.items():

        match = re.search(pattern, msg)

        if match:

            memories.append(
                (
                    memory_type,
                    match.group(1).strip().title()
                )
            )
    
    # ---------------------
    # EDUCATION STATUS
    # ---------------------

    education_patterns = [
        r"i am a student",
        r"i'm a student",
        r"im a student",
        r"i am studying",
        r"i'm studying"
    ]

    for pattern in education_patterns:

        if re.search(pattern, msg):

            memories.append(
                (
                    "education_status",
                    "Student"
                )
            )

            break


    # ---------------------
    # CURRENT EDUCATION
    # ---------------------

    match = re.search(
        r"i study\s+(.+)",
        msg
    )

    if match:

        memories.append(
            (
                "field_of_study",
                match.group(1).strip().title()
            )
        )


    # ---------------------
    # COLLEGE YEAR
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

            memories.append(
                (
                    "college_year",
                    value
                )
            )

            break


    # ---------------------
    # EMPLOYMENT
    # ---------------------

    job_patterns = [
        r"i am an\s+(.+)",
        r"i am a\s+(.+)",
        r"i work as a\s+(.+)",
        r"i work as an\s+(.+)"
    ]

    for pattern in job_patterns:

        match = re.search(pattern, msg)

        if match:

            profession = match.group(1).strip().title()

            if len(profession.split()) <= 5:

                memories.append(
                    (
                        "profession",
                        profession
                    )
                )

            break


    # ---------------------
    # COMPANY
    # ---------------------

    match = re.search(
        r"i work at\s+(.+)",
        msg
    )

    if match:

        memories.append(
            (
                "company",
                match.group(1).strip().title()
            )
        )


    # ---------------------
    # EXAM PREPARATION
    # ---------------------

    match = re.search(
        r"i am preparing for\s+(.+)",
        msg
    )

    if match:

        memories.append(
            (
                "preparing_for",
                match.group(1).strip().title()
            )
        )

    return memories