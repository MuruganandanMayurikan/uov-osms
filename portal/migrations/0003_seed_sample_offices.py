from django.db import migrations
from datetime import time


def seed_sample_offices(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    Office = apps.get_model('portal', 'Office')

    samples = [
        ('Administration', 'Administration Office', 'General administration, letters and university records', 'Main Campus (sample)'),
        ('Academic Affairs', 'Academic Affairs Office', 'Academic records, course information and academic coordination', 'Main Campus (sample)'),
        ('Finance', 'Finance Branch', 'Student payments, receipts and finance inquiries', 'Main Campus (sample)'),
        ('Examinations', 'Examinations Branch', 'Examination applications, results and transcripts', 'Main Campus (sample)'),
        ('Student Affairs', 'Student Affairs Office', 'Student requests, certificates and general guidance', 'Main Campus (sample)'),
        ('Information Technology', 'ICT Support Centre', 'IT support, account assistance and network inquiries', 'Main Campus (sample)'),
        ('Library', 'University Library', 'Book lending, library membership and research support', 'Main Campus (sample)'),
        ('Human Resources', 'Human Resources Office', 'Staff records, leave and employment inquiries', 'Main Campus (sample)'),
        ('Establishments', 'Establishments Branch', 'Establishment records and staff service matters', 'Main Campus (sample)'),
        ('Welfare and Counselling', 'Student Welfare and Counselling Unit', 'Student welfare information and counselling appointments', 'Main Campus (sample)'),
    ]
    for department_name, office_name, services, location in samples:
        department = Department.objects.filter(name=department_name).first()
        if not department:
            department = Department.objects.create(name=department_name)
        Office.objects.get_or_create(
            name=office_name,
            department=department,
            defaults={
                'services': services,
                'location': location,
                'opening_time': time(8, 30),
                'closing_time': time(16, 15),
                'is_open': True,
            },
        )


class Migration(migrations.Migration):
    dependencies = [('portal', '0002_staff_department_and_sample_departments')]
    operations = [migrations.RunPython(seed_sample_offices, migrations.RunPython.noop)]
