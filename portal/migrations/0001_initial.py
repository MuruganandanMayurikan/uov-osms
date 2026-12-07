# Initial database schema for the University of Vavuniya OSMS portal.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name='Department',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('name', models.CharField(max_length=140, unique=True))],
        ),
        migrations.CreateModel(
            name='Notification',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('title', models.CharField(max_length=160)), ('message', models.TextField()), ('is_read', models.BooleanField(default=False)), ('created_at', models.DateTimeField(auto_now_add=True)), ('recipient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='osms_notifications', to=settings.AUTH_USER_MODEL))],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='StudentProfile',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('student_id', models.CharField(max_length=40, unique=True)), ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='student_profile', to=settings.AUTH_USER_MODEL))],
        ),
        migrations.CreateModel(
            name='Office',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('name', models.CharField(max_length=160)), ('phone', models.CharField(blank=True, max_length=40)), ('email', models.EmailField(blank=True, max_length=254)), ('location', models.CharField(blank=True, max_length=180)), ('opening_time', models.TimeField(blank=True, null=True)), ('closing_time', models.TimeField(blank=True, null=True)), ('services', models.TextField(blank=True, help_text='Enter one service per line')), ('is_open', models.BooleanField(default=True)), ('department', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='offices', to='portal.department')), ('head', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='headed_offices', to=settings.AUTH_USER_MODEL))],
        ),
        migrations.CreateModel(
            name='StaffProfile',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('staff_id', models.CharField(blank=True, max_length=40, null=True, unique=True)), ('is_approved', models.BooleanField(default=True, help_text='Sample application: staff accounts are active immediately.')), ('role', models.CharField(choices=[('STAFF', 'Staff'), ('HEAD', 'Office Head'), ('ADMIN', 'Administrator')], default='STAFF', max_length=30)), ('status', models.CharField(choices=[('AVAILABLE', 'Available'), ('BUSY', 'Busy'), ('UNAVAILABLE', 'Unavailable'), ('ON_LEAVE', 'On Leave'), ('STALE', 'Stale')], default='STALE', max_length=20)), ('status_updated_at', models.DateTimeField(default=django.utils.timezone.now)), ('office', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='staff', to='portal.office')), ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='staff_profile', to=settings.AUTH_USER_MODEL))],
        ),
        migrations.CreateModel(
            name='StatusLog',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('status', models.CharField(choices=[('AVAILABLE', 'Available'), ('BUSY', 'Busy'), ('UNAVAILABLE', 'Unavailable'), ('ON_LEAVE', 'On Leave'), ('STALE', 'Stale')], max_length=20)), ('note', models.CharField(blank=True, max_length=240)), ('created_at', models.DateTimeField(auto_now_add=True)), ('staff', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='history', to='portal.staffprofile'))],
            options={'ordering': ['-created_at']},
        ),
    ]
