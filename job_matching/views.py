
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q

from .forms import JobMatchForm, ProjectSubmissionForm

from .models import (
    JobMatch,
    LearningProgress,
    DailyLearningTask,
    WeeklyMiniProject,
    MiniProjectSubmission
)

from .engine import compare_skills


# ==========================================
# LEARNING RESOURCES DATABASE
# ==========================================

LEARNING_RESOURCES = {
    "python": {
        "duration": "2 Weeks",
        "topics": [
            "Python Basics and Syntax",
            "Variables and Data Types",
            "Conditional Statements and Loops",
            "Functions and Modules",
            "Lists, Tuples, Sets and Dictionaries",
            "Object-Oriented Programming"
        ],
        "youtube": "https://www.youtube.com/results?search_query=python+full+course+for+beginners",
        "documentation": "https://docs.python.org/3/tutorial/",
        "practice": [
            "Create a calculator using Python",
            "Build a number guessing game",
            "Create a student marks management program"
        ]
    },

    "django": {
        "duration": "2 Weeks",
        "topics": [
            "Introduction to Django",
            "Django Project and App Structure",
            "Models and Database",
            "Views and URL Routing",
            "Templates and Template Inheritance",
            "Forms and User Authentication"
        ],
        "youtube": "https://www.youtube.com/results?search_query=django+full+course+for+beginners",
        "documentation": "https://docs.djangoproject.com/en/stable/",
        "practice": [
            "Build a personal portfolio website",
            "Create a student management system",
            "Build a simple blog application"
        ]
    },

    "sql": {
        "duration": "1 Week",
        "topics": [
            "Introduction to SQL",
            "DDL and DML Commands",
            "SELECT, WHERE and ORDER BY",
            "Aggregate Functions",
            "Joins and Subqueries",
            "Constraints and Keys"
        ],
        "youtube": "https://www.youtube.com/results?search_query=sql+full+course+for+beginners",
        "documentation": "https://www.w3schools.com/sql/",
        "practice": [
            "Create a student database",
            "Write queries using JOIN",
            "Build a small employee database"
        ]
    },

    "mysql": {
        "duration": "1 Week",
        "topics": [
            "Introduction to MySQL",
            "Database and Table Creation",
            "Insert, Update and Delete",
            "Filtering and Sorting Data",
            "Joins and Relationships",
            "Database Design"
        ],
        "youtube": "https://www.youtube.com/results?search_query=mysql+full+course+for+beginners",
        "documentation": "https://dev.mysql.com/doc/",
        "practice": [
            "Create a library database",
            "Practice SQL joins",
            "Build a simple inventory database"
        ]
    },

    "javascript": {
        "duration": "2 Weeks",
        "topics": [
            "JavaScript Fundamentals",
            "Variables and Data Types",
            "Operators and Conditions",
            "Functions and Arrays",
            "Objects and DOM Manipulation",
            "Events and Async JavaScript"
        ],
        "youtube": "https://www.youtube.com/results?search_query=javascript+full+course+for+beginners",
        "documentation": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
        "practice": [
            "Build a calculator",
            "Create a to-do list",
            "Build an interactive quiz application"
        ]
    },

    "html": {
        "duration": "4 Days",
        "topics": [
            "HTML Document Structure",
            "Headings and Paragraphs",
            "Links and Images",
            "Tables and Lists",
            "Forms and Input Elements"
        ],
        "youtube": "https://www.youtube.com/results?search_query=html+full+course+for+beginners",
        "documentation": "https://developer.mozilla.org/en-US/docs/Web/HTML",
        "practice": [
            "Create a personal profile page",
            "Build a registration form",
            "Create a simple portfolio page"
        ]
    },

    "css": {
        "duration": "1 Week",
        "topics": [
            "CSS Selectors and Properties",
            "Colors and Typography",
            "Box Model",
            "Flexbox and Grid",
            "Responsive Web Design"
        ],
        "youtube": "https://www.youtube.com/results?search_query=css+full+course+for+beginners",
        "documentation": "https://developer.mozilla.org/en-US/docs/Web/CSS",
        "practice": [
            "Style a personal portfolio",
            "Create a responsive navigation bar",
            "Design a responsive landing page"
        ]
    },

    "react": {
        "duration": "2 Weeks",
        "topics": [
            "Introduction to React",
            "Components and JSX",
            "Props and State",
            "Event Handling",
            "Hooks",
            "React Router"
        ],
        "youtube": "https://www.youtube.com/results?search_query=react+js+full+course+for+beginners",
        "documentation": "https://react.dev/learn",
        "practice": [
            "Build a counter application",
            "Create a to-do list",
            "Build a weather dashboard"
        ]
    },

    "java": {
        "duration": "2 Weeks",
        "topics": [
            "Java Fundamentals",
            "Variables and Data Types",
            "Control Statements",
            "Arrays and Strings",
            "Object-Oriented Programming",
            "Exception Handling"
        ],
        "youtube": "https://www.youtube.com/results?search_query=java+full+course+for+beginners",
        "documentation": "https://dev.java/learn/",
        "practice": [
            "Create a calculator using Java",
            "Build a student management program",
            "Create a banking application"
        ]
    },

    "machine learning": {
        "duration": "3 Weeks",
        "topics": [
            "Introduction to Machine Learning",
            "Python for Machine Learning",
            "Data Preprocessing",
            "Supervised Learning",
            "Unsupervised Learning",
            "Model Evaluation"
        ],
        "youtube": "https://www.youtube.com/results?search_query=machine+learning+full+course+for+beginners",
        "documentation": "https://scikit-learn.org/stable/user_guide.html",
        "practice": [
            "Build a house price prediction model",
            "Create a spam email classifier",
            "Build a student performance prediction model"
        ]
    },

    "git": {
        "duration": "4 Days",
        "topics": [
            "Introduction to Git",
            "Git Initialization",
            "Add and Commit",
            "Branches and Merging",
            "GitHub and Remote Repositories"
        ],
        "youtube": "https://www.youtube.com/results?search_query=git+github+full+course+for+beginners",
        "documentation": "https://git-scm.com/doc",
        "practice": [
            "Create a Git repository",
            "Upload a project to GitHub",
            "Practice branching and merging"
        ]
    }
}


