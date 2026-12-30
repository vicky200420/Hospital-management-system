from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import date

from hospital.models import Hospital, Department, Doctor, Patient
from appointments.models import Appointment
from accounts.models import User
from .forms import HospitalForm, DepartmentForm, DoctorUserForm, DoctorProfileForm, PatientUserForm, PatientProfileForm


MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _appointment_analytics():
    total = Appointment.objects.count()
    pending = Appointment.objects.filter(status="Pending").count()
    approved = Appointment.objects.filter(status="Approved").count()
    completed = Appointment.objects.filter(status="Completed").count()
    cancelled = Appointment.objects.filter(status="Cancelled").count()

    labels, data = [], []
    y, m = date.today().year, date.today().month
    months = []
    for _ in range(6):
        months.append((y, m))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    months.reverse()
    for yy, mm in months:
        labels.append(f"{MONTH_NAMES[mm - 1]} {str(yy)[2:]}")
        data.append(Appointment.objects.filter(appointment_date__year=yy, appointment_date__month=mm).count())

    departments = list(Department.objects.all().order_by("id")[:8])
    dept_labels = [d.name for d in departments]
    dept_appt_data = [Appointment.objects.filter(department=d).count() for d in departments]
    dept_doctor_data = [d.doctors.count() for d in departments]

    return {
        "appointment_count": total,
        "pending_count": pending,
        "approved_count": approved,
        "completed_count": completed,
        "cancelled_count": cancelled,
        "status_labels": ["Pending", "Approved", "Completed", "Cancelled"],
        "status_data": [pending, approved, completed, cancelled],
        "monthly_labels": labels,
        "monthly_data": data,
        "dept_labels": dept_labels,
        "dept_appt_data": dept_appt_data,
        "dept_doctor_data": dept_doctor_data,
        "today_appointments_count": Appointment.objects.filter(appointment_date=date.today()).count(),
        "completion_rate": round((completed / total) * 100, 1) if total else 0,
        "approval_rate": round(((approved + completed) / total) * 100, 1) if total else 0,
    }


@login_required
def admin_dashboard(request):
    context = {
        "hospital_count": Hospital.objects.count(),
        "department_count": Department.objects.count(),
        "doctor_count": Doctor.objects.count(),
        "patient_count": Patient.objects.count(),
        "appointment_count": Appointment.objects.count(),
        "pending_count": Appointment.objects.filter(status="Pending").count(),
        "recent_appointments": Appointment.objects.select_related(
            "patient__user", "doctor__user", "department", "hospital"
        ).order_by("-created_at")[:5],
    }
    context.update(_appointment_analytics())

    activities = []
    for apt in Appointment.objects.select_related("patient__user", "doctor__user").order_by("-created_at")[:5]:
        activities.append({
            "icon": "fa-calendar-check",
            "tone": "green" if apt.status in ("Approved", "Completed") else ("orange" if apt.status == "Pending" else "red"),
            "text": f"{apt.patient.user.get_full_name() or apt.patient.user.username} booked Dr. {apt.doctor.user.get_full_name()}",
            "time": apt.created_at,
            "meta": apt.status,
        })
    for doc in Doctor.objects.select_related("user", "department").order_by("-created_at")[:3]:
        activities.append({
            "icon": "fa-user-doctor",
            "tone": "",
            "text": f"Dr. {doc.user.get_full_name()} joined {doc.department.name}",
            "time": doc.created_at,
            "meta": "New doctor",
        })
    activities.sort(key=lambda item: item["time"], reverse=True)
    context["recent_activities"] = activities[:6]
    return render(request, "dashboard/admin_dashboard.html", context)


