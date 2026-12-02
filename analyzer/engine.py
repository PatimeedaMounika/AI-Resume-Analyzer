
import re


# =====================================================
# 1. TECHNICAL SKILLS DATABASE
# =====================================================

SKILLS_DATABASE = {

    "Programming Languages": [
        "Python", "Java", "C", "C++", "C#",
        "JavaScript", "TypeScript", "PHP",
        "Ruby", "Go", "Kotlin", "Swift",
        "R", "Dart", "Scala"
    ],

    "Web Development": [
        "HTML", "CSS", "Bootstrap", "Tailwind CSS",
        "React", "Angular", "Vue.js", "Next.js",
        "Node.js", "Express.js", "Django", "Flask",
        "FastAPI", "Spring Boot", "ASP.NET",
        "REST API", "GraphQL"
    ],

    "Database": [
        "MySQL", "PostgreSQL", "MongoDB", "SQLite",
        "Oracle", "SQL Server", "Redis", "Firebase",
        "Cassandra", "MariaDB"
    ],

    "Tools and Technologies": [
        "Git", "GitHub", "GitLab", "Docker",
        "Kubernetes", "AWS", "Microsoft Azure",
        "Google Cloud", "Linux", "Jenkins",
        "Postman", "Figma", "VS Code"
    ],

    "Core Computer Science": [
        "Data Structures", "Algorithms",
        "Operating Systems", "Computer Networks",
        "DBMS", "OOP", "Object Oriented Programming",
        "Computer Architecture", "Software Engineering"
    ],

    "Data Science and AI": [
        "Machine Learning", "Deep Learning",
        "Artificial Intelligence",
        "Natural Language Processing",
        "Computer Vision", "Pandas", "NumPy",
        "TensorFlow", "PyTorch", "Scikit-learn",
        "Matplotlib", "OpenCV", "Generative AI"
    ],

    "Data Analytics and BI": [
        "Power BI", "Tableau", "Microsoft Excel",
        "Advanced Excel", "Statistics",
        "Data Analysis", "Data Visualization",
        "Looker Studio"
    ],

    "Mobile Development": [
        "Flutter", "React Native", "Android",
        "Android Development", "iOS Development"
    ],

    "Testing and Automation": [
        "Selenium", "Pytest", "JUnit",
        "Unit Testing", "Automation Testing",
        "Manual Testing", "Cypress"
    ]
}


# =====================================================
# 2. SKILL DETECTION
# =====================================================

def detect_skills(resume_text):

    detected_skills = {}

    if not resume_text:
        return detected_skills

    for category, skills in SKILLS_DATABASE.items():

        found = []

        # Check longer skill names first
        sorted_skills = sorted(
            skills,
            key=len,
            reverse=True
        )

        for skill in sorted_skills:

            # Avoid matching C inside C++ and C#
            if skill == "C":
                pattern = r'(?<!\w)C(?![+#\w])'

            else:
                pattern = (
                    r'(?<!\w)' +
                    re.escape(skill) +
                    r'(?!\w)'
                )

            if re.search(
                pattern,
                resume_text,
                re.IGNORECASE
            ):
                found.append(skill)

        if found:
            detected_skills[category] = found

    return detected_skills


# =====================================================
# 3. ATS SCORE BREAKDOWN
# =====================================================

