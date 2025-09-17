from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import logout as auth_logout
from django.utils import timezone
from django.contrib.auth.views import LoginView

from .models import StudentProfile, Certificate, Project, Skill, Competition, Award, Internship
from .forms import (
    CertificateUploadForm,
    RoleBasedLoginForm,
    SkillForm,
    ProjectForm,
    InternshipForm,
    CompetitionForm,
    AwardForm,
    StudentProfileForm,
)
from .decorators import student_required, teacher_required
from decimal import Decimal, InvalidOperation
import json

def is_teacher(user):
    # Support both custom role-based teachers and legacy group/is_staff checks
    try:
        if hasattr(user, 'is_teacher') and callable(user.is_teacher):
            if user.is_teacher():
                return True
    except Exception:
        pass
    return getattr(user, 'is_staff', False) or user.groups.filter(name='Teacher').exists()

@login_required
def dashboard_view(request):
    # get student's profile
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        messages.info(request, "No student profile found. Please ask admin to create one.")
        return render(request, 'dashboard/no_profile.html')

    context = {
        'student': profile,
        'projects': profile.projects.filter(verified=True),
        'certificates': profile.certificates.filter(status='approved').order_by('-uploaded_at')[:10],
        'internships': profile.internships.filter(verified=True),
        'competitions': profile.competitions.filter(verified=True),
        'awards': profile.awards.filter(verified=True),
        'skills': profile.skills.filter(verified=True),
        'clubs': profile.club_activities.all(),
        'mentors': profile.mentors.all(),
        'academic_records': profile.academic_records.all(),
        'cert_form': CertificateUploadForm(),
        'project_form': ProjectForm(),
        'internship_form': InternshipForm(),
        'competition_form': CompetitionForm(),
        'award_form': AwardForm(),
    }
    return render(request, 'dashboard/dashboard.html', context)

@login_required
def upload_certificate(request):
    if request.method == 'POST':
        form = CertificateUploadForm(request.POST, request.FILES)
        if form.is_valid():
            cert = form.save(commit=False)
            # Guard against missing student profile on the user
            try:
                cert.student = request.user.studentprofile
            except StudentProfile.DoesNotExist:
                messages.error(request, "No student profile linked to your account.")
                return redirect('dashboard:home')
            cert.save()
            messages.success(request, "Certificate uploaded — pending teacher approval.")
            # optional: notify teachers (email or Notification model)
            return redirect('dashboard:home')
        else:
            # Surface form errors to the user
            messages.error(request, f"Upload failed. Please fix errors: {form.errors.as_text()}")
    return redirect('dashboard:home')


@login_required
@student_required
def add_skill(request):
    if request.method == 'POST':
        form = SkillForm(request.POST, request.FILES)
        if form.is_valid():
            skill = form.save(commit=False)
            skill.student = request.user.studentprofile
            skill.save()
            messages.success(request, "Skill submitted for teacher verification.")
    return redirect('dashboard:home')


@login_required
@student_required
def add_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.student = request.user.studentprofile
            obj.save()
            messages.success(request, "Project submitted for teacher verification.")
    return redirect('dashboard:home')


@login_required
@student_required
def add_internship(request):
    if request.method == 'POST':
        form = InternshipForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.student = request.user.studentprofile
            obj.save()
            messages.success(request, "Internship submitted for teacher verification.")
    return redirect('dashboard:home')


@login_required
@student_required
def add_competition(request):
    if request.method == 'POST':
        form = CompetitionForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.student = request.user.studentprofile
            obj.save()
            messages.success(request, "Competition submitted for teacher verification.")
    return redirect('dashboard:home')


@login_required
@student_required
def add_award(request):
    if request.method == 'POST':
        form = AwardForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.student = request.user.studentprofile
            obj.save()
            messages.success(request, "Award submitted for teacher verification.")
    return redirect('dashboard:home')

@login_required
@user_passes_test(is_teacher)
def pending_certificates(request):
    teacher = request.user
    dept = getattr(teacher, 'department', '')
    # Filter all pending items by teacher's department
    pending = Certificate.objects.filter(status='pending', student__department=dept).order_by('uploaded_at')
    pending_projects = Project.objects.filter(verified=False, student__department=dept).order_by('id')
    pending_skills = Skill.objects.filter(verified=False, student__department=dept).order_by('id')
    pending_competitions = Competition.objects.filter(verified=False, student__department=dept).order_by('id')
    pending_awards = Award.objects.filter(verified=False, student__department=dept).order_by('id')
    pending_internships = Internship.objects.filter(verified=False, student__department=dept).order_by('id')
    return render(request, 'dashboard/pending_certificates.html', {
        'pending': pending,
        'pending_projects': pending_projects,
        'pending_skills': pending_skills,
        'pending_competitions': pending_competitions,
        'pending_awards': pending_awards,
        'pending_internships': pending_internships,
    })