@login_required
def appointment_list(request):
    appointments = Appointment.objects.select_related("patient__user", "doctor__user", "hospital", "department").order_by("-appointment_date")
    context = {
        "appointments": appointments,
        "total_count": appointments.count(),
        "pending_count": appointments.filter(status="Pending").count(),
        "approved_count": appointments.filter(status="Approved").count(),
        "completed_count": appointments.filter(status="Completed").count(),
        "cancelled_count": appointments.filter(status="Cancelled").count(),
    }
    return render(request, "dashboard/appointment_list.html", context)


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    appointment.delete()
    messages.success(request, "Appointment deleted successfully.")
    return redirect("appointment_list")


# ===== HOSPITAL CRUD =====

@login_required
def hospital_list(request):
    hospitals = Hospital.objects.all().order_by("name")
    return render(request, "dashboard/hospital_list.html", {
        "hospitals": hospitals,
        "hospital_count": hospitals.count(),
        "department_count": Department.objects.count(),
        "doctor_count": Doctor.objects.count(),
    })


@login_required
def add_hospital(request):
    if request.method == "POST":
        form = HospitalForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Hospital added successfully.")
            return redirect("admin_hospital_list")
    else:
        form = HospitalForm()
    return render(request, "dashboard/add_hospital.html", {"form": form, "editing": False})


@login_required
def edit_hospital(request, pk):
    hospital = get_object_or_404(Hospital, pk=pk)
    if request.method == "POST":
        form = HospitalForm(request.POST, instance=hospital)
        if form.is_valid():
            form.save()
            messages.success(request, "Hospital updated successfully.")
            return redirect("admin_hospital_list")
    else:
        form = HospitalForm(instance=hospital)
    return render(request, "dashboard/add_hospital.html", {"form": form, "editing": True})


@login_required
def delete_hospital(request, pk):
    hospital = get_object_or_404(Hospital, pk=pk)
    hospital.delete()
    messages.success(request, "Hospital deleted successfully.")
    return redirect("admin_hospital_list")


# ===== DEPARTMENT CRUD =====

@login_required
def department_list(request):
    departments = Department.objects.select_related("hospital").all().order_by("name")
    return render(request, "dashboard/department_list.html", {
        "departments": departments,
        "department_count": departments.count(),
        "hospital_count": Hospital.objects.count(),
        "doctor_count": Doctor.objects.count(),
    })


@login_required
def add_department(request):
    if request.method == "POST":
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Department added successfully.")
            return redirect("admin_department_list")
    else:
        form = DepartmentForm()
    return render(request, "dashboard/add_department.html", {"form": form, "editing": False})


@login_required
def edit_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, "Department updated successfully.")
            return redirect("admin_department_list")
    else:
        form = DepartmentForm(instance=department)
    return render(request, "dashboard/add_department.html", {"form": form, "editing": True})


@login_required
def delete_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    department.delete()
    messages.success(request, "Department deleted successfully.")
    return redirect("admin_department_list")


# ===== DOCTOR CRUD =====

@login_required
def doctor_list(request):
    doctors = Doctor.objects.select_related("user", "hospital", "department").all().order_by("user__first_name")
    return render(request, "dashboard/doctor_list.html", {
        "doctors": doctors,
        "doctor_count": doctors.count(),
        "available_count": doctors.filter(available=True).count(),
        "unavailable_count": doctors.filter(available=False).count(),
        "specializations": sorted(set(
            s.strip() for s in Doctor.objects.exclude(specialization="").values_list("specialization", flat=True) if s and s.strip()
        )),
    })


@login_required
def add_doctor(request):
    if request.method == "POST":
        user_form = DoctorUserForm(request.POST)
        profile_form = DoctorProfileForm(request.POST, request.FILES)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.role = "DOCTOR"
            password = user_form.cleaned_data.get("password")
            if password:
                user.set_password(password)
            user.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, "Doctor added successfully.")
            return redirect("admin_doctor_list")
    else:
        user_form = DoctorUserForm()
        profile_form = DoctorProfileForm()
    return render(request, "dashboard/add_doctor.html", {
        "user_form": user_form, "profile_form": profile_form, "editing": False
    })


