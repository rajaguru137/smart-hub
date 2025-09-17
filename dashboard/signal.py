from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import AcademicRecord

@receiver(post_save, sender=AcademicRecord)
def recompute_cgpa(sender, instance, **kwargs):
    student = instance.student
    records = student.academic_records.all()
    if records.exists():
        avg = sum([float(r.cgpa) for r in records]) / records.count()
        student.current_cgpa = round(avg,2)
        # You could also compute weighted avg if needed
        student.save(update_fields=['current_cgpa'])
