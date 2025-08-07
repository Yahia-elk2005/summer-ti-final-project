from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import User, DoctorProfile, PatientProfile ,AvailableSlot

def home(request):
    return render(request, 'core/home.html')


def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'core/signup.html')

        # Create the user
        user = User.objects.create_user(username=username, password=password, role=role)

        # Create role-specific profile
        if role == 'doctor':
            # You can collect these fields later in doctor profile update
            DoctorProfile.objects.create(user=user)
        elif role == 'patient':
            try:
                age = int(request.POST.get('age', 0))
                gender = request.POST.get('gender')
                medical_history = request.POST.get('medical_history')

                PatientProfile.objects.create(
                    user=user,
                    age=age,
                    gender=gender,
                    medical_history=medical_history
                )
            except Exception as e:
                messages.error(request, f'Error creating patient profile: {e}')
                user.delete()
                return render(request, 'core/signup.html')

        return redirect('login')

    return render(request, 'core/signup.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            if user.role == 'doctor':
                return redirect('doctor_dashboard')
            elif user.role == 'patient':
                return redirect('patient_dashboard')
            else:
                return redirect('/admin')
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'core/login.html')

    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def doctor_dashboard(request):
    if not request.user.is_authenticated or request.user.role != 'doctor':
        return redirect('login')
    return render(request, 'core/doctor_dashboard.html')


def patient_dashboard(request):
    if not request.user.is_authenticated or request.user.role != 'patient':
        return redirect('login')
    return render(request, 'core/patient_dashboard.html')

from .models import DoctorProfile, Appointment, PatientProfile
from django.contrib.auth.decorators import login_required
from datetime import datetime

@login_required
def book_appointment(request):
    if request.user.role != 'patient':
        return redirect('home')

    doctors = DoctorProfile.objects.all()
    selected_doctor = None
    available_slots = []

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        slot_id = request.POST.get('slot_id')
        reason = request.POST.get('reason')

        doctor = DoctorProfile.objects.get(id=doctor_id)
        patient = PatientProfile.objects.get(user=request.user)
        slot = AvailableSlot.objects.get(id=slot_id)

        # Create appointment
        Appointment.objects.create(
            doctor=doctor,
            patient=patient,
            date=slot.date,
            time=slot.time,
            reason=reason
        )

        # Delete used slot
        slot.delete()

        messages.success(request, "Appointment booked successfully.")
        return redirect('patient_dashboard')

    elif request.method == 'GET' and 'doctor_id' in request.GET:
        doctor_id = request.GET.get('doctor_id')
        selected_doctor = DoctorProfile.objects.get(id=doctor_id)
        available_slots = AvailableSlot.objects.filter(doctor=selected_doctor).order_by('date', 'time')

    return render(request, 'core/book_appointment.html', {
        'doctors': doctors,
        'selected_doctor': selected_doctor,
        'available_slots': available_slots
    })

    doctors = DoctorProfile.objects.all()

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        date = request.POST.get('date')
        time = request.POST.get('time')
        reason = request.POST.get('reason')

        doctor = DoctorProfile.objects.get(id=doctor_id)
        patient = PatientProfile.objects.get(user=request.user)

        # Check if time slot is already booked
        if Appointment.objects.filter(doctor=doctor, date=date, time=time).exists():
            messages.error(request, "This time slot is already booked.")
        else:
            Appointment.objects.create(
                doctor=doctor,
                patient=patient,
                date=date,
                time=time,
                reason=reason
            )
            messages.success(request, "Appointment booked successfully.")
            return redirect('patient_dashboard')

    return render(request, 'core/book_appointment.html', {'doctors': doctors})
@login_required
def patient_appointments(request):
    if request.user.role != 'patient':
        return redirect('home')

    patient = PatientProfile.objects.get(user=request.user)

    if request.method == 'POST':
        appt_id = request.POST.get('appointment_id')
        Appointment.objects.filter(id=appt_id, patient=patient).delete()
        messages.success(request, "Appointment cancelled successfully.")

    appointments = Appointment.objects.filter(patient=patient).order_by('date', 'time')

    return render(request, 'core/patient_appointments.html', {
        'appointments': appointments
    })


@login_required
def doctor_appointments(request):
    if request.user.role != 'doctor':
        return redirect('home')

    doctor = DoctorProfile.objects.get(user=request.user)

    if request.method == 'POST':
        appt_id = request.POST.get('appointment_id')
        Appointment.objects.filter(id=appt_id, doctor=doctor).delete()
        messages.success(request, "Appointment canceled.")

    appointments = Appointment.objects.filter(doctor=doctor).order_by('date', 'time')

    return render(request, 'core/doctor_appointments.html', {
        'appointments': appointments
    })

@login_required
def edit_doctor_profile(request):
    if request.user.role != 'doctor':
        return redirect('home')

    doctor = DoctorProfile.objects.get(user=request.user)

    if request.method == 'POST':
        doctor.specialization = request.POST.get('specialization')
        doctor.clinic = request.POST.get('clinic')
        doctor.license_no = request.POST.get('license_no')
        doctor.schedule = request.POST.get('schedule')
        doctor.save()

        messages.success(request, "Profile updated successfully.")
        return redirect('doctor_dashboard')

    return render(request, 'core/edit_doctor_profile.html', {'doctor': doctor})

@login_required
def manage_schedule(request):
    if request.user.role != 'doctor':
        return redirect('home')

    doctor = DoctorProfile.objects.get(user=request.user)

    if request.method == 'POST':
        if 'add_slot' in request.POST:
            date = request.POST.get('date')
            time = request.POST.get('time')

            # Prevent duplicate slots
            if not AvailableSlot.objects.filter(doctor=doctor, date=date, time=time).exists():
                AvailableSlot.objects.create(doctor=doctor, date=date, time=time)
                messages.success(request, "Slot added.")
            else:
                messages.warning(request, "This slot already exists.")

        elif 'delete_slot' in request.POST:
            slot_id = request.POST.get('slot_id')
            AvailableSlot.objects.filter(id=slot_id, doctor=doctor).delete()
            messages.success(request, "Slot removed.")

    slots = AvailableSlot.objects.filter(doctor=doctor).order_by('date', 'time')

    return render(request, 'core/manage_schedule.html', {
        'slots': slots
    })
@login_required
def edit_medical_history(request):
    if request.user.role != 'patient':
        return redirect('home')

    patient = PatientProfile.objects.get(user=request.user)

    if request.method == 'POST':
        patient.age = request.POST.get('age')
        patient.gender = request.POST.get('gender')
        patient.medical_history = request.POST.get('medical_history')
        patient.save()

        # Optionally update username too
        new_name = request.POST.get('name')
        if new_name:
            request.user.username = new_name
            request.user.save()

        messages.success(request, "Profile updated successfully.")
        return redirect('patient_dashboard')

    return render(request, 'core/edit_medical_history.html', {
        'patient': patient
    })