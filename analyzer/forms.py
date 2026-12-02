
from django import forms
from .models import Resume


class ResumeUploadForm(forms.ModelForm):

    class Meta:
        model = Resume
        fields = ['title', 'resume_file']

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter resume name'
            }),

            'resume_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf'
            })
        }

    def clean_resume_file(self):
        file = self.cleaned_data.get('resume_file')

        if file and not file.name.lower().endswith('.pdf'):
            raise forms.ValidationError("Only PDF files are allowed.")

        if file and file.size > 5 * 1024 * 1024:
            raise forms.ValidationError("File size must be below 5 MB.")

        return file
