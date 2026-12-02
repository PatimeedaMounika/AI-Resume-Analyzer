
from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_resume, name='upload_resume'),
    path('report/<int:resume_id>/', views.resume_report, name='resume_report'),
    path('delete/<int:resume_id>/', views.delete_resume, name='delete_resume'),
    path('download-report/<int:resume_id>/', views.download_resume_report, name='download_resume_report'),
]