def get_ats_score_breakdown(resume_text):

    text = resume_text.lower()
    breakdown = []

    # Resume sections
    sections = [
        "education",
        "experience",
        "skills",
        "projects",
        "certifications",
        "summary"
    ]

    for section in sections:

        found = bool(
            re.search(
                r'\b' + re.escape(section) + r'\b',
                text
            )
        )

        breakdown.append({
            'name': section.title(),
            'score': 10 if found else 0,
            'max_score': 10,
            'status': 'Complete' if found else 'Missing'
        })

    # Email validation
    email_found = bool(
        re.search(
            r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',
            resume_text
        )
    )

    breakdown.append({
        'name': 'Email',
        'score': 10 if email_found else 0,
        'max_score': 10,
        'status': 'Complete' if email_found else 'Missing'
    })

    # Phone number validation
    phone_found = bool(
        re.search(
            r'(?<!\d)(?:\+?\d{1,3}[-.\s]?)?\d{10}(?!\d)',
            resume_text
        )
    )

    breakdown.append({
        'name': 'Phone Number',
        'score': 10 if phone_found else 0,
        'max_score': 10,
        'status': 'Complete' if phone_found else 'Missing'
    })

    # Resume content length
    word_count = len(resume_text.split())

    length_found = word_count >= 150

    breakdown.append({
        'name': 'Content Length',
        'score': 10 if length_found else 0,
        'max_score': 10,
        'status': 'Good' if length_found else 'Too Short'
    })

    # Action verbs
    action_verbs = [
        "developed",
        "created",
        "designed",
        "implemented",
        "managed",
        "built",
        "improved",
        "analyzed",
        "optimized",
        "maintained",
        "deployed",
        "engineered"
    ]

    action_found = any(
        re.search(
            r'\b' + re.escape(verb) + r'\b',
            text
        )
        for verb in action_verbs
    )

    breakdown.append({
        'name': 'Action Verbs',
        'score': 10 if action_found else 0,
        'max_score': 10,
        'status': 'Found' if action_found else 'Not Found'
    })

    return breakdown


# =====================================================
# 4. CALCULATE ATS SCORE
# =====================================================

def calculate_ats_score(resume_text):

    breakdown = get_ats_score_breakdown(
        resume_text
    )

    total_score = sum(
        item['score']
        for item in breakdown
    )

    maximum_score = sum(
        item['max_score']
        for item in breakdown
    )

    if maximum_score == 0:
        return 0

    ats_score = round(
        (total_score / maximum_score) * 100
    )

    return min(ats_score, 100)


# =====================================================
# 5. GENERATE RESUME IMPROVEMENT SUGGESTIONS
# =====================================================

def generate_suggestions(resume_text, detected_skills):

    suggestions = []

    text = resume_text.lower()

    # Check important resume sections
    important_sections = [
        "education",
        "experience",
        "skills",
        "projects",
        "certifications",
        "summary"
    ]

    for section in important_sections:

        found = bool(
            re.search(
                r'\b' + re.escape(section) + r'\b',
                text
            )
        )

        if not found:

            suggestions.append(
                f"Consider adding a {section.title()} section."
            )

    # Check technical skills
    if not detected_skills:

        suggestions.append(
            "Add relevant technical skills to your resume."
        )

    # Check resume length
    word_count = len(resume_text.split())

    if word_count < 150:

        suggestions.append(
            "Your resume content appears short. "
            "Add relevant education, project and experience details."
        )

    # Check email
    email_found = bool(
        re.search(
            r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',
            resume_text
        )
    )

    if not email_found:

        suggestions.append(
            "Add a professional email address to your resume."
        )

    # Check phone number
    phone_found = bool(
        re.search(
            r'(?<!\d)(?:\+?\d{1,3}[-.\s]?)?\d{10}(?!\d)',
            resume_text
        )
    )

    if not phone_found:

        suggestions.append(
            "Add a valid contact phone number."
        )

    # Check action verbs
    action_verbs = [
        "developed", "created", "designed",
        "implemented", "managed", "built",
        "improved", "analyzed", "optimized",
        "maintained", "deployed", "engineered"
    ]

    action_found = any(
        re.search(
            r'\b' + re.escape(verb) + r'\b',
            text
        )
        for verb in action_verbs
    )

    if not action_found:

        suggestions.append(
            "Use strong action verbs such as Developed, "
            "Implemented, Designed and Optimized."
        )

    # Default suggestion
    if not suggestions:

        suggestions.append(
            "Good start! Continue improving your resume "
            "with measurable achievements and relevant projects."
        )

    return suggestions
