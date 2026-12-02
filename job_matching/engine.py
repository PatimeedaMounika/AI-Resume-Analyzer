
import re
from analyzer.engine import SKILLS_DATABASE


def extract_job_skills(job_description):

    found_skills = []

    for category, skills in SKILLS_DATABASE.items():

        for skill in skills:

            pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

            if re.search(pattern, job_description, re.IGNORECASE):

                if skill not in found_skills:
                    found_skills.append(skill)

    return found_skills


def compare_skills(resume, job_description):

    resume_skills = []

    for category, skills in resume.detected_skills.items():
        resume_skills.extend(skills)

    required_skills = extract_job_skills(job_description)

    resume_skill_set = {
        skill.lower() for skill in resume_skills
    }

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in resume_skill_set
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in resume_skill_set
    ]

    if required_skills:
        percentage = round(
            (len(matched_skills) / len(required_skills)) * 100,
            2
        )
    else:
        percentage = 0

    return {
        'matched_skills': matched_skills,
        'missing_skills': missing_skills,
        'match_percentage': percentage,
        'total_required_skills': len(required_skills),
        'total_matched_skills': len(matched_skills)
    }