# ==========================================
# AUTOMATIC WEEKLY LEARNING SCHEDULE
# ==========================================

def generate_weekly_schedule(skill, resource):

    topics = resource.get("topics", [])

    if not topics:
        topics = [
            f"Introduction to {skill}",
            f"Core concepts of {skill}",
            f"Practical exercises in {skill}",
            f"Mini project using {skill}"
        ]

    weeks = []
    topics_per_week = 3

    for index in range(0, len(topics), topics_per_week):

        week_topics = topics[index:index + topics_per_week]

        weeks.append({
            "week_number": len(weeks) + 1,
            "title": f"Week {len(weeks) + 1}",
            "topics": week_topics
        })

    return weeks


# ==========================================
# GENERATE DAILY TASK TITLES
# ==========================================

def generate_daily_task_titles(skill, week, resource):

    topics = week.get("topics", [])
    practice_tasks = resource.get("practice", [])

    daily_tasks = []

    for topic in topics[:3]:
        daily_tasks.append(
            f"Learn and understand: {topic}"
        )

    for index in range(3):

        if index < len(practice_tasks):
            daily_tasks.append(
                f"Practice: {practice_tasks[index]}"
            )
        else:
            daily_tasks.append(
                f"Practice important {skill} concepts"
            )

    daily_tasks.append(
        f"Revise Week {week['week_number']} topics and build a mini project using {skill}"
    )

    while len(daily_tasks) < 7:
        daily_tasks.insert(
            -1,
            f"Practice additional {skill} exercises"
        )

    return daily_tasks[:7]


# ==========================================
# WEEKLY MINI PROJECT GENERATOR
# ==========================================