@login_required
@user_passes_test(is_teacher)
def teacher_student_requests(request, student_id):
    teacher = request.user
    student = get_object_or_404(StudentProfile, id=student_id, department=teacher.department)
    certs = student.certificates.filter(status='pending').order_by('-uploaded_at')
    projects = student.projects.filter(verified=False)
    skills = student.skills.filter(verified=False)
    competitions = student.competitions.filter(verified=False)
    awards = student.awards.filter(verified=False)
    internships = student.internships.filter(verified=False)
    return render(request, 'dashboard/teacher_student_requests.html', {
        'teacher': teacher,
        'student': student,
        'certs': certs,
        'projects': projects,
        'skills': skills,
        'competitions': competitions,
        'awards': awards,
        'internships': internships,
    })


@login_required
@teacher_required
def teacher_student_profile(request, student_id):
    teacher = request.user
    student = get_object_or_404(StudentProfile, id=student_id, department=teacher.department)
    # Only verified/approved items
    approved_certs = student.certificates.filter(status='approved').order_by('-uploaded_at')
    verified_projects = student.projects.filter(verified=True)
    verified_internships = student.internships.filter(verified=True)
    verified_competitions = student.competitions.filter(verified=True)
    verified_awards = student.awards.filter(verified=True)
    verified_skills = student.skills.filter(verified=True)
    return render(request, 'dashboard/teacher_student_profile.html', {
        'student': student,
        'projects': verified_projects,
        'certificates': approved_certs,
        'internships': verified_internships,
        'competitions': verified_competitions,
        'awards': verified_awards,
        'skills': verified_skills,
        'academic_records': student.academic_records.order_by('semester'),
    })


@login_required
@teacher_required
def teacher_save_academic(request, student_id):
    if request.method != 'POST':
        return redirect('dashboard:teacher_student_profile', student_id=student_id)
    teacher = request.user
    student = get_object_or_404(StudentProfile, id=student_id, department=teacher.department)
    semester = request.POST.get('semester')
    cgpa = request.POST.get('cgpa')
    attendance = request.POST.get('attendance_pct')
    # Build subjects table from repeated inputs; fallback to JSON/pairs if provided
    subjects_codes = request.POST.getlist('subject_code')
    subjects_names = request.POST.getlist('subject_name')
    subjects_grades = request.POST.getlist('subject_grade')
    grades = {}
    subjects = []
    for code, name, grade in zip(subjects_codes, subjects_names, subjects_grades):
        code = (code or '').strip()
        name = (name or '').strip()
        grade = (grade or '').strip()
        if code or name or grade:
            subjects.append({'code': code, 'name': name, 'grade': grade})
    if subjects:
        grades['subjects'] = subjects
    result_gpa = (request.POST.get('result_gpa') or '').strip()
    result_status = (request.POST.get('result_status') or '').strip()
    if result_gpa or result_status:
        res = {}
        if result_gpa:
            try:
                res['gpa'] = float(result_gpa)
            except ValueError:
                pass
        if result_status:
            res['status'] = result_status
        grades['result'] = res
    # Backwards compatibility: also accept grades_json if provided
    grades_json = request.POST.get('grades_json', '').strip()
    if not grades and grades_json:
        try:
            parsed = json.loads(grades_json)
            if isinstance(parsed, dict):
                grades = parsed
        except Exception:
            pass
    if not semester:
        messages.error(request, 'Semester is required')
        return redirect('dashboard:teacher_student_profile', student_id=student_id)
    try:
        semester_int = int(semester)
    except ValueError:
        messages.error(request, 'Semester must be a number')
        return redirect('dashboard:teacher_student_profile', student_id=student_id)
    # Parse numeric fields with safe defaults to satisfy NOT NULL constraints
    try:
        cgpa_val = Decimal(str(cgpa)) if cgpa not in (None, "") else Decimal("0")
    except InvalidOperation:
        messages.error(request, 'CGPA must be a number')
        return redirect('dashboard:teacher_student_profile', student_id=student_id)
    try:
        attendance_val = Decimal(str(attendance)) if attendance not in (None, "") else None
    except InvalidOperation:
        messages.error(request, 'Attendance must be a number')
        return redirect('dashboard:teacher_student_profile', student_id=student_id)

    # Ensure grades is at least an empty dict
    grades_payload = grades or {}

    # Use update_or_create so inserts include required fields
    student.academic_records.update_or_create(
        semester=semester_int,
        defaults={
            'cgpa': cgpa_val,
            'attendance_pct': attendance_val,
            'grades': grades_payload,
        }
    )
    messages.success(request, f'Semester {semester_int} academic record saved.')
    return redirect('dashboard:teacher_student_profile', student_id=student_id)

