from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from datetime import datetime
from decimal import Decimal, InvalidOperation

from .models import Hospital, Doctor, Department, Patient
from appointments.models import Appointment


def home(request):
    featured_doctors = list(
        Doctor.objects.filter(available=True)
        .select_related("user", "hospital", "department")
        .order_by("id")[:4]
    )
    if len(featured_doctors) < 4:
        featured_doctors = list(
            Doctor.objects.select_related("user", "hospital", "department").order_by("id")[:4]
        )

    context = {
        "departments": Department.objects.select_related("hospital").order_by("id")[:6],
        "featured_doctors": featured_doctors,
        "hospital_count": Hospital.objects.count(),
        "department_count": Department.objects.count(),
        "doctor_count": Doctor.objects.count(),
        "patient_count": Patient.objects.count(),
    }
    return render(request, "hospital/home.html", context)


def hospital_list(request):
    hospitals = Hospital.objects.all()
    context = {
        "hospitals": hospitals,
        "hospital_count": hospitals.count(),
    }
    return render(request, "hospital/hospital_list.html", context)


def hospital_detail(request, hospital_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    departments = hospital.departments.all()

    context = {
        "hospital": hospital,
        "departments": departments,
        "doctor_count": Doctor.objects.filter(hospital=hospital).count(),
    }
    return render(request, "hospital/hospital_detail.html", context)


def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    context = {
        "doctor": doctor,
        "related_doctors": Doctor.objects.filter(department=doctor.department)
        .exclude(id=doctor.id)
        .select_related("user", "department", "hospital")[:3],
    }
    return render(request, "hospital/doctor_detail.html", context)


@login_required
def patient_dashboard(request):
    patient = Patient.objects.filter(user=request.user).first()
    base_qs = Appointment.objects.filter(patient=patient) if patient else Appointment.objects.none()
    today = date_today()

    context = {
        "patient": patient,
        "total_count": base_qs.count(),
        "pending_count": base_qs.filter(status="Pending").count(),
        "approved_count": base_qs.filter(status="Approved").count(),
        "completed_count": base_qs.filter(status="Completed").count(),
        "cancelled_count": base_qs.filter(status="Cancelled").count(),
        "upcoming_appointment": base_qs.filter(
            appointment_date__gte=today, status__in=["Pending", "Approved"]
        ).select_related("doctor__user", "hospital", "department").order_by("appointment_date", "appointment_time").first(),
        "recent_appointments": base_qs.select_related(
            "doctor__user", "hospital", "department"
        ).order_by("-appointment_date", "-appointment_time")[:6],
        "available_doctors_count": Doctor.objects.filter(available=True).count(),
        "department_count": Department.objects.count(),
    }
    return render(request, "hospital/patient_dashboard.html", context)


@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.filter(user=request.user).select_related("hospital", "department").first()
    base_qs = Appointment.objects.filter(doctor=doctor) if doctor else Appointment.objects.none()
    today = date_today()

    context = {
        "doctor": doctor,
        "total_count": base_qs.count(),
        "pending_count": base_qs.filter(status="Pending").count(),
        "approved_count": base_qs.filter(status="Approved").count(),
        "completed_count": base_qs.filter(status="Completed").count(),
        "cancelled_count": base_qs.filter(status="Cancelled").count(),
        "today_appointments": base_qs.filter(appointment_date=today).select_related("patient__user").order_by("appointment_time"),
        "upcoming_appointments": base_qs.filter(
            appointment_date__gte=today, status__in=["Pending", "Approved"]
        ).select_related("patient__user").order_by("appointment_date", "appointment_time")[:5],
        "recent_appointments": base_qs.select_related("patient__user", "department").order_by("-created_at")[:6],
        "patients_count": base_qs.values("patient").distinct().count(),
        "slots_count": doctor.time_slots.count() if doctor else 0,
        "today": today,
        "today_count": base_qs.filter(appointment_date=today).exclude(status="Cancelled").count(),
        "upcoming_count": base_qs.filter(
            appointment_date__gte=today, status__in=["Pending", "Approved"]
        ).count(),
    }
    return render(request, "hospital/doctor_dashboard.html", context)


def about(request):
    context = {
        "hospital_count": Hospital.objects.count(),
        "department_count": Department.objects.count(),
        "doctor_count": Doctor.objects.count(),
        "patient_count": Patient.objects.count(),
    }
    return render(request, "hospital/about.html", context)


def contact(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if not request.POST.get("email", "").strip() or not request.POST.get("message", "").strip():
            messages.warning(request, "Please fill in your name/email and message so our team can respond.")
            return redirect("contact")
        greeting = f"Thank you, {name}! " if name else "Thank you! "
        messages.success(
            request,
            greeting + "Your message has been received. Our support team will get back to you shortly."
        )
        return redirect("contact")
    return render(request, "hospital/contact.html")


def doctor_list(request):
    doctors = Doctor.objects.filter(available=True)
    context = {
        "doctors": doctors,
        "specializations": sorted(set(s.strip() for s in Doctor.objects.exclude(specialization="").values_list("specialization", flat=True) if s and s.strip())),
        "hospitals": Hospital.objects.all(),
    }
    return render(request, "hospital/doctor_list.html", context)


def department_list(request):
    departments = Department.objects.all()
    return render(request, "hospital/department_list.html", {
        "departments": departments,
        "department_count": departments.count(),
    })


def department_detail(request, department_id):
    department = get_object_or_404(Department, id=department_id)
    doctors = department.doctors.all()
    context = {
        "department": department,
        "doctors": doctors,
    }
    return render(request, "hospital/department_detail.html", context)


@login_required
def patient_profile(request):
    patient = Patient.objects.filter(user=request.user).first()

    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get("first_name", user.first_name).strip()
        user.last_name = request.POST.get("last_name", user.last_name).strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        if email:
            user.email = email
        if phone:
            user.phone = phone
        user.save()

        if patient:
            dob = request.POST.get("date_of_birth", "").strip()
            if dob:
                try:
                    patient.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date()
                except ValueError:
                    messages.warning(request, "Invalid date of birth format. Other details were saved.")
            gender = request.POST.get("gender", "").strip()
            if gender in dict(Patient.GENDER_CHOICES):
                patient.gender = gender
            blood_group = request.POST.get("blood_group", "").strip()
            if blood_group in dict(Patient.BLOOD_GROUP_CHOICES):
                patient.blood_group = blood_group
            patient.address = request.POST.get("address", patient.address).strip()
            patient.emergency_contact = request.POST.get("emergency_contact", patient.emergency_contact).strip()[:15]
            if request.FILES.get("photo"):
                patient.photo = request.FILES["photo"]
            patient.save()

        messages.success(request, "Your profile has been updated successfully.")
        return redirect("patient_profile")

    return render(request, "hospital/patient_profile.html", {"patient": patient})


@login_required
def doctor_profile(request):
    doctor = Doctor.objects.filter(user=request.user).select_related("hospital", "department").first()

    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get("first_name", user.first_name).strip()
        user.last_name = request.POST.get("last_name", user.last_name).strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        if email:
            user.email = email
        if phone:
            user.phone = phone
        user.save()

        if doctor:
            specialization = request.POST.get("specialization", "").strip()
            qualification = request.POST.get("qualification", "").strip()
            if specialization:
                doctor.specialization = specialization
            if qualification:
                doctor.qualification = qualification
            if phone:
                doctor.phone = phone
            exp_raw = request.POST.get("experience", "").strip()
            if exp_raw:
                try:
                    doctor.experience = max(0, int(float(exp_raw)))
                except ValueError:
                    pass
            fee_raw = request.POST.get("consultation_fee", "").strip()
            if fee_raw:
                try:
                    fee = Decimal(fee_raw)
                    if fee >= 0:
                        doctor.consultation_fee = fee
                except InvalidOperation:
                    pass
            doctor.available = request.POST.get("available") == "on"
            if request.FILES.get("photo"):
                doctor.photo = request.FILES["photo"]
            doctor.save()

        messages.success(request, "Your profile has been updated successfully.")
        return redirect("doctor_profile")

    return render(request, "hospital/doctor_profile.html", {
        "doctor": doctor,
        "pending_count": Appointment.objects.filter(
            doctor__user=request.user, status="Pending"
        ).count(),
    })


def date_today():
    return datetime.now().date()