MINI_PROJECTS = {

    "python": [
        {
            "title": "Python Calculator",
            "description": "Build a calculator using Python that performs basic arithmetic operations.",
            "requirements": [
                "Accept two numbers from the user",
                "Perform addition, subtraction, multiplication and division",
                "Use conditional statements",
                "Display the result clearly"
            ]
        },
        {
            "title": "Number Guessing Game",
            "description": "Create a number guessing game using Python.",
            "requirements": [
                "Generate a random number",
                "Accept guesses from the user",
                "Display higher or lower hints",
                "Count the number of attempts"
            ]
        }
    ],

    "django": [
        {
            "title": "Student Management System",
            "description": "Build a Django application to manage student records.",
            "requirements": [
                "Create a Student model",
                "Add student records",
                "Display student details",
                "Update and delete student records"
            ]
        },
        {
            "title": "Django Blog Application",
            "description": "Create a simple blog application using Django.",
            "requirements": [
                "Create a Blog model",
                "Add blog posts",
                "Display all blog posts",
                "Create a detailed post page"
            ]
        }
    ],

    "sql": [
        {
            "title": "Student Database Management",
            "description": "Design and manage a student database using SQL.",
            "requirements": [
                "Create a student table",
                "Insert student records",
                "Retrieve records using SELECT",
                "Practice WHERE and ORDER BY",
                "Use aggregate functions"
            ]
        },
        {
            "title": "Employee Database",
            "description": "Create an employee database and practice SQL queries.",
            "requirements": [
                "Create employee and department tables",
                "Insert sample records",
                "Perform JOIN operations",
                "Use GROUP BY and aggregate functions"
            ]
        }
    ],

    "mysql": [
        {
            "title": "Library Database",
            "description": "Create a database to manage books and library members.",
            "requirements": [
                "Create Books and Members tables",
                "Insert sample data",
                "Update and delete records",
                "Create relationships between tables"
            ]
        }
    ],

    "javascript": [
        {
            "title": "Interactive To-Do List",
            "description": "Build a to-do list application using JavaScript.",
            "requirements": [
                "Add new tasks",
                "Display all tasks",
                "Mark tasks as completed",
                "Delete tasks",
                "Use DOM manipulation"
            ]
        },
        {
            "title": "Interactive Quiz Application",
            "description": "Create a quiz application with score calculation.",
            "requirements": [
                "Display multiple-choice questions",
                "Accept user answers",
                "Calculate the score",
                "Display final results"
            ]
        }
    ],

    "html": [
        {
            "title": "Personal Profile Website",
            "description": "Create a personal profile webpage using HTML.",
            "requirements": [
                "Create an HTML document",
                "Add headings and paragraphs",
                "Add images and links",
                "Create a contact form"
            ]
        }
    ],

    "css": [
        {
            "title": "Responsive Portfolio Design",
            "description": "Design a responsive portfolio website using CSS.",
            "requirements": [
                "Use CSS selectors",
                "Apply colors and typography",
                "Use Flexbox or Grid",
                "Add responsive media queries"
            ]
        }
    ],

    "react": [
        {
            "title": "React To-Do Application",
            "description": "Build a task management application using React.",
            "requirements": [
                "Create React components",
                "Use state to store tasks",
                "Add and delete tasks",
                "Mark tasks as completed"
            ]
        }
    ],

    "java": [
        {
            "title": "Java Banking Application",
            "description": "Create a basic banking application using Java.",
            "requirements": [
                "Create a Bank Account class",
                "Implement deposit functionality",
                "Implement withdrawal functionality",
                "Display account balance"
            ]
        }
    ],

    "machine learning": [
        {
            "title": "Student Performance Prediction",
            "description": "Build a beginner-level machine learning model to predict student performance.",
            "requirements": [
                "Collect or prepare a sample dataset",
                "Clean and preprocess the data",
                "Train a basic prediction model",
                "Evaluate model performance"
            ]
        }
    ],

    "git": [
        {
            "title": "GitHub Project Repository",
            "description": "Create a Git repository and publish a project on GitHub.",
            "requirements": [
                "Initialize a Git repository",
                "Add and commit files",
                "Create a GitHub repository",
                "Push project code to GitHub"
            ]
        }
    ]
}


def generate_weekly_mini_project(skill, week_number):

    skill_key = skill.lower().strip()
    projects = MINI_PROJECTS.get(skill_key, [])

    if projects:
        project = projects[(week_number - 1) % len(projects)]
        return project

    return {
        "title": f"{skill} Practical Project - Week {week_number}",
        "description": (
            f"Build a beginner-friendly practical project "
            f"using the concepts learned in {skill}."
        ),
        "requirements": [
            f"Understand the fundamentals of {skill}",
            f"Practice important {skill} concepts",
            f"Implement a working solution",
            "Test and improve your project",
            "Document your project"
        ]
    }


