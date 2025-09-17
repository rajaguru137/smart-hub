from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Auth
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Student
    path('', views.student_dashboard, name='home'),
    path('portfolio/', views.portfolio_choose, name='portfolio_choose'),
    path('portfolio/style/<int:style>/', views.portfolio_view, name='portfolio_view'),
    path('certificate/upload/', views.upload_certificate, name='upload_certificate'),
    path('skill/add/', views.add_skill, name='add_skill'),
    path('project/add/', views.add_project, name='add_project'),
    path('internship/add/', views.add_internship, name='add_internship'),
    path('competition/add/', views.add_competition, name='add_competition'),
    path('award/add/', views.add_award, name='add_award'),

    # Teacher
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/student/<int:student_id>/requests/', views.teacher_student_requests, name='teacher_student_requests'),
    path('teacher/student/<int:student_id>/profile/', views.teacher_student_profile, name='teacher_student_profile'),
    path('teacher/student/<int:student_id>/academic/save/', views.teacher_save_academic, name='teacher_save_academic'),
    path('teacher/certificates/pending/', views.pending_certificates, name='pending_certificates'),
    path('teacher/certificate/<int:pk>/approve/', views.approve_certificate, name='approve_certificate'),
    path('teacher/certificate/<int:pk>/reject/', views.reject_certificate, name='reject_certificate'),
    path('teacher/project/<int:pk>/approve/', views.approve_project, name='approve_project'),
    path('teacher/project/<int:pk>/reject/', views.reject_project, name='reject_project'),
    path('teacher/skill/<int:pk>/approve/', views.approve_skill, name='approve_skill'),
    path('teacher/skill/<int:pk>/reject/', views.reject_skill, name='reject_skill'),
    path('teacher/internship/<int:pk>/approve/', views.approve_internship, name='approve_internship'),
    path('teacher/internship/<int:pk>/reject/', views.reject_internship, name='reject_internship'),
    path('teacher/competition/<int:pk>/approve/', views.approve_competition, name='approve_competition'),
    path('teacher/competition/<int:pk>/reject/', views.reject_competition, name='reject_competition'),
    path('teacher/award/<int:pk>/approve/', views.approve_award, name='approve_award'),
    path('teacher/award/<int:pk>/reject/', views.reject_award, name='reject_award'),
]
