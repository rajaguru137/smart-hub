from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django import forms
from .models import CustomUser, StudentProfile, Certificate, AcademicRecord, Project, Internship, Competition, Award, Skill, ClubActivity, Mentor


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "first_name", "last_name", "role", "department")


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = CustomUser
        fields = ("username", "email", "first_name", "last_name", "role", "department", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")


class StudentProfileInline(admin.StackedInline):
    model = StudentProfile
    can_delete = True
    extra = 0
    fk_name = 'user'
    fields = (
        'full_name','photo','registration_number','roll_no','department','program','year','semester','batch',
        'status','college_email','personal_email','phone','city','state','address','date_of_birth'
    )

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    inlines = [StudentProfileInline]

    list_display = ('username','email','first_name','last_name','role','department','is_staff','is_active')
    list_filter = ('role','department','is_staff','is_active','is_superuser','groups')
    search_fields = ('username','email','first_name','last_name')

    fieldsets = UserAdmin.fieldsets + (
        ('Role', {'fields': ('role','department')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username','password1','password2','email','first_name','last_name','role','department','is_staff','is_active'),
        }),
    )
@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name','registration_number','department','program','status')
    search_fields = ('full_name','registration_number','user__username')
    list_filter = ('department','program','status')

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('title','student','status','uploaded_at','verified_by')
    list_filter = ('status','issuer')
    actions = ['approve_selected']

    def approve_selected(self, request, queryset):
        from django.utils import timezone
        for cert in queryset:
            cert.approve(request.user)
        self.message_user(request, f'{queryset.count()} certificate(s) approved.')
    approve_selected.short_description = 'Approve selected certificates'

# Register other models normally
admin.site.register([AcademicRecord, Project, Internship, Competition, Award, Skill, ClubActivity, Mentor])