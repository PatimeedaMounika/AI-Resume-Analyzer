
import fitz

from django.core.management.base import BaseCommand

from analyzer.models import Resume
from analyzer.engine import (
    detect_skills,
    calculate_ats_score,
    generate_suggestions
)


class Command(BaseCommand):

    help = "Re-analyze all uploaded resumes"

    def handle(self, *args, **kwargs):

        resumes = Resume.objects.all()

        if not resumes.exists():
            self.stdout.write(
                self.style.WARNING("No resumes found.")
            )
            return

        updated_count = 0

        for resume in resumes:

            try:
                with fitz.open(resume.resume_file.path) as document:
                    text = "".join(
                        page.get_text()
                        for page in document
                    )

                if not text.strip():
                    self.stdout.write(
                        self.style.WARNING(
                            f"Skipped {resume.title}: no readable text."
                        )
                    )
                    continue

                skills = detect_skills(text)
                score = calculate_ats_score(text)
                suggestions = generate_suggestions(text, skills)

                resume.extracted_text = text
                resume.detected_skills = skills
                resume.ats_score = score
                resume.suggestions = suggestions

                resume.save()

                updated_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Updated: {resume.title} - ATS Score: {score}/100"
                    )
                )

            except Exception as error:
                self.stdout.write(
                    self.style.ERROR(
                        f"Failed: {resume.title} - {error}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Re-analysis completed. Updated {updated_count} resume(s)."
            )
        )
