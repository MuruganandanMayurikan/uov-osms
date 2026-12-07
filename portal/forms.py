from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from .models import StudentProfile, StaffProfile, Office, Department


class StyledFormMixin:
    def style_fields(self):
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()


class StudentRegistrationForm(forms.Form, StyledFormMixin):
    full_name = forms.CharField(max_length=160, label='Full name', widget=forms.TextInput(attrs={'placeholder': 'Full name'}))
    student_id = forms.CharField(max_length=40, label='Student ID', widget=forms.TextInput(attrs={'placeholder': 'Student ID'}))
    email = forms.EmailField(label='University email', widget=forms.EmailInput(attrs={'placeholder': 'name@vau.ac.lk'}))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'placeholder': 'Create a password'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'placeholder': 'Confirm your password'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()

    def clean_student_id(self):
        value = self.cleaned_data['student_id'].strip()
        if StudentProfile.objects.filter(student_id=value).exists():
            raise forms.ValidationError('This student ID is already registered.')
        return value

    def clean_email(self):
        value = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise forms.ValidationError('This email is already registered.')
        return value

    def clean(self):
        data = super().clean()
        if data.get('password1') and data.get('password2') and data['password1'] != data['password2']:
            self.add_error('password2', 'Passwords do not match.')
        if data.get('password1'):
            try:
                validate_password(data['password1'])
            except forms.ValidationError as exc:
                self.add_error('password1', exc)
        return data

    @transaction.atomic
    def save(self):
        full_name = self.cleaned_data['full_name'].strip()
        username = self.cleaned_data['student_id'].strip()
        user = User.objects.create_user(username=username, email=self.cleaned_data['email'], password=self.cleaned_data['password1'], first_name=full_name)
        StudentProfile.objects.create(user=user, student_id=username)
        return user


class StaffRegistrationForm(forms.Form, StyledFormMixin):
    staff_id = forms.CharField(max_length=40, label='Staff ID', widget=forms.TextInput(attrs={'placeholder': 'e.g. UOV/STAFF/001'}))
    full_name = forms.CharField(max_length=160, label='Full name', widget=forms.TextInput(attrs={'placeholder': 'Full name'}))
    username = forms.CharField(max_length=150, label='Username', widget=forms.TextInput(attrs={'placeholder': 'Choose a username'}))
    email = forms.EmailField(label='University email', widget=forms.EmailInput(attrs={'placeholder': 'name@vau.ac.lk'}))
    department = forms.ModelChoiceField(queryset=Department.objects.order_by('name'), required=True, empty_label='Select department', label='Department')
    office = forms.ModelChoiceField(queryset=Office.objects.select_related('department').order_by('name'), required=False, empty_label='Select office (optional)', label='Assigned office')
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'placeholder': 'Create a password'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'placeholder': 'Confirm your password'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()
        self.fields['office'].widget.attrs['class'] = 'form-select'
        self.fields['department'].widget.attrs.update({
            'class': 'form-select',
            'id': 'id_department',
        })
        self.fields['office'].widget.attrs.update({
            'class': 'form-select',
            'id': 'id_office',
        })
        # On initial load, wait for a department selection. On POST, limit
        # offices to the selected department so mismatched assignments fail.
        department_id = self.data.get('department') if self.is_bound else None
        if department_id and str(department_id).isdigit():
            self.fields['office'].queryset = Office.objects.filter(
                department_id=int(department_id)
            ).select_related('department').order_by('name')
        else:
            self.fields['office'].queryset = Office.objects.none()

    def clean_staff_id(self):
        value = self.cleaned_data['staff_id'].strip()
        if StaffProfile.objects.filter(staff_id__iexact=value).exists():
            raise forms.ValidationError('This Staff ID is already registered.')
        return value

    def clean_username(self):
        value = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=value).exists():
            raise forms.ValidationError('This username is already taken.')
        return value

    def clean_email(self):
        value = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise forms.ValidationError('This email is already registered.')
        return value

    def clean(self):
        data = super().clean()
        if data.get('password1') and data.get('password2') and data['password1'] != data['password2']:
            self.add_error('password2', 'Passwords do not match.')
        if data.get('password1'):
            try:
                validate_password(data['password1'])
            except forms.ValidationError as exc:
                self.add_error('password1', exc)
        office = data.get('office')
        department = data.get('department')
        if office and department and office.department_id != department.id:
            self.add_error('office', 'Please select an office in the chosen department.')
        return data

    @transaction.atomic
    def save(self):
        user = User.objects.create_user(username=self.cleaned_data['username'], email=self.cleaned_data['email'], password=self.cleaned_data['password1'], first_name=self.cleaned_data['full_name'].strip())
        StaffProfile.objects.create(user=user, staff_id=self.cleaned_data['staff_id'], department=self.cleaned_data['department'], office=self.cleaned_data.get('office'), role='STAFF', status='STALE', is_approved=True)
        return user


class DepartmentForm(forms.ModelForm, StyledFormMixin):
    class Meta:
        model = Department
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'placeholder': 'e.g. Faculty of Applied Science'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()

    def clean_name(self):
        return self.cleaned_data['name'].strip()
