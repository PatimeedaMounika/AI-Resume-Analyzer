
from django import forms

from .models import JobMatch, MiniProjectSubmission
from analyzer.models import Resume


# ==========================================
# JOB MATCH FORM
# ==========================================

class JobMatchForm(forms.ModelForm):

    class Meta:
        model = JobMatch

        fields = [
            'resume',
            'job_title',
            'job_description'
        ]

        widgets = {
            'resume': forms.Select(attrs={
                'class': 'form-control'
            }),

            'job_title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Python Developer'
            }),

            'job_description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': 'Paste the complete job description here...'
            })
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['resume'].queryset = Resume.objects.filter(
            user=user,
            extracted_text__isnull=False
        ).exclude(extracted_text='')


# ==========================================
# MINI PROJECT SUBMISSION FORM
# ==========================================

class ProjectSubmissionForm(forms.ModelForm):

    class Meta:
        model = MiniProjectSubmission

        fields = [
            'github_url',
            'live_url',
            'description',
        ]

        widgets = {
            'github_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://github.com/username/project'
            }),

            'live_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://your-project.com'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your completed project...'
            }),
        }
