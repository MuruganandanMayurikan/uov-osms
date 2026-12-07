from django.db import migrations, models
import django.db.models.deletion


def seed_departments_and_activate_staff(apps, schema_editor):
    Department = apps.get_model('portal', 'Department')
    StaffProfile = apps.get_model('portal', 'StaffProfile')
    defaults = [
        'Administration',
        'Academic Affairs',
        'Finance',
        'Examinations',
        'Student Affairs',
        'Information Technology',
        'Library',
        'Human Resources',
        'Establishments',
        'Welfare and Counselling',
    ]
    for name in defaults:
        Department.objects.get_or_create(name=name)
    for profile in StaffProfile.objects.select_related('office').all():
        if profile.office_id and not profile.department_id:
            profile.department_id = profile.office.department_id
            profile.save(update_fields=['department'])
    StaffProfile.objects.all().update(is_approved=True)


class Migration(migrations.Migration):
    dependencies = [('portal', '0001_initial')]
    operations = [
        migrations.AddField(
            model_name='staffprofile',
            name='department',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='staff', to='portal.department'),
        ),
        migrations.AlterField(
            model_name='staffprofile',
            name='is_approved',
            field=models.BooleanField(default=True, help_text='Sample application: staff accounts are active immediately.'),
        ),
        migrations.RunPython(seed_departments_and_activate_staff, migrations.RunPython.noop),
    ]
