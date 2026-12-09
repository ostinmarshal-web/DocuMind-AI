
import re


def extract_technical_skills(context: str):
    """
    Extract explicitly labelled Technical Skills sections
    from the retrieved document context.
    """

    skills_by_source = {}

    sections = re.split(
        r"(?=Source: )",
        context
    )

    for section in sections:

        source_match = re.search(
            r"Source:\s*(.+)",
            section
        )

        if not source_match:
            continue

        source = source_match.group(1).strip()

        skills_match = re.search(
            r"Technical Skills:\s*(.*?)(?:Soft Skills:|$)",
            section,
            re.IGNORECASE | re.DOTALL
        )

        if not skills_match:
            continue

        skills_text = skills_match.group(1)

        skills = [
            skill.strip()
            for skill in skills_text.split(",")
            if skill.strip()
        ]

        skills_by_source[source] = skills

    return skills_by_source


def find_common_skills(skills_by_source: dict):
    """
    Find skills shared by all retrieved documents.
    """

    if len(skills_by_source) < 2:
        return []

    skill_sets = [
        {skill.casefold(): skill for skill in skills}
        for skills in skills_by_source.values()
    ]

    common_skill_keys = set(skill_sets[0])

    for skill_set in skill_sets[1:]:
        common_skill_keys.intersection_update(skill_set)

    return [
        skill_sets[0][skill]
        for skill in skill_sets[0]
        if skill in common_skill_keys
    ]
