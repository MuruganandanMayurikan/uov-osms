from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('staff/login/', views.staff_login_view, name='staff_login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('staff/register/', views.staff_register_view, name='staff_register'),
    path('departments/<int:department_id>/offices/', views.department_offices, name='department_offices'),
    path('office/<int:pk>/', views.office_detail, name='office_detail'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/status/', views.update_status, name='update_status'),
    path('office-head/', views.office_head, name='office_head'),
    path('administrator/', views.administrator_dashboard, name='administrator_dashboard'),
    path('administrator/departments/', views.department_management, name='department_management'),
    path('administrator/departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
    path('administrator/departments/<int:pk>/delete/', views.department_delete, name='department_delete'),
    path('notifications/', views.notifications, name='notifications'),
]