# ==========================================
# JOB MATCH VIEW
# ==========================================

@login_required
def job_match_view(request):

    if request.method == 'POST':

        form = JobMatchForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            job_match = form.save(commit=False)
            job_match.user = request.user

            resume = get_object_or_404(
                request.user.resumes,
                id=job_match.resume.id
            )

            results = compare_skills(
                resume,
                job_match.job_description
            )

            job_match.matched_skills = results['matched_skills']
            job_match.missing_skills = results['missing_skills']
            job_match.match_percentage = results['match_percentage']

            job_match.save()

            messages.success(
                request,
                "Job matching completed successfully!"
            )

            return redirect(
                'job_match_report',
                match_id=job_match.id
            )

    else:
        form = JobMatchForm(user=request.user)

    return render(
        request,
        'job_matching/match.html',
        {'form': form}
    )


# ==========================================
# JOB MATCH REPORT + PERSONALIZED ROADMAP
# ==========================================

@login_required
def job_match_report(request, match_id):

    job_match = get_object_or_404(
        JobMatch,
        id=match_id,
        user=request.user
    )

    missing_skills = job_match.missing_skills or []

    if isinstance(missing_skills, str):
        missing_skills = [
            skill.strip()
            for skill in missing_skills.split(",")
            if skill.strip()
        ]

    missing_skill_roadmap = []

    total_topics = 0
    completed_topics = 0

    total_daily_tasks = 0
    completed_daily_tasks = 0

    for skill in missing_skills:

        skill = str(skill).strip()

        if not skill:
            continue

        skill_key = skill.lower()
        resource = LEARNING_RESOURCES.get(skill_key)

        if not resource:

            search_query = skill.replace(" ", "+")

            resource = {
                "duration": "1 Week",
                "topics": [
                    f"Introduction to {skill}",
                    f"{skill} Fundamentals",
                    f"Important Concepts in {skill}",
                    f"Practical Applications of {skill}"
                ],
                "youtube": (
                    "https://www.youtube.com/results?search_query="
                    + search_query
                    + "+tutorial+for+beginners"
                ),
                "documentation": "https://developer.mozilla.org/",
                "practice": [
                    f"Learn the basics of {skill}",
                    f"Complete beginner exercises in {skill}",
                    f"Build a small project using {skill}"
                ]
            }

        # ==================================
        # INDIVIDUAL TOPIC PROGRESS
        # ==================================

        topic_progress = []

        for topic in resource["topics"]:

            progress, created = LearningProgress.objects.get_or_create(
                user=request.user,
                job_match=job_match,
                skill=skill,
                topic=topic
            )

            topic_progress.append({
                "name": topic,
                "progress_id": progress.id,
                "is_completed": progress.is_completed
            })

            total_topics += 1

            if progress.is_completed:
                completed_topics += 1

        # ==================================
        # GENERATE WEEKLY SCHEDULE
        # ==================================

        weekly_schedule = generate_weekly_schedule(
            skill,
            resource
        )

        topic_lookup = {
            topic["name"]: topic
            for topic in topic_progress
        }

        for week in weekly_schedule:

            updated_topics = []

            for topic_name in week["topics"]:

                topic_data = topic_lookup.get(topic_name)

                if topic_data:
                    updated_topics.append(topic_data)

            week["topics"] = updated_topics
            week["total_topics"] = len(updated_topics)

            week["completed_topics"] = sum(
                1
                for topic in updated_topics
                if topic["is_completed"]
            )

            week["pending_topics"] = (
                week["total_topics"] - week["completed_topics"]
            )

            week["progress_percentage"] = (
                round(
                    week["completed_topics"] /
                    week["total_topics"] * 100
                )
                if week["total_topics"] > 0
                else 0
            )

            # ==================================
            # GENERATE DAILY TASKS
            # ==================================

            daily_task_titles = generate_daily_task_titles(
                skill,
                week,
                resource
            )

            week["daily_tasks"] = []

            for day_index, task_title in enumerate(
                daily_task_titles,
                start=1
            ):

                daily_task, created = DailyLearningTask.objects.get_or_create(
                    user=request.user,
                    job_match=job_match,
                    skill=skill,
                    week_number=week["week_number"],
                    day_number=day_index,
                    defaults={
                        "task_title": task_title
                    }
                )

                week["daily_tasks"].append({
                    "id": daily_task.id,
                    "day_number": daily_task.day_number,
                    "task_title": daily_task.task_title,
                    "is_completed": daily_task.is_completed
                })

                total_daily_tasks += 1

                if daily_task.is_completed:
                    completed_daily_tasks += 1

            # ==================================
            # WEEKLY DAILY-TASK PROGRESS
            # ==================================

            week["daily_completed"] = sum(
                1
                for task in week["daily_tasks"]
                if task["is_completed"]
            )

            week["daily_total"] = len(week["daily_tasks"])

            week["daily_percentage"] = (
                round(
                    week["daily_completed"] /
                    week["daily_total"] * 100
                )
                if week["daily_total"] > 0
                else 0
            )

            # ==================================
            # GENERATE WEEKLY MINI PROJECT
            # ==================================

            project_data = generate_weekly_mini_project(
                skill,
                week["week_number"]
            )

            mini_project, created = WeeklyMiniProject.objects.get_or_create(
                user=request.user,
                job_match=job_match,
                skill=skill,
                week_number=week["week_number"],
                defaults={
                    "project_title": project_data["title"],
                    "description": project_data["description"],
                    "requirements": project_data["requirements"]
                }
            )

            # ==================================
            # GET PROJECT SUBMISSION
            # ==================================

            submission, submission_created = (
                MiniProjectSubmission.objects.get_or_create(
                    user=request.user,
                    weekly_project=mini_project
                )
            )

            week["mini_project"] = {
                "id": mini_project.id,
                "title": mini_project.project_title,
                "description": mini_project.description,
                "requirements": mini_project.requirements,
                "is_completed": mini_project.is_completed,

                "submission_form": ProjectSubmissionForm(
                    instance=submission
                ),

                "is_submitted": submission.is_submitted,
                "github_url": submission.github_url,
                "live_url": submission.live_url,
                "submission_description": submission.description
            }

        # ==================================
        # ADD SKILL ROADMAP
        # ==================================

        missing_skill_roadmap.append({
            "skill": skill,
            "duration": resource["duration"],
            "topics": topic_progress,
            "weekly_schedule": weekly_schedule,
            "youtube": resource["youtube"],
            "documentation": resource["documentation"],
            "practice": resource["practice"]
        })

    # ======================================
    # OVERALL LEARNING PROGRESS
    # ======================================

    pending_topics = total_topics - completed_topics

    progress_percentage = 0

    if total_topics > 0:
        progress_percentage = round(
            (completed_topics / total_topics) * 100
        )

    # ======================================
    # OVERALL DAILY TASK PROGRESS
    # ======================================

    pending_daily_tasks = (
        total_daily_tasks - completed_daily_tasks
    )

    daily_progress_percentage = 0

    if total_daily_tasks > 0:
        daily_progress_percentage = round(
            completed_daily_tasks / total_daily_tasks * 100
        )

    context = {
        "job_match": job_match,
        "missing_skill_roadmap": missing_skill_roadmap,
        "total_topics": total_topics,
        "completed_topics": completed_topics,
        "pending_topics": pending_topics,
        "progress_percentage": progress_percentage,
        "total_daily_tasks": total_daily_tasks,
        "completed_daily_tasks": completed_daily_tasks,
        "pending_daily_tasks": pending_daily_tasks,
        "daily_progress_percentage": daily_progress_percentage
    }

    return render(
        request,
        "job_matching/report.html",
        context
    )


