from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.db.models import Q
from hospital.models import Doctor
from .forms import AppointmentForm, TimeSlotForm
from .models import Appointment, TimeSlot
from hospital.models import Doctor, Patient
from django.contrib import messages
from django.shortcuts import redirect
from datetime import date

@login_required
@ensure_csrf_cookie
def book_appointment(request, doctor_id):

    doctor = get_object_or_404(
        Doctor,
        id=doctor_id
    )

    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        messages.error(
            request,
            "Only patients can book appointments."
        )
        return redirect("home")

    if request.method == "POST":

        form = AppointmentForm(request.POST)

        if form.is_valid():

            selected_date = form.cleaned_data["appointment_date"]
            selected_time = form.cleaned_data["appointment_time"]
            day_name = selected_date.strftime("%A")

            slot_exists = TimeSlot.objects.filter(
                doctor=doctor,
                day_of_week=day_name,
                start_time__lte=selected_time,
                end_time__gt=selected_time,
                is_available=True
            ).exists()

            already_booked = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=selected_date,
                appointment_time=selected_time,
                status__in=["Pending", "Approved"]
            ).exists()

            if selected_date < date.today():
                messages.error(
                    request,
                    "Appointment date cannot be in the past. Please choose today or a future date."
                )
            elif not slot_exists:
                messages.error(
                    request,
                    f"The doctor is not available at {selected_time} on {day_name}. Please select an available time slot."
                )
            elif already_booked:
                messages.error(
                    request,
                    "This time slot is already booked. Please choose another time."
                )
            else:
                appointment = form.save(commit=False)

                appointment.hospital = doctor.hospital
                appointment.department = doctor.department
                appointment.doctor = doctor
                appointment.patient = patient
                appointment.status = "Pending"

                appointment.save()

                messages.success(
                    request,
                    "Appointment booked successfully."
                )

                return redirect("my_appointments")

    else:

        form = AppointmentForm()

    form.fields["appointment_date"].widget.attrs["min"] = date.today().isoformat()

    day_name = date.today().strftime("%A")
    available_slots = TimeSlot.objects.filter(
        doctor=doctor,
        is_available=True
    ).order_by("day_of_week", "start_time")

    return render(
        request,
        "appointments/book_appointment.html",
        {
            "doctor": doctor,
            "form": form,
            "available_slots": available_slots,
        }
    )
    
@login_required
def my_appointments(request):

    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        messages.error(
            request,
            "Patient profile not found. Please contact support."
        )
        return redirect("patient_dashboard")

    appointments = Appointment.objects.filter(
        patient=patient
    ).order_by("-appointment_date", "-appointment_time")

    context = {
        "appointments": appointments,
        "total_count": appointments.count(),
        "pending_count": appointments.filter(status="Pending").count(),
        "approved_count": appointments.filter(status="Approved").count(),
        "completed_count": appointments.filter(status="Completed").count(),
        "cancelled_count": appointments.filter(status="Cancelled").count(),
    }

    return render(
        request,
        "appointments/my_appointments.html",
        context
    )


@login_required
def doctor_appointments(request):

    doctor = get_object_or_404(
        Doctor,
        user=request.user
    )

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).order_by(
        "appointment_date",
        "appointment_time"
    )

    context = {
        "appointments": appointments,
        "total_count": appointments.count(),
        "pending_count": appointments.filter(status="Pending").count(),
        "approved_count": appointments.filter(status="Approved").count(),
        "completed_count": appointments.filter(status="Completed").count(),
        "cancelled_count": appointments.filter(status="Cancelled").count(),
    }

    return render(
        request,
        "appointments/doctor_appointments.html",
        context
    )
    
    
@login_required
def update_appointment_status(request, appointment_id, status):

    doctor = get_object_or_404(
        Doctor,
        user=request.user
    )

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=doctor
    )

    if status in [
        "Approved",
        "Cancelled",
        "Completed"
    ]:

        appointment.status = status

        appointment.save()

        messages.success(
            request,
            f"Appointment marked as {status.lower()}."
        )

    return redirect("doctor_appointments")

@login_required
def doctor_patients(request):

    doctor = get_object_or_404(
        Doctor,
        user=request.user
    )

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).select_related(
        "patient",
        "patient__user"
    ).order_by("-appointment_date")

    return render(
        request,
        "appointments/doctor_patients.html",
        {
            "appointments": appointments,
            "patients_count": appointments.values("patient").distinct().count(),
            "pending_count": Appointment.objects.filter(doctor=doctor, status="Pending").count(),
        }
    )


@login_required
@ensure_csrf_cookie
def manage_time_slots(request):

    doctor = get_object_or_404(
        Doctor,
        user=request.user
    )

    if request.method == "POST":

        form = TimeSlotForm(request.POST)

        if form.is_valid():

            duplicate = TimeSlot.objects.filter(
                doctor=doctor,
                day_of_week=form.cleaned_data["day_of_week"],
                start_time=form.cleaned_data["start_time"],
                end_time=form.cleaned_data["end_time"],
            ).exists()

            if duplicate:
                messages.error(
                    request,
                    "An identical time slot already exists for this day and time."
                )
            else:
                time_slot = form.save(commit=False)
                time_slot.doctor = doctor
                time_slot.save()

                messages.success(
                    request,
                    "Time slot added successfully."
                )

                return redirect("manage_time_slots")

    else:

        form = TimeSlotForm()

    day_order = {day: index for index, (day, _label) in enumerate(TimeSlot.DAYS_OF_WEEK)}
    time_slots = sorted(
        TimeSlot.objects.filter(doctor=doctor),
        key=lambda slot: (day_order.get(slot.day_of_week, 99), slot.start_time),
    )
    total_slots = TimeSlot.objects.filter(doctor=doctor)
    available_slots_count = total_slots.filter(is_available=True).count()

    return render(
        request,
        "appointments/manage_time_slots.html",
        {
            "form": form,
            "time_slots": time_slots,
            "total_slots_count": total_slots.count(),
            "available_slots_count": available_slots_count,
            "unavailable_slots_count": total_slots.count() - available_slots_count,
            "pending_count": Appointment.objects.filter(doctor=doctor, status="Pending").count(),
        }
    )


@login_required
def delete_time_slot(request, slot_id):

    doctor = get_object_or_404(
        Doctor,
        user=request.user
    )

    time_slot = get_object_or_404(
        TimeSlot,
        id=slot_id,
        doctor=doctor
    )

    time_slot.delete()

    messages.success(
        request,
        "Time slot deleted successfully."
    )

    return redirect("manage_time_slots")


@login_required
def appointment_detail(request, pk):
    base_qs = Appointment.objects.select_related(
        "doctor__user", "patient__user", "hospital", "department"
    )

    if request.user.role == "ADMIN" or request.user.is_staff:
        appointment = get_object_or_404(base_qs, pk=pk)
    else:
        appointment = get_object_or_404(
            base_qs.filter(Q(patient__user=request.user) | Q(doctor__user=request.user)),
            pk=pk
        )

    return render(
        request,
        "appointments/appointment_detail.html",
        {
            "appointment": appointment,
            "pending_count": Appointment.objects.filter(doctor__user=request.user, status="Pending").count(),
        }
    )


@login_required
@require_POST
def cancel_appointment(request, pk):
    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        patient__user=request.user
    )

    if appointment.status in ["Pending", "Approved"]:
        appointment.status = "Cancelled"
        appointment.save(update_fields=["status"])
        messages.success(request, "Your appointment has been cancelled.")
    else:
        messages.warning(
            request,
            f"This appointment cannot be cancelled because it is already {appointment.status.lower()}."
        )

    return redirect("my_appointments")