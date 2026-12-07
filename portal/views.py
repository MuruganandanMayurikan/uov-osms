from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from django.views.decorators.http import require_POST
from .models import Office, StaffProfile, StatusLog, Notification, Department, StudentProfile
from .forms import StudentRegistrationForm, StaffRegistrationForm, DepartmentForm


def role_home(user):
    if user.is_superuser:
        return 'administrator_dashboard'
    profile = getattr(user, 'staff_profile', None)
    if profile:
        if profile.role == 'ADMIN':
            return 'administrator_dashboard'
        if profile.role == 'HEAD':
            return 'office_head'
        return 'staff_dashboard'
    return 'home'


def login_view(request):
    if request.user.is_authenticated:
        return redirect(role_home(request.user))
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        user = authenticate(request, username=username, password=request.POST.get('password', ''))
        if user is not None:
            login(request, user)
            return redirect(role_home(user))
        messages.error(request, 'Invalid username or password.')
    return render(request, 'portal/login.html')


def staff_login_view(request):
    if request.user.is_authenticated:
        profile = getattr(request.user, 'staff_profile', None)
        if profile:
            return redirect('staff_dashboard')
        logout(request)
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        user = authenticate(request, username=username, password=request.POST.get('password', ''))
        profile = getattr(user, 'staff_profile', None) if user else None
        if user and profile:
            login(request, user)
            return redirect('staff_dashboard')
        messages.error(request, 'Staff login failed. Check your username and password, or use the student login.')
    return render(request, 'portal/staff_login.html')


def register_view(request):
    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Registration completed. You can now sign in.')
        return redirect('login')
    return render(request, 'portal/register.html', {'form': form})


def staff_register_view(request):
    form = StaffRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Staff account created and signed in successfully. No administrator approval is required.')
        return redirect('staff_dashboard')
    return render(request, 'portal/staff_register.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    q = request.GET.get('q', '').strip()
    dept = request.GET.get('department', '').strip()
    status = request.GET.get('status', '').strip().upper()
    all_offices = Office.objects.select_related('department').prefetch_related('staff')
    offices = all_offices

    if q:
        offices = offices.filter(
            Q(name__icontains=q)
            | Q(department__name__icontains=q)
            | Q(services__icontains=q)
        )
    if dept.isdigit():
        offices = offices.filter(department_id=int(dept))
    elif dept:
        dept = ''
    if status == 'OPEN':
        offices = offices.filter(is_open=True)
    elif status == 'CLOSED':
        offices = offices.filter(is_open=False)
    else:
        status = ''

    staff = list(StaffProfile.objects.select_related('user', 'office'))
    available_count = sum(1 for profile in staff if profile.effective_status() == 'AVAILABLE')
    departments = Department.objects.order_by('name')
    return render(request, 'portal/home.html', {
        'offices': offices.order_by('name'),
        'departments': departments,
        'selected_department': dept,
        'selected_status': status,
        'search_query': q,
        'result_count': offices.count(),
        'total_office_count': all_offices.count(),
        'has_search_filters': bool(q or dept or status),
        'open_count': all_offices.filter(is_open=True).count(),
        'closed_count': all_offices.filter(is_open=False).count(),
        'available_count': available_count,
        'staff_count': len(staff),
    })


def department_offices(request, department_id):
    # Return offices for the selected department in the staff registration form.
    offices = Office.objects.filter(department_id=department_id).order_by('name')
    return JsonResponse({'offices': [{'id': office.id, 'name': office.name} for office in offices]})


@login_required
def office_detail(request, pk):
    office = get_object_or_404(Office, pk=pk)
    staff = office.staff.select_related('user', 'office')
    return render(request, 'portal/office_detail.html', {'office': office, 'staff': staff})


@login_required
def staff_dashboard(request):
    profile = getattr(request.user, 'staff_profile', None)
    if not profile:
        messages.info(request, 'This account does not have a staff profile.')
        return redirect('home')
    return render(request, 'portal/staff_dashboard.html', {'profile': profile, 'history': profile.history.all()[:8]})


@login_required
def update_status(request):
    profile = getattr(request.user, 'staff_profile', None)
    if not profile:
        return redirect('staff_dashboard')
    allowed_statuses = {'AVAILABLE', 'BUSY', 'UNAVAILABLE', 'ON_LEAVE'}
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in allowed_statuses:
            profile.status = status
            profile.status_updated_at = timezone.now()
            profile.save(update_fields=['status', 'status_updated_at'])
            StatusLog.objects.create(staff=profile, status=status)
            messages.success(request, 'Your availability has been updated.')
        else:
            messages.error(request, 'Please select a valid availability status.')
        return redirect('staff_dashboard')
    return render(request, 'portal/status_update.html', {'profile': profile, 'status_choices': [x for x in StaffProfile.STATUS if x[0] != 'STALE']})


@login_required
def office_head(request):
    profile = getattr(request.user, 'staff_profile', None)
    if not (request.user.is_superuser or (profile and profile.role in ['HEAD', 'ADMIN'])):
        messages.error(request, 'You do not have permission to view the office head dashboard.')
        return redirect('home')
    if request.user.is_superuser:
        offices = Office.objects.select_related('department').prefetch_related('staff__user').all()
    else:
        offices = Office.objects.filter(pk=profile.office_id).select_related('department').prefetch_related('staff__user') if profile.office_id else Office.objects.none()
    return render(request, 'portal/office_head.html', {'offices': offices})


@login_required
def notifications(request):
    items = request.user.osms_notifications.all()
    if request.method == 'POST':
        items.filter(is_read=False).update(is_read=True)
        return redirect('notifications')
    return render(request, 'portal/notifications.html', {'items': items})


@login_required
def administrator_dashboard(request):
    profile = getattr(request.user, 'staff_profile', None)
    if not (request.user.is_superuser or (profile and profile.role == 'ADMIN')):
        messages.error(request, 'Administrator access only.')
        return redirect('home')
    profiles = list(StaffProfile.objects.all())
    stale = sum(1 for p in profiles if p.effective_status() == 'STALE')
    return render(request, 'portal/administrator.html', {'students': StudentProfile.objects.count(), 'offices': Office.objects.count(), 'staff': len(profiles), 'available': sum(1 for p in profiles if p.effective_status() == 'AVAILABLE'), 'open_offices': Office.objects.filter(is_open=True).count(), 'closed_offices': Office.objects.filter(is_open=False).count(), 'departments': Department.objects.count(), 'stale': stale})


def _is_admin(user):
    profile = getattr(user, 'staff_profile', None)
    return user.is_superuser or bool(profile and profile.role == 'ADMIN')


@login_required
def department_management(request):
    if not _is_admin(request.user):
        messages.error(request, 'Administrator access only.')
        return redirect('home')
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department added successfully.')
        return redirect('department_management')
    departments = Department.objects.prefetch_related('offices').order_by('name')
    return render(request, 'portal/departments.html', {'form': form, 'departments': departments})


@login_required
def department_edit(request, pk):
    if not _is_admin(request.user):
        messages.error(request, 'Administrator access only.')
        return redirect('home')
    department = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=department)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department updated successfully.')
        return redirect('department_management')
    return render(request, 'portal/department_edit.html', {'form': form, 'department': department})


@login_required
@require_POST
def department_delete(request, pk):
    if not _is_admin(request.user):
        messages.error(request, 'Administrator access only.')
        return redirect('home')
    department = get_object_or_404(Department, pk=pk)
    try:
        department.delete()
        messages.success(request, 'Department deleted successfully.')
    except Exception:
        messages.error(request, 'This department is linked to one or more offices or staff. Reassign them before deleting it.')
    return redirect('department_management')