# ==========================================
# TOGGLE LEARNING TOPIC PROGRESS
# ==========================================

@login_required
@require_POST
def toggle_learning_progress(request, match_id, progress_id):

    job_match = get_object_or_404(
        JobMatch,
        id=match_id,
        user=request.user
    )

    progress = get_object_or_404(
        LearningProgress,
        id=progress_id,
        job_match=job_match,
        user=request.user
    )

    completed_value = request.POST.get("completed")

    if completed_value == "true":
        progress.is_completed = True

    elif completed_value == "false":
        progress.is_completed = False

    else:
        messages.error(request, "Invalid progress status.")
        return redirect("job_match_report", match_id=match_id)

    progress.save()

    messages.success(
        request,
        "Learning progress updated successfully!"
    )

    return redirect("job_match_report", match_id=match_id)


# ==========================================
# TOGGLE DAILY LEARNING TASK
# ==========================================

@login_required
@require_POST
def toggle_daily_learning_task(request, match_id, task_id):

    job_match = get_object_or_404(
        JobMatch,
        id=match_id,
        user=request.user
    )

    daily_task = get_object_or_404(
        DailyLearningTask,
        id=task_id,
        job_match=job_match,
        user=request.user
    )

    completed_value = request.POST.get("completed")

    if completed_value == "true":
        daily_task.is_completed = True

    elif completed_value == "false":
        daily_task.is_completed = False

    else:
        messages.error(request, "Invalid daily task status.")
        return redirect("job_match_report", match_id=match_id)

    daily_task.save()

    messages.success(
        request,
        "Daily learning task progress updated successfully!"
    )

    return redirect("job_match_report", match_id=match_id)


