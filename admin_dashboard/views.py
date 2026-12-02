
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q

from analyzer.models import Resume

from job_matching.models import (
    JobMatch,
    WeeklyMiniProject,
    MiniProjectSubmission
)

User = get_user_model()


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@staff_member_required(login_url='/accounts/login/')
def admin_dashboard_view(request):

    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()
    staff_users = User.objects.filter(is_staff=True).count()

    total_resumes = Resume.objects.count()
    total_job_matches = JobMatch.objects.count()
    total_learning_projects = WeeklyMiniProject.objects.count()

    total_submissions = MiniProjectSubmission.objects.count()

    submitted_projects = MiniProjectSubmission.objects.filter(
        is_submitted=True
    ).count()

    pending_projects = MiniProjectSubmission.objects.filter(
        is_submitted=False
    ).count()

    recent_users = User.objects.order_by('-date_joined')[:5]
    recent_resumes = Resume.objects.order_by('-id')[:5]
    recent_job_matches = JobMatch.objects.order_by('-id')[:5]
    recent_submissions = MiniProjectSubmission.objects.order_by('-id')[:5]

    context = {
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'staff_users': staff_users,
        'total_resumes': total_resumes,
        'total_job_matches': total_job_matches,
        'total_learning_projects': total_learning_projects,
        'total_submissions': total_submissions,
        'submitted_projects': submitted_projects,
        'pending_projects': pending_projects,
        'recent_users': recent_users,
        'recent_resumes': recent_resumes,
        'recent_job_matches': recent_job_matches,
        'recent_submissions': recent_submissions,
    }

    return render(
        request,
        'admin_dashboard/dashboard.html',
        context
    )


# ==========================================
# MANAGE USERS
# ==========================================

@staff_member_required(login_url='/accounts/login/')
def user_list(request):

    search_query = request.GET.get('search', '').strip()

    users = User.objects.all().order_by('-date_joined')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )

    context = {
        'users': users,
        'search_query': search_query,
        'total_users': User.objects.count(),
        'displayed_users': users.count(),
    }

    return render(
        request,
        'admin_dashboard/users.html',
        context
    )


# ==========================================
# DELETE USER
# ==========================================

@staff_member_required(login_url='/accounts/login/')
@require_POST
def delete_user(request, user_id):

    user = get_object_or_404(User, id=user_id)

    # Do not delete the currently logged-in account
    if user.id == request.user.id:
        messages.error(
            request,
            "You cannot delete your own account."
        )
        return redirect('admin_dashboard:users')

    # Protect only the main admin username
    if user.username.lower() == 'admin':
        messages.error(
            request,
            "Main admin account cannot be deleted."
        )
        return redirect('admin_dashboard:users')

    username = user.username

    user.delete()

    messages.success(
        request,
        f"User '{username}' deleted successfully."
    )

    return redirect('admin_dashboard:users')
