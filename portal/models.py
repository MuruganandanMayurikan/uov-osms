from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class StudentProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='student_profile')
    student_id=models.CharField(max_length=40,unique=True)
    def __str__(self): return self.user.get_full_name() or self.user.username

class Department(models.Model):
    name=models.CharField(max_length=140, unique=True)
    def __str__(self): return self.name

class Office(models.Model):
    name=models.CharField(max_length=160)
    department=models.ForeignKey(Department,on_delete=models.PROTECT,related_name='offices')
    head=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name='headed_offices')
    phone=models.CharField(max_length=40,blank=True)
    email=models.EmailField(blank=True)
    location=models.CharField(max_length=180,blank=True)
    opening_time=models.TimeField(null=True,blank=True)
    closing_time=models.TimeField(null=True,blank=True)
    services=models.TextField(blank=True,help_text='Enter one service per line')
    is_open=models.BooleanField(default=True)
    def __str__(self): return self.name

class StaffProfile(models.Model):
    STATUS=[('AVAILABLE','Available'),('BUSY','Busy'),('UNAVAILABLE','Unavailable'),('ON_LEAVE','On Leave'),('STALE','Stale')]
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='staff_profile')
    staff_id=models.CharField(max_length=40,unique=True,null=True,blank=True)
    department=models.ForeignKey(Department,on_delete=models.SET_NULL,null=True,blank=True,related_name='staff')
    office=models.ForeignKey(Office,on_delete=models.SET_NULL,null=True,blank=True,related_name='staff')
    is_approved=models.BooleanField(default=True,help_text='Sample application: staff accounts are active immediately.')
    role=models.CharField(max_length=30,choices=[('STAFF','Staff'),('HEAD','Office Head'),('ADMIN','Administrator')],default='STAFF')
    status=models.CharField(max_length=20,choices=STATUS,default='STALE')
    status_updated_at=models.DateTimeField(default=timezone.now)
    def effective_status(self):
        if self.status != 'ON_LEAVE' and timezone.now() - self.status_updated_at > timedelta(minutes=60):
            return 'STALE'
        return self.status
    @property
    def effective_status_display(self):
        return dict(self.STATUS).get(self.effective_status(), 'Stale')
    def __str__(self): return self.user.get_full_name() or self.user.username

class StatusLog(models.Model):
    staff=models.ForeignKey(StaffProfile,on_delete=models.CASCADE,related_name='history')
    status=models.CharField(max_length=20,choices=StaffProfile.STATUS)
    note=models.CharField(max_length=240,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']

class Notification(models.Model):
    recipient=models.ForeignKey(User,on_delete=models.CASCADE,related_name='osms_notifications')
    title=models.CharField(max_length=160)
    message=models.TextField()
    is_read=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
