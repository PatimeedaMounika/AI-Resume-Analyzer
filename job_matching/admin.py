
from django.contrib import admin
from .models import JobMatch


@admin.register(JobMatch)
class JobMatchAdmin(admin.ModelAdmin):

    list_display = (
        'job_title',
        'user',
        'resume',
        'match_percentage',
        'created_at'
    )

    search_fields = (
        'job_title',
        'user__username'
    )

    list_filter = (
        'created_at',
    )
