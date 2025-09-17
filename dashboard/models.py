from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import os
from django.core.exceptions import ValidationError
from django.conf import settings


def cert_upload_path(instance, filename):
    return f'certificates/{instance.student.user.id}/{filename}'

def validate_file_extension(file):
    ext = os.path.splitext(file.name)[1].lower()
    allowed = ['.pdf', '.jpg', '.jpeg', '.png']
    if ext not in allowed:
        raise ValidationError('Unsupported file extension.')

def validate_file_size(file):
    max_size = 5 * 1024 * 1024  # 5 MB
    if file.size > max_size:
        raise ValidationError('File too large. Max 5MB.')
    
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    department = models.CharField(max_length=120, blank=True, help_text='Required for teachers')

    def is_student(self):
        return self.role == 'student'

    def is_teacher(self):
        return self.role == 'teacher'

class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    photo = models.ImageField(upload_to='students/photos/', null=True, blank=True)
    registration_number = models.CharField(max_length=50, unique=True)
    roll_no = models.CharField(max_length=50, blank=True, null=True)
    department = models.CharField(max_length=120)
    program = models.CharField(max_length=80)   # e.g., B.Tech
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    semester = models.PositiveSmallIntegerField(null=True, blank=True)
    batch = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=[('active','Active'),('alumni','Alumni')], default='active')

    # contact & basic
    college_email = models.EmailField(null=True, blank=True)
    personal_email = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Basic Details
    father_name = models.CharField(max_length=255, null=True, blank=True)
    mother_name = models.CharField(max_length=255, null=True, blank=True)
    blood_group = models.CharField(max_length=10, null=True, blank=True, choices=[
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), 
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')
    ])
    student_status = models.CharField(max_length=20, choices=[
        ('pursuing', 'Pursuing'), ('alumni', 'Alumni')
    ], default='pursuing')

    # cached academics
    current_cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    attendance_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.full_name} ({self.registration_number})'

class AcademicRecord(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='academic_records')
    semester = models.PositiveSmallIntegerField()
    cgpa = models.DecimalField(max_digits=4, decimal_places=2)
    grades = models.JSONField(default=dict, blank=True)  # {"CS101": "A", ...}
    attendance_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student','semester')
        ordering = ['semester']

    def __str__(self):
        return f'{self.student.registration_number} - Sem {self.semester}'

# Verification-enabled models: Certificates, Internships, Projects, Competitions, Awards, ClubActivities

class Certificate(models.Model):
    STATUS_CHOICES = [('pending','Pending'), ('approved','Approved'), ('rejected','Rejected')]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='certificates')
    title = models.CharField(max_length=255)
    issuer = models.CharField(max_length=200, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    file = models.FileField(upload_to=cert_upload_path, validators=[validate_file_extension, validate_file_size])
    credential_url = models.URLField(null=True, blank=True)
    skills_tagged = models.CharField(max_length=255, blank=True)  # comma separated tags
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_certificates')
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)

    def approve(self, user):
        self.status = 'approved'
        self.verified_by = user
        self.verified_at = timezone.now()
        self.save(update_fields=['status','verified_by','verified_at'])

    def reject(self, user, notes=''):
        self.status = 'rejected'
        self.verified_by = user
        self.verified_at = timezone.now()
        self.verification_notes = notes
        self.save(update_fields=['status','verified_by','verified_at','verification_notes'])

    def __str__(self):
        return f'{self.title} ({self.student.registration_number})'

class Internship(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='internships')
    company = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    stipend = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    mentor_contact = models.CharField(max_length=200, blank=True)
    certificate = models.FileField(upload_to='internships/', validators=[validate_file_extension, validate_file_size], null=True, blank=True)
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_internships')

class Project(models.Model):
    PROJECT_TYPES = [('academic','Academic'),('personal','Personal'),('research','Research')]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=PROJECT_TYPES)
    description = models.TextField(blank=True)
    tech_stack = models.CharField(max_length=255, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    repo_link = models.URLField(null=True, blank=True)
    demo_link = models.URLField(null=True, blank=True)
    artifacts = models.FileField(upload_to='projects/', null=True, blank=True, validators=[validate_file_extension, validate_file_size])
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_projects')

class Competition(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='competitions')
    event = models.CharField(max_length=255)
    role = models.CharField(max_length=100, default='participant')  # attendee/speaker
    position = models.CharField(max_length=100, blank=True)  # winner/runner-up
    date = models.DateField(null=True, blank=True)
    proof = models.FileField(upload_to='competitions/', null=True, blank=True, validators=[validate_file_extension, validate_file_size])
    prize = models.CharField(max_length=200, blank=True)
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_competitions')

class Award(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='awards')
    name = models.CharField(max_length=255)
    issuer = models.CharField(max_length=255, blank=True)
    date = models.DateField(null=True, blank=True)
    level = models.CharField(max_length=100, blank=True)  # college/state/national
    proof = models.FileField(upload_to='awards/', null=True, blank=True, validators=[validate_file_extension, validate_file_size])
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_awards')

class Skill(models.Model):
    PROF_LEVEL = [('beginner','Beginner'),('intermediate','Intermediate'),('advanced','Advanced')]
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=120)
    proficiency = models.CharField(max_length=20, choices=PROF_LEVEL, default='beginner')
    evidence = models.TextField(blank=True)  # point to projects/certs
    certificate = models.FileField(upload_to='skills/', null=True, blank=True, validators=[validate_file_extension, validate_file_size])
    endorsements = models.PositiveIntegerField(default=0)
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='verified_skills')

class ClubActivity(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='club_activities')
    club_name = models.CharField(max_length=255)
    role = models.CharField(max_length=255, blank=True)
    start_year = models.PositiveSmallIntegerField(null=True, blank=True)
    end_year = models.PositiveSmallIntegerField(null=True, blank=True)
    activities = models.TextField(blank=True)
    hours = models.PositiveIntegerField(default=0)

class Mentor(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='mentors')
    name = models.CharField(max_length=255)
    designation = models.CharField(max_length=255, blank=True)
    contact = models.CharField(max_length=255, blank=True)
    relationship = models.CharField(max_length=255, blank=True)
    verified = models.BooleanField(default=False)