@login_required
def edit_doctor(request, pk):
    doctor = get_object_or_404(Doctor.objects.select_related("user"), pk=pk)
    if request.method == "POST":
        user_form = DoctorUserForm(request.POST, instance=doctor.user)
        profile_form = DoctorProfileForm(request.POST, request.FILES, instance=doctor)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            password = user_form.cleaned_data.get("password")
            if password:
                user.set_password(password)
            user.save()
            profile_form.save()
            messages.success(request, "Doctor updated successfully.")
            return redirect("admin_doctor_list")
    else:
        user_form = DoctorUserForm(instance=doctor.user)
        profile_form = DoctorProfileForm(instance=doctor)
    return render(request, "dashboard/add_doctor.html", {
        "user_form": user_form, "profile_form": profile_form, "editing": True
    })


@login_required
def delete_doctor(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    doctor.user.delete()
    messages.success(request, "Doctor deleted successfully.")
    return redirect("admin_doctor_list")


# ===== PATIENT CRUD =====

@login_required
def patient_list(request):
    from django.db.models import Count
    patients = Patient.objects.select_related("user").all().order_by("user__first_name")
    top_blood_row = (
        patients.values("blood_group")
        .annotate(total=Count("id"))
        .order_by("-total")
        .first()
    )
    top_blood_group = top_blood_row["blood_group"] if top_blood_row else None
    return render(request, "dashboard/patient_list.html", {
        "patients": patients,
        "patient_count": patients.count(),
        "male_count": patients.filter(gender="Male").count(),
        "female_count": patients.filter(gender="Female").count(),
        "top_blood_group": top_blood_group,
    })


@login_required
def add_patient(request):
    if request.method == "POST":
        user_form = PatientUserForm(request.POST)
        profile_form = PatientProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.role = "PATIENT"
            password = user_form.cleaned_data.get("password")
            if password:
                user.set_password(password)
            user.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, "Patient added successfully.")
            return redirect("admin_patient_list")
    else:
        user_form = PatientUserForm()
        profile_form = PatientProfileForm()
    return render(request, "dashboard/add_patient.html", {
        "user_form": user_form, "profile_form": profile_form, "editing": False
    })


@login_required
def edit_patient(request, pk):
    patient = get_object_or_404(Patient.objects.select_related("user"), pk=pk)
    if request.method == "POST":
        user_form = PatientUserForm(request.POST, instance=patient.user)
        profile_form = PatientProfileForm(request.POST, instance=patient)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            password = user_form.cleaned_data.get("password")
            if password:
                user.set_password(password)
            user.save()
            profile_form.save()
            messages.success(request, "Patient updated successfully.")
            return redirect("admin_patient_list")
    else:
        user_form = PatientUserForm(instance=patient.user)
        profile_form = PatientProfileForm(instance=patient)
    return render(request, "dashboard/add_patient.html", {
        "user_form": user_form, "profile_form": profile_form, "editing": True
    })


@login_required
def delete_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    patient.user.delete()
    messages.success(request, "Patient deleted successfully.")
    return redirect("admin_patient_list")


# ===== REPORTS =====

@login_required
def reports(request):
    context = {
        "hospital_count": Hospital.objects.count(),
        "department_count": Department.objects.count(),
        "doctor_count": Doctor.objects.count(),
        "patient_count": Patient.objects.count(),
        "appointment_count": Appointment.objects.count(),
        "pending_count": Appointment.objects.filter(status="Pending").count(),
        "approved_count": Appointment.objects.filter(status="Approved").count(),
        "completed_count": Appointment.objects.filter(status="Completed").count(),
        "cancelled_count": Appointment.objects.filter(status="Cancelled").count(),
    }
    context.update(_appointment_analytics())
    context["recent_appointments"] = Appointment.objects.select_related(
        "patient__user", "doctor__user", "department", "hospital"
    ).order_by("-created_at")[:10]
    return render(request, "dashboard/reports.html", context)
