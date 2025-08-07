from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('dashboard/patient/', views.patient_dashboard, name='patient_dashboard'),
    path('book/', views.book_appointment, name='book_appointment'),
    path('appointments/patient/', views.patient_appointments, name='patient_appointments'),
    path('appointments/doctor/', views.doctor_appointments, name='doctor_appointments'),
    path('doctor/edit-profile/', views.edit_doctor_profile, name='edit_doctor_profile'),
    path('doctor/schedule/', views.manage_schedule, name='manage_schedule'),
    path('patient/edit-profile/', views.edit_medical_history, name='edit_medical_history'),
    
]
