
import logging

from pypdf import PdfReader

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import HttpResponse

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

from .forms import ResumeUploadForm
from .models import Resume

from .engine import (
    detect_skills,
    calculate_ats_score,
    generate_suggestions,
    get_ats_score_breakdown
)


logger = logging.getLogger(__name__)


# ==========================================
# EXTRACT TEXT FROM PDF
# ==========================================

def extract_pdf_text(file_path):

    reader = PdfReader(file_path)

    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")

    extracted_text = ""

    for page in reader.pages:

        page_text = page.extract_text() or ""

        extracted_text += page_text + "\n"

    if not extracted_text.strip():

        raise ValueError(
            "No readable text found in PDF."
        )

    return extracted_text


# ==========================================
# UPLOAD AND ANALYZE RESUME
# ==========================================

@login_required
def upload_resume(request):

    if request.method == 'POST':

        form = ResumeUploadForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            resume = form.save(commit=False)

            resume.user = request.user

            resume.save()

            try:

                # Extract text from PDF using pypdf
                extracted_text = extract_pdf_text(
                    resume.resume_file.path
                )

                # Detect technical skills
                skills = detect_skills(
                    extracted_text
                )

                # Calculate ATS score
                score = calculate_ats_score(
                    extracted_text
                )

                # Generate improvement suggestions
                tips = generate_suggestions(
                    extracted_text,
                    skills
                )

                # Save analysis results
                resume.extracted_text = extracted_text

                resume.detected_skills = skills

                resume.ats_score = score

                resume.suggestions = tips

                resume.save()

                messages.success(
                    request,
                    "Resume uploaded and analyzed successfully!"
                )

                return redirect('dashboard')

            except Exception as e:

                logger.exception(
                    "Resume analysis failed for resume ID %s",
                    resume.id
                )

                # Delete invalid uploaded file
                if resume.resume_file:

                    resume.resume_file.delete(save=False)

                # Delete database record
                resume.delete()

                messages.error(
                    request,
                    "Resume analysis failed. Please upload a valid, text-based PDF."
                )

    else:

        form = ResumeUploadForm()

    return render(
        request,
        'analyzer/upload.html',
        {'form': form}
    )


# ==========================================
# RESUME ANALYSIS REPORT
# ==========================================

@login_required
def resume_report(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    # Generate detailed ATS score breakdown
    breakdown = get_ats_score_breakdown(
        resume.extracted_text or ""
    )

    context = {

        'resume': resume,

        'breakdown': breakdown,

    }

    return render(
        request,
        'analyzer/report.html',
        context
    )


# ==========================================
# DELETE RESUME
# ==========================================

@login_required
@require_POST
def delete_resume(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    # Delete uploaded PDF
    if resume.resume_file:

        resume.resume_file.delete(save=False)

    # Delete database record
    resume.delete()

    messages.success(
        request,
        "Resume deleted successfully!"
    )

    return redirect('dashboard')


# ==========================================
# DOWNLOAD RESUME ANALYSIS REPORT
# ==========================================

@login_required
def download_resume_report(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    breakdown = get_ats_score_breakdown(
        resume.extracted_text or ""
    )

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="resume_report_{resume.id}.pdf"'
    )

    pdf = canvas.Canvas(
        response,
        pagesize=A4
    )

    width, height = A4

    y = height - 50

    # Title
    pdf.setFont("Helvetica-Bold", 20)

    pdf.setFillColor(
        colors.HexColor("#174ea6")
    )

    pdf.drawString(
        50,
        y,
        "AI RESUME ANALYZER"
    )

    y -= 35

    pdf.setFont("Helvetica-Bold", 16)

    pdf.setFillColor(colors.black)

    pdf.drawString(
        50,
        y,
        "Resume Analysis Report"
    )

    y -= 35

    # Resume information
    pdf.setFont("Helvetica", 11)

    pdf.drawString(
        50,
        y,
        f"Resume Name: {resume.title}"
    )

    y -= 20

    pdf.drawString(
        50,
        y,
        f"Uploaded Date: {resume.uploaded_at.strftime('%d-%m-%Y')}"
    )

    y -= 35

    # ATS Score
    pdf.setFont("Helvetica-Bold", 15)

    pdf.drawString(
        50,
        y,
        f"ATS Score: {resume.ats_score}/100"
    )

    y -= 35

    # ATS Score Breakdown
    pdf.setFont("Helvetica-Bold", 13)

    pdf.drawString(
        50,
        y,
        "ATS Score Breakdown"
    )

    y -= 25

    pdf.setFont("Helvetica", 10)

    for item in breakdown:

        if y < 80:

            pdf.showPage()

            y = height - 50

            pdf.setFont("Helvetica", 10)

        line = (
            f"{item['name']}: "
            f"{item['score']}/{item['max_score']} "
            f"({item['status']})"
        )

        pdf.drawString(
            60,
            y,
            line
        )

        y -= 18

    y -= 15

    # Detected Skills
    if y < 100:

        pdf.showPage()

        y = height - 50

    pdf.setFont("Helvetica-Bold", 13)

    pdf.drawString(
        50,
        y,
        "Detected Technical Skills"
    )

    y -= 25

    pdf.setFont("Helvetica", 10)

    for category, skills in (resume.detected_skills or {}).items():

        if y < 80:

            pdf.showPage()

            y = height - 50

            pdf.setFont("Helvetica", 10)

        pdf.drawString(
            60,
            y,
            f"{category}: {', '.join(skills)}"
        )

        y -= 20

    # Improvement Suggestions
    if y < 100:

        pdf.showPage()

        y = height - 50

    y -= 10

    pdf.setFont("Helvetica-Bold", 13)

    pdf.drawString(
        50,
        y,
        "Improvement Suggestions"
    )

    y -= 25

    pdf.setFont("Helvetica", 10)

    for suggestion in (resume.suggestions or []):

        if y < 80:

            pdf.showPage()

            y = height - 50

            pdf.setFont("Helvetica", 10)

        pdf.drawString(
            60,
            y,
            f"- {str(suggestion)[:100]}"
        )

        y -= 20

    pdf.save()

    return response
