
from django.db import models
from django.contrib.auth.models import User


class Resume(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='resumes'
    )

    ats_score = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    detected_skills = models.JSONField(
        default=dict,
        blank=True
    )

    suggestions = models.JSONField(
        default=list,
        blank=True
    )


    title = models.CharField(max_length=200)

    resume_file = models.FileField(upload_to='resumes/')

    extracted_text = models.TextField(blank=True, null=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
