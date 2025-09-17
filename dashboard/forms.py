from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Certificate, StudentProfile, Project, Skill, Internship, Competition, Award

class CertificateUploadForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ['title','issuer','issue_date','file','credential_url','skills_tagged']

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        exclude = ('user','created_at','updated_at','current_cgpa','attendance_pct')
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'blood_group': forms.Select(choices=StudentProfile._meta.get_field('blood_group').choices),
            'student_status': forms.Select(choices=StudentProfile._meta.get_field('student_status').choices),
        }

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        exclude = ('student',)

class RoleBasedLoginForm(AuthenticationForm):
    role = forms.ChoiceField(
        choices=[('','Select Role'), ('student','Student'), ('teacher','Teacher')], 
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_css = 'form-control'
        self.fields['username'].widget.attrs.update({'class': input_css, 'placeholder': 'Username'})
        self.fields['password'].widget.attrs.update({'class': input_css, 'placeholder': 'Password'})
        # Ensure role field keeps Bootstrap styling if rendered
        if 'role' in self.fields:
            self.fields['role'].widget.attrs.setdefault('class', 'form-select')


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'proficiency', 'evidence', 'certificate']


class InternshipForm(forms.ModelForm):
    class Meta:
        model = Internship
        exclude = ('student','verified','verified_by')


class CompetitionForm(forms.ModelForm):
    class Meta:
        model = Competition
        exclude = ('student',)


class AwardForm(forms.ModelForm):
    class Meta:
        model = Award
        exclude = ('student',)