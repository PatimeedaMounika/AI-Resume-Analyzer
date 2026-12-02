
from django.db import models
from django.contrib.auth.models import User
from analyzer.models import Resume
from django.conf import settings

class JobMatch(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='job_matches'
    )

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='job_matches'
    )

    job_title = models.CharField(
        max_length=200
    )

    job_description = models.TextField()

    matched_skills = models.JSONField(
        default=list,
        blank=True
    )

    missing_skills = models.JSONField(
        default=list,
        blank=True
    )

    match_percentage = models.FloatField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.job_title


# ==========================================
# LEARNING PROGRESS MODEL
# ==========================================

class LearningProgress(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='learning_progress'
    )

    job_match = models.ForeignKey(
        JobMatch,
        on_delete=models.CASCADE,
        related_name='learning_progress'
    )

    skill = models.CharField(
        max_length=150
    )

    topic = models.CharField(
        max_length=255
    )

    is_completed = models.BooleanField(
        default=False
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        unique_together = (
            'user',
            'job_match',
            'skill',
            'topic'
        )

        ordering = ['skill', 'id']

    def __str__(self):
        status = "Completed" if self.is_completed else "Pending"

        return f"{self.skill} - {self.topic} ({status})"


# ==========================================
# DAILY LEARNING TASK MODEL
# ==========================================

class DailyLearningTask(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='daily_learning_tasks'
    )

    job_match = models.ForeignKey(
        JobMatch,
        on_delete=models.CASCADE,
        related_name='daily_learning_tasks'
    )

    skill = models.CharField(
        max_length=150
    )

    week_number = models.PositiveIntegerField()

    day_number = models.PositiveIntegerField()

    task_title = models.CharField(
        max_length=255
    )

    is_completed = models.BooleanField(
        default=False
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = [
            'skill',
            'week_number',
            'day_number'
        ]

        unique_together = (
            'user',
            'job_match',
            'skill',
            'week_number',
            'day_number'
        )

    def __str__(self):

        return (
            f"{self.skill} - "
            f"Week {self.week_number} - "
            f"Day {self.day_number}"
        )

# ==========================================
# WEEKLY MINI PROJECT MODEL
# ==========================================

class WeeklyMiniProject(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='weekly_mini_projects'
    )

    job_match = models.ForeignKey(
        JobMatch,
        on_delete=models.CASCADE,
        related_name='weekly_mini_projects'
    )

    skill = models.CharField(max_length=150)

    week_number = models.PositiveIntegerField()

    project_title = models.CharField(max_length=255)

    description = models.TextField()

    requirements = models.JSONField(default=list)

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['skill', 'week_number']

        unique_together = (
            'user',
            'job_match',
            'skill',
            'week_number'
        )

    def __str__(self):
        return (
            f"{self.skill} - "
            f"Week {self.week_number} - "
            f"{self.project_title}"
        )

class MiniProjectSubmission(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mini_project_submissions"
    )

    weekly_project = models.OneToOneField(
        WeeklyMiniProject,
        on_delete=models.CASCADE,
        related_name="submission"
    )

    github_url = models.URLField(blank=True)

    live_url = models.URLField(blank=True)

    description = models.TextField(blank=True)

    is_submitted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.weekly_project.project_title} - Submission"
