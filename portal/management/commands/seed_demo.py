from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from portal.models import Department, Office, StaffProfile, StudentProfile, StatusLog


class Command(BaseCommand):
    help = 'Create safe local demonstration accounts and sample data (idempotent).'

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "seed_demo is disabled when DEBUG=False. Create fresh production accounts instead."
            )
        departments = {d.name: d for d in Department.objects.all()}
        if not departments:
            names = [
                'Administration', 'Academic Affairs', 'Finance', 'Examinations',
                'Student Affairs', 'Information Technology', 'Library',
                'Human Resources', 'Establishments', 'Welfare and Counselling',
            ]
            departments = {name: Department.objects.get_or_create(name=name)[0] for name in names}

        offices = list(Office.objects.select_related('department').order_by('id'))
        if not offices:
            first = next(iter(departments.values()))
            offices = [Office.objects.create(
                name='Administration Office', department=first,
                location='Main Campus (sample)', phone='024 222 2264',
                email='admin@example.edu', opening_time='08:30', closing_time='16:15',
                services='General administration\nUniversity records\nStudent inquiries', is_open=True,
            )]
        office = offices[0]
        department = office.department

        admin_user, created = User.objects.get_or_create(
            username='admin', defaults={'email': 'admin@example.edu', 'first_name': 'Demo Administrator',
                                        'is_staff': True, 'is_superuser': True, 'is_active': True}
        )
        if created:
            admin_user.set_password('UovDemo@12345')
            admin_user.save()
        else:
            changed = False
            if not admin_user.is_superuser:
                admin_user.is_superuser = True; changed = True
            if not admin_user.is_staff:
                admin_user.is_staff = True; changed = True
            if changed:
                admin_user.save(update_fields=['is_superuser', 'is_staff'])
        StaffProfile.objects.get_or_create(
            user=admin_user,
            defaults={'staff_id': 'DEMO-ADMIN', 'department': department, 'office': office,
                      'role': 'ADMIN', 'status': 'AVAILABLE', 'status_updated_at': timezone.now(),
                      'is_approved': True},
        )

        staff_user, created = User.objects.get_or_create(
            username='staffdemo', defaults={'email': 'staffdemo@example.edu', 'first_name': 'Demo Staff', 'is_active': True}
        )
        if created:
            staff_user.set_password('StaffDemo@123')
            staff_user.save()
        staff_profile, profile_created = StaffProfile.objects.get_or_create(
            user=staff_user,
            defaults={'staff_id': 'DEMO-STAFF-001', 'department': department, 'office': office,
                      'role': 'STAFF', 'status': 'AVAILABLE', 'status_updated_at': timezone.now(),
                      'is_approved': True},
        )
        if profile_created:
            StatusLog.objects.create(staff=staff_profile, status='AVAILABLE', note='Initial demo status')

        student_user, created = User.objects.get_or_create(
            username='studentdemo', defaults={'email': 'studentdemo@example.edu', 'first_name': 'Demo Student', 'is_active': True}
        )
        if created:
            student_user.set_password('StudentDemo@123')
            student_user.save()
        StudentProfile.objects.get_or_create(user=student_user, defaults={'student_id': 'DEMO-STUDENT-001'})

        self.stdout.write(self.style.SUCCESS('Demo data is ready.'))
        self.stdout.write('Administrator: admin / UovDemo@12345')
        self.stdout.write('Staff:         staffdemo / StaffDemo@123')
        self.stdout.write('Student:       studentdemo / StudentDemo@123')
        self.stdout.write(self.style.WARNING('Local academic demo only. Change these passwords before any shared or public deployment.'))