# ==========================================
# TOGGLE WEEKLY MINI PROJECT
# ==========================================

@login_required
@require_POST
def toggle_weekly_mini_project(request, match_id, project_id):

    job_match = get_object_or_404(
        JobMatch,
        id=match_id,
        user=request.user
    )

    project = get_object_or_404(
        WeeklyMiniProject,
        id=project_id,
        job_match=job_match,
        user=request.user
    )

    completed_value = request.POST.get("completed")

    if completed_value == "true":
        project.is_completed = True

    elif completed_value == "false":
        project.is_completed = False

    else:
        messages.error(request, "Invalid project status.")
        return redirect("job_match_report", match_id=match_id)

    project.save()

    messages.success(
        request,
        "Mini project progress updated successfully!"
    )

    return redirect("job_match_report", match_id=match_id)


# ==========================================
# SUBMIT WEEKLY MINI PROJECT
# ==========================================

@login_required
@require_POST
def submit_mini_project(request, match_id, project_id):

    job_match = get_object_or_404(
        JobMatch,
        id=match_id,
        user=request.user
    )

    project = get_object_or_404(
        WeeklyMiniProject,
        id=project_id,
        job_match=job_match,
        user=request.user
    )

    submission, created = MiniProjectSubmission.objects.get_or_create(
        user=request.user,
        weekly_project=project
    )

    form = ProjectSubmissionForm(
        request.POST,
        instance=submission
    )

    if form.is_valid():

        submission = form.save(commit=False)
        submission.user = request.user
        submission.weekly_project = project
        submission.is_submitted = True
        submission.save()

        messages.success(
            request,
            "Mini project submitted successfully!"
        )

    else:

        messages.error(
            request,
            "Please enter valid project submission details."
        )

    return redirect(
        "job_match_report",
        match_id=match_id
    )


# ==========================================
# DELETE JOB MATCH
# ==========================================

@login_required
@require_POST
def delete_job_match(request, match_id):

    job_match = get_object_or_404(
        JobMatch,
        id=match_id,
        user=request.user
    )

    job_match.delete()

    messages.success(
        request,
        "Job match report deleted successfully!"
    )

    return redirect('dashboard')


# ==========================================
# JOB MATCH HISTORY
# ==========================================

@login_required
def job_match_history(request):

    query = request.GET.get('q', '')
    min_score = request.GET.get('min_score', '')

    matches = JobMatch.objects.filter(
        user=request.user
    ).select_related(
        'resume'
    ).order_by(
        '-created_at'
    )

    if query:
        matches = matches.filter(
            Q(job_title__icontains=query) |
            Q(resume__title__icontains=query)
        )

    if min_score:
        try:
            score = float(min_score)

            if 0 <= score <= 100:
                matches = matches.filter(
                    match_percentage__gte=score
                )
            else:
                min_score = ''

        except (ValueError, TypeError):
            min_score = ''

    context = {
        'matches': matches,
        'query': query,
        'min_score': min_score
    }

    return render(
        request,
        'job_matching/history.html',
        context
    )
