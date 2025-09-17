from .models import Certificate, Project, Skill, Competition, Award, Internship, StudentProfile


def pending_approvals(request):
    if not request.user.is_authenticated:
        return {}
    user = request.user
    # Determine if user is a teacher by role helper if present
    is_teacher = False
    try:
        if hasattr(user, 'is_teacher') and callable(user.is_teacher):
            is_teacher = user.is_teacher()
    except Exception:
        is_teacher = False
    if not is_teacher:
        return {}
    department = getattr(user, 'department', '')
    pending_certificates = Certificate.objects.filter(status='pending', student__department=department).count()
    pending_projects = Project.objects.filter(verified=False, student__department=department).count()
    pending_skills = Skill.objects.filter(verified=False, student__department=department).count()
    pending_competitions = Competition.objects.filter(verified=False, student__department=department).count()
    pending_awards = Award.objects.filter(verified=False, student__department=department).count()
    pending_internships = Internship.objects.filter(verified=False, student__department=department).count()
    total_pending = sum([
        pending_certificates,
        pending_projects,
        pending_skills,
        pending_competitions,
        pending_awards,
        pending_internships,
    ])
    return {
        'pending_counts': {
            'total': total_pending,
            'certificates': pending_certificates,
            'projects': pending_projects,
            'skills': pending_skills,
            'competitions': pending_competitions,
            'awards': pending_awards,
            'internships': pending_internships,
        }
    }


