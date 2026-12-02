
from django.urls import path
from . import views

urlpatterns = [

    # Job Matching
    path(
        '',
        views.job_match_view,
        name='job_match'
    ),

    # Job Match Report
    path(
        'report/<int:match_id>/',
        views.job_match_report,
        name='job_match_report'
    ),

    # Learning Progress
    path(
        'toggle-progress/<int:match_id>/<int:progress_id>/',
        views.toggle_learning_progress,
        name='toggle_learning_progress'
    ),

    # Daily Learning Task
    path(
        'toggle-daily-task/<int:match_id>/<int:task_id>/',
        views.toggle_daily_learning_task,
        name='toggle_daily_learning_task'
    ),

    # Weekly Mini Project Completion
    path(
        'toggle-mini-project/<int:match_id>/<int:project_id>/',
        views.toggle_weekly_mini_project,
        name='toggle_weekly_mini_project'
    ),

    # Mini Project Submission
    path(
        'submit-mini-project/<int:match_id>/<int:project_id>/',
        views.submit_mini_project,
        name='submit_mini_project'
    ),

    # Delete Job Match
    path(
        'delete/<int:match_id>/',
        views.delete_job_match,
        name='delete_job_match'
    ),

    # Job Match History
    path(
        'history/',
        views.job_match_history,
        name='job_match_history'
    ),
]
