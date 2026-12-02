
import csv

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.db.models import Avg
from django.http import HttpResponse
from django.views.decorators.http import require_POST

from analyzer.models import Resume

from job_matching.models import (
    JobMatch,
    WeeklyMiniProject,
    MiniProjectSubmission
)


# ==========================================
# LOGOUT VIEW
# ==========================================

@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')


# ==========================================
# MAIN DASHBOARD
# ==========================================

@login_required
def dashboard_view(request):

    resumes = Resume.objects.filter(
        user=request.user
    ).order_by('-uploaded_at')

    total_resumes = resumes.count()

    analyzed_resumes = resumes.filter(
        ats_score__isnull=False
    )

    average_score = analyzed_resumes.aggregate(
        average=Avg('ats_score')
    )['average'] or 0

    recent_job_matches = JobMatch.objects.filter(
        user=request.user
    ).select_related(
        'resume'
    ).order_by('-created_at')[:5]

    total_job_matches = JobMatch.objects.filter(
        user=request.user
    ).count()

    # PROJECT SUBMISSION STATISTICS

    total_projects = WeeklyMiniProject.objects.filter(
        user=request.user
    ).count()

    submitted_projects = MiniProjectSubmission.objects.filter(
        user=request.user,
        is_submitted=True
    ).count()

    pending_projects = max(
        total_projects - submitted_projects,
        0
    )

    submission_percentage = (
        round(submitted_projects / total_projects * 100)
        if total_projects > 0
        else 0
    )

    project_submissions = MiniProjectSubmission.objects.filter(
        user=request.user
    ).select_related(
        'weekly_project'
    ).order_by('-updated_at')

    context = {
        'resumes': resumes,
        'total_resumes': total_resumes,
        'average_score': round(average_score),
        'total_job_matches': total_job_matches,
        'recent_job_matches': recent_job_matches,

        'total_projects': total_projects,
        'submitted_projects': submitted_projects,
        'pending_projects': pending_projects,
        'submission_percentage': submission_percentage,
        'project_submissions': project_submissions,
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


# ==========================================
# ANALYTICS DASHBOARD
# ==========================================

@login_required
def analytics_view(request):

    resumes = Resume.objects.filter(
        user=request.user
    )

    analyzed_resumes = resumes.filter(
        ats_score__isnull=False
    )

    job_matches = JobMatch.objects.filter(
        user=request.user
    ).select_related('resume')

    # BASIC STATISTICS

    total_resumes = resumes.count()
    analyzed_count = analyzed_resumes.count()
    total_matches = job_matches.count()

    average_score = analyzed_resumes.aggregate(
        average=Avg('ats_score')
    )['average'] or 0

    average_match = job_matches.aggregate(
        average=Avg('match_percentage')
    )['average'] or 0

    high_matches = job_matches.filter(
        match_percentage__gte=70
    ).count()

    # PROJECT SUBMISSION ANALYTICS

    total_projects = WeeklyMiniProject.objects.filter(
        user=request.user
    ).count()

    submitted_projects = MiniProjectSubmission.objects.filter(
        user=request.user,
        is_submitted=True
    ).count()

    pending_projects = max(
        total_projects - submitted_projects,
        0
    )

    submission_percentage = (
        round(submitted_projects / total_projects * 100)
        if total_projects > 0
        else 0
    )

    # ATS CHART DATA

    ats_labels = []
    ats_scores = []

    for resume in analyzed_resumes.order_by('-uploaded_at')[:10]:
        ats_labels.append(resume.title)
        ats_scores.append(resume.ats_score)

    # JOB MATCH CHART DATA

    job_labels = []
    job_scores = []

    for match in job_matches.order_by('-created_at')[:10]:
        job_labels.append(match.job_title)
        job_scores.append(round(match.match_percentage, 2))

    # DETECTED SKILLS DATA

    skill_counts = {}

    for resume in analyzed_resumes:

        for category, skills in (
            resume.detected_skills or {}
        ).items():

            skill_counts[category] = (
                skill_counts.get(category, 0) + len(skills)
            )

    skill_labels = list(skill_counts.keys())
    skill_values = list(skill_counts.values())

    # SMART RECOMMENDATIONS

    recommendations = []

    if total_resumes == 0:

        recommendations.append({
            'type': 'info',
            'icon': '📄',
            'title': 'Upload Your First Resume',
            'message': (
                'Upload your resume to get an ATS score '
                'and discover your technical skills.'
            )
        })

    elif analyzed_count < total_resumes:

        recommendations.append({
            'type': 'warning',
            'icon': '⏳',
            'title': 'Complete Resume Analysis',
            'message': (
                f'You have {total_resumes - analyzed_count} '
                'resume(s) waiting for analysis.'
            )
        })

    # ATS RECOMMENDATIONS

    if analyzed_count > 0:

        if average_score < 60:

            recommendations.append({
                'type': 'danger',
                'icon': '📈',
                'title': 'Improve Your ATS Score',
                'message': (
                    'Add clear resume sections, relevant technical '
                    'skills, contact details and measurable '
                    'project achievements.'
                )
            })

        elif average_score < 80:

            recommendations.append({
                'type': 'warning',
                'icon': '🎯',
                'title': 'Strengthen Your Resume',
                'message': (
                    'Add relevant keywords and describe your '
                    'project contributions using action verbs.'
                )
            })

        else:

            recommendations.append({
                'type': 'success',
                'icon': '🏆',
                'title': 'Great Resume Performance',
                'message': (
                    'Keep your resume updated with recent '
                    'projects and relevant achievements.'
                )
            })

    # JOB MATCHING RECOMMENDATIONS

    if total_matches == 0:

        recommendations.append({
            'type': 'info',
            'icon': '💼',
            'title': 'Try Job Matching',
            'message': (
                'Compare your resume with a job description to '
                'identify matching and missing skills.'
            )
        })

    elif average_match < 60:

        recommendations.append({
            'type': 'danger',
            'icon': '🔍',
            'title': 'Improve Job Compatibility',
            'message': (
                'Review missing skills in your job match reports '
                'and learn the important technologies required '
                'for your target roles.'
            )
        })

    elif average_match < 80:

        recommendations.append({
            'type': 'warning',
            'icon': '🚀',
            'title': 'Increase Your Job Match',
            'message': (
                'Add relevant skills and project experience '
                'to improve compatibility.'
            )
        })

    else:

        recommendations.append({
            'type': 'success',
            'icon': '⭐',
            'title': 'Strong Job Compatibility',
            'message': (
                'Continue tailoring your resume to each '
                'job description.'
            )
        })

    # TECHNICAL SKILLS RECOMMENDATIONS

    if not skill_counts:

        recommendations.append({
            'type': 'info',
            'icon': '🛠️',
            'title': 'Highlight Technical Skills',
            'message': (
                'Include relevant programming languages, '
                'frameworks, databases and tools in your resume.'
            )
        })

    else:

        recommendations.append({
            'type': 'info',
            'icon': '📚',
            'title': 'Keep Learning New Skills',
            'message': (
                'Compare your detected skills with your target '
                'job requirements and learn missing technologies.'
            )
        })

    # PROJECT SUBMISSION RECOMMENDATIONS

    if total_projects == 0:

        recommendations.append({
            'type': 'info',
            'icon': '🧩',
            'title': 'Start Your Mini Projects',
            'message': (
                'Complete the personalized mini projects '
                'in your learning roadmap.'
            )
        })

    elif pending_projects > 0:

        recommendations.append({
            'type': 'warning',
            'icon': '📤',
            'title': 'Submit Your Pending Projects',
            'message': (
                f'You have {pending_projects} project(s) '
                'without a submission. Add your GitHub and '
                'live project links.'
            )
        })

    else:

        recommendations.append({
            'type': 'success',
            'icon': '🎉',
            'title': 'All Projects Submitted',
            'message': (
                'You have submitted all your generated mini projects. '
                'Continue building your portfolio!'
            )
        })

    # ANALYTICS CONTEXT

    context = {
        'total_resumes': total_resumes,
        'analyzed_count': analyzed_count,
        'total_matches': total_matches,
        'average_score': round(average_score, 2),
        'average_match': round(average_match, 2),
        'high_matches': high_matches,

        'total_projects': total_projects,
        'submitted_projects': submitted_projects,
        'pending_projects': pending_projects,
        'submission_percentage': submission_percentage,

        'ats_labels': ats_labels,
        'ats_scores': ats_scores,

        'job_labels': job_labels,
        'job_scores': job_scores,

        'skill_labels': skill_labels,
        'skill_values': skill_values,

        'recommendations': recommendations,
    }

    return render(
        request,
        'dashboard/analytics.html',
        context
    )


# ==========================================
# EXPORT ANALYTICS REPORT
# ==========================================

@login_required
def export_analytics(request):

    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="analytics_report.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'AI RESUME ANALYZER - ANALYTICS REPORT'
    ])

    writer.writerow([])

    # GET USER DATA

    resumes = Resume.objects.filter(
        user=request.user
    )

    analyzed_resumes = resumes.filter(
        ats_score__isnull=False
    )

    job_matches = JobMatch.objects.filter(
        user=request.user
    ).select_related('resume')

    # CALCULATE AVERAGES

    average_score = analyzed_resumes.aggregate(
        average=Avg('ats_score')
    )['average'] or 0

    average_match = job_matches.aggregate(
        average=Avg('match_percentage')
    )['average'] or 0

    # PROJECT STATISTICS

    total_projects = WeeklyMiniProject.objects.filter(
        user=request.user
    ).count()

    submitted_projects = MiniProjectSubmission.objects.filter(
        user=request.user,
        is_submitted=True
    ).count()

    pending_projects = max(
        total_projects - submitted_projects,
        0
    )

    submission_percentage = (
        round(submitted_projects / total_projects * 100)
        if total_projects > 0
        else 0
    )

    # SUMMARY

    writer.writerow(['SUMMARY'])

    writer.writerow([
        'Total Resumes',
        resumes.count()
    ])

    writer.writerow([
        'Analyzed Resumes',
        analyzed_resumes.count()
    ])

    writer.writerow([
        'Average ATS Score',
        round(average_score, 2)
    ])

    writer.writerow([
        'Total Job Matches',
        job_matches.count()
    ])

    writer.writerow([
        'Average Job Match',
        round(average_match, 2)
    ])

    writer.writerow([])

    # PROJECT SUBMISSION SUMMARY

    writer.writerow(['PROJECT SUBMISSION SUMMARY'])

    writer.writerow([
        'Total Projects',
        total_projects
    ])

    writer.writerow([
        'Submitted Projects',
        submitted_projects
    ])

    writer.writerow([
        'Pending Projects',
        pending_projects
    ])

    writer.writerow([
        'Submission Percentage',
        f'{submission_percentage}%'
    ])

    writer.writerow([])

    # RESUME ANALYSIS

    writer.writerow(['RESUME ANALYSIS'])

    writer.writerow([
        'Resume Name',
        'ATS Score',
        'Upload Date'
    ])

    for resume in resumes.order_by('-uploaded_at'):

        writer.writerow([
            resume.title,
            (
                resume.ats_score
                if resume.ats_score is not None
                else 'Pending'
            ),
            resume.uploaded_at.strftime('%d-%m-%Y')
        ])

    writer.writerow([])

    # JOB MATCH HISTORY

    writer.writerow(['JOB MATCH HISTORY'])

    writer.writerow([
        'Job Title',
        'Resume',
        'Match Percentage',
        'Created Date'
    ])

    for match in job_matches.order_by('-created_at'):

        writer.writerow([
            match.job_title,
            match.resume.title,
            match.match_percentage,
            match.created_at.strftime('%d-%m-%Y')
        ])

    writer.writerow([])

    # PROJECT SUBMISSION DETAILS

    writer.writerow(['PROJECT SUBMISSION DETAILS'])

    writer.writerow([
        'Project Title',
        'Skill',
        'GitHub URL',
        'Live Project URL',
        'Submission Status',
        'Updated Date'
    ])

    submissions = MiniProjectSubmission.objects.filter(
        user=request.user
    ).select_related(
        'weekly_project'
    ).order_by('-updated_at')

    for submission in submissions:

        writer.writerow([
            submission.weekly_project.project_title,
            submission.weekly_project.skill,
            submission.github_url,
            submission.live_url,
            (
                'Submitted'
                if submission.is_submitted
                else 'Pending'
            ),
            submission.updated_at.strftime('%d-%m-%Y')
        ])

    return response