@login_required
@user_passes_test(is_teacher)
def approve_certificate(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    cert.approve(request.user)
    messages.success(request, f'Certificate "{cert.title}" approved.')
    return redirect('dashboard:pending_certificates')
@login_required
@user_passes_test(is_teacher)
def approve_internship(request, pk):
    it = get_object_or_404(Internship, pk=pk)
    it.verified = True
    it.verified_by = request.user
    it.save(update_fields=['verified','verified_by'])
    messages.success(request, 'Internship approved.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def reject_internship(request, pk):
    it = get_object_or_404(Internship, pk=pk)
    it.delete()
    messages.success(request, 'Internship rejected and removed.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def approve_competition(request, pk):
    c = get_object_or_404(Competition, pk=pk)
    c.verified = True
    c.verified_by = request.user
    c.save(update_fields=['verified','verified_by'])
    messages.success(request, 'Competition approved.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def reject_competition(request, pk):
    c = get_object_or_404(Competition, pk=pk)
    c.delete()
    messages.success(request, 'Competition rejected and removed.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def approve_award(request, pk):
    a = get_object_or_404(Award, pk=pk)
    a.verified = True
    a.verified_by = request.user
    a.save(update_fields=['verified','verified_by'])
    messages.success(request, 'Award approved.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def reject_award(request, pk):
    a = get_object_or_404(Award, pk=pk)
    a.delete()
    messages.success(request, 'Award rejected and removed.')
    return redirect('dashboard:pending_certificates')
@login_required
@user_passes_test(is_teacher)
def approve_project(request, pk):
    p = get_object_or_404(Project, pk=pk)
    p.verified = True
    p.verified_by = request.user
    p.save(update_fields=['verified','verified_by'])
    messages.success(request, f'Project "{p.title}" approved.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def reject_project(request, pk):
    p = get_object_or_404(Project, pk=pk)
    p.delete()
    messages.success(request, 'Project rejected and removed.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def approve_skill(request, pk):
    s = get_object_or_404(Skill, pk=pk)
    s.verified = True
    s.verified_by = request.user
    s.save(update_fields=['verified','verified_by'])
    messages.success(request, f'Skill "{s.name}" approved.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def reject_skill(request, pk):
    s = get_object_or_404(Skill, pk=pk)
    s.delete()
    messages.success(request, 'Skill rejected and removed.')
    return redirect('dashboard:pending_certificates')

@login_required
@user_passes_test(is_teacher)
def reject_certificate(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    reason = request.POST.get('reason', '')
    cert.reject(request.user, notes=reason)
    messages.success(request, f'Certificate "{cert.title}" rejected.')
    return redirect('dashboard:pending_certificates')

class CustomLoginView(LoginView):
    template_name = 'dashboard/login.html'
    authentication_form = RoleBasedLoginForm

    def get_success_url(self):
        user = self.request.user
        if hasattr(user, 'is_teacher') and user.is_teacher():
            return '/teacher/dashboard/'
        return '/'  # student dashboard

    def form_valid(self, form):
        user = form.get_user()
        selected_role = form.cleaned_data.get('role')
        if selected_role:
            # enforce that the authenticated user's role matches the selected role
            actual_role = getattr(user, 'role', 'student')
            if actual_role != selected_role:
                form.add_error(None, "Please select the correct role.")
                return self.form_invalid(form)
        return super().form_valid(form)


def logout_view(request):
    auth_logout(request)
    return redirect('dashboard:login')

# Student Dashboard
@login_required
@student_required
def student_dashboard(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        messages.info(request, "No student profile found. Please ask admin to create one for your account.")
        return render(request, 'dashboard/no_profile.html')
    # Only show teacher-verified/approved items on profile
    approved_certs = profile.certificates.filter(status='approved').order_by('-uploaded_at')[:10]
    verified_projects = profile.projects.filter(verified=True)
    verified_internships = profile.internships.filter(verified=True)
    verified_competitions = profile.competitions.filter(verified=True)
    verified_awards = profile.awards.filter(verified=True)
    verified_skills = profile.skills.filter(verified=True)
    profile_verified = (
        approved_certs.exists() or
        verified_projects.exists() or
        verified_internships.exists() or
        verified_competitions.exists() or
        verified_awards.exists() or
        verified_skills.exists()
    )
    context = {
        'student': profile,
        'projects': verified_projects,
        'certificates': approved_certs,
        'internships': verified_internships,
        'competitions': verified_competitions,
        'awards': verified_awards,
        'skills': verified_skills,
        'clubs': profile.club_activities.all(),
        'mentors': profile.mentors.all(),
        'academic_records': profile.academic_records.all(),
        'cert_form': CertificateUploadForm(),
        'profile_verified': profile_verified,
    }
    return render(request, 'dashboard/dashboard.html', context)


# Portfolio
@login_required
@student_required
def portfolio_choose(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        messages.info(request, "No student profile found. Please ask admin to create one for your account.")
        return render(request, 'dashboard/no_profile.html')
    return render(request, 'dashboard/portfolio_choose.html', { 'student': profile })


@login_required
@student_required
def portfolio_view(request, style: int):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        messages.info(request, "No student profile found. Please ask admin to create one for your account.")
        return render(request, 'dashboard/no_profile.html')
    # Only verified/approved items
    # derive focus and executive summary
    skills_qs = profile.skills.filter(verified=True)
    skill_names = [s.name.lower() for s in skills_qs]
    dept = (profile.department or '').lower()
    program = (profile.program or '').lower()

    def detect_focus():
        text = ' '.join(skill_names + [dept, program])
        if any(k in text for k in ['ml', 'machine learning', 'data', 'ai']):
            return 'Data/Machine Learning'
        if any(k in text for k in ['android', 'kotlin', 'flutter', 'ios', 'mobile', 'app']):
            return 'Mobile App Development'
        if any(k in text for k in ['react', 'angular', 'vue', 'django', 'express', 'node', 'web']):
            return 'Full-Stack Web Development'
        if any(k in text for k in ['devops', 'cloud', 'docker', 'kubernetes', 'aws', 'azure', 'gcp']):
            return 'Cloud/DevOps Engineering'
        if any(k in text for k in ['security', 'cyber', 'pentest']):
            return 'Cybersecurity'
        return 'Software Development'

    focus = detect_focus()
    SUMMARY_LIBRARY = {
        'Software Development': "Enthusiastic software developer with a strong foundation in computer science and hands-on experience delivering projects. Comfortable across the SDLC, writing clean code, and collaborating in agile teams.",
        'Full-Stack Web Development': "Full‑stack developer experienced building responsive web apps from concept to deployment. Skilled in modern front‑end frameworks and back‑end APIs, emphasizing performance, accessibility, and DX.",
        'Mobile App Development': "Mobile app developer experienced in building performant Android/iOS apps with modern toolchains. Focused on delightful UX, offline‑first patterns, and efficient CI/CD for mobile.",
        'Data/Machine Learning': "Data/ML student practitioner with experience turning datasets into insights and models. Comfortable with data pipelines, model training/evaluation, and communicating results to stakeholders.",
        'Cloud/DevOps Engineering': "Cloud/DevOps enthusiast with hands‑on exposure to containerization, IaC, and CI/CD. Passionate about reliable, observable systems and developer productivity.",
        'Cybersecurity': "Cybersecurity learner focusing on securing systems and applications. Interested in threat modeling, secure coding, and practical defense strategies.",
    }
    summary_title = focus
    summary_body = SUMMARY_LIBRARY.get(focus, SUMMARY_LIBRARY['Software Development'])

    context = {
        'student': profile,
        'projects': profile.projects.filter(verified=True),
        'internships': profile.internships.filter(verified=True),
        'competitions': profile.competitions.filter(verified=True),
        'awards': profile.awards.filter(verified=True),
        'skills': profile.skills.filter(verified=True),
        'certificates': profile.certificates.filter(status='approved').order_by('-uploaded_at')[:10],
        'summary_title': summary_title,
        'summary_body': summary_body,
    }
    # Only style 1 is supported
    return render(request, 'dashboard/portfolio_style_1.html', context)

# Teacher Dashboard
@login_required
@teacher_required
def teacher_dashboard(request):
    teacher = request.user
    students = StudentProfile.objects.filter(department=teacher.department).order_by('full_name')
    # Build per-student pending requests counters as attributes to avoid custom template filters
    for s in students:
        s.pending_certs = s.certificates.filter(status='pending').count()
        s.pending_projects = s.projects.filter(verified=False).count()
        s.pending_skills = s.skills.filter(verified=False).count()
        s.pending_competitions = s.competitions.filter(verified=False).count()
        s.pending_awards = s.awards.filter(verified=False).count()
        s.pending_internships = s.internships.filter(verified=False).count()
    return render(request, 'dashboard/teacher_dashboard.html', {
        'teacher': teacher,
        'students': students,
    })

# Contact Page and Profile Management
@login_required
@student_required
def contact_page(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        messages.info(request, "No student profile found. Please ask admin to create one for your account.")
        return render(request, 'dashboard/no_profile.html')
    
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('dashboard:contact_page')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = StudentProfileForm(instance=profile)
    
    context = {
        'student': profile,
        'form': form,
    }
    return render(request, 'dashboard/contact_page.html', context)


    
