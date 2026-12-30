from django.urls import reverse
from appointments.models import Appointment


def header_notifications(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {}

    items = []
    count = 0

    if user.role == "ADMIN" or user.is_staff:
        base_qs = Appointment.objects.select_related("patient__user", "doctor__user")
        count = base_qs.filter(status="Pending").count()
        recent = base_qs.order_by("-created_at")[:4]
        for apt in recent:
            items.append({
                "icon": "fa-calendar-check",
                "text": f"{apt.patient.user.get_full_name() or apt.patient.user.username} with Dr. {apt.doctor.user.get_full_name()}",
                "sub": f"{apt.status} · {apt.appointment_date.strftime('%d %b %Y')}",
                "url": reverse("appointment_detail", kwargs={"pk": apt.pk}),
            })
    elif user.role == "DOCTOR":
        base_qs = Appointment.objects.select_related("patient__user").filter(doctor__user=user)
        count = base_qs.filter(status="Pending").count()
        recent = base_qs.order_by("-created_at")[:4]
        for apt in recent:
            items.append({
                "icon": "fa-user-clock",
                "text": f"Appointment from {apt.patient.user.get_full_name() or apt.patient.user.username}",
                "sub": f"{apt.status} · {apt.appointment_date.strftime('%d %b %Y')}",
                "url": reverse("appointment_detail", kwargs={"pk": apt.pk}),
            })
    else:
        base_qs = Appointment.objects.select_related("doctor__user").filter(patient__user=user)
        count = base_qs.filter(status="Pending").count()
        recent = base_qs.order_by("-created_at")[:4]
        for apt in recent:
            items.append({
                "icon": "fa-calendar-day",
                "text": f"Appointment with Dr. {apt.doctor.user.get_full_name()}",
                "sub": f"{apt.status} · {apt.appointment_date.strftime('%d %b %Y')}",
                "url": reverse("appointment_detail", kwargs={"pk": apt.pk}),
            })

    return {
        "nav_notifications": items,
        "nav_notif_count": count,
        "nav_notif_fallback_url": (
            reverse("admin_dashboard") if user.role == "ADMIN"
            else reverse("doctor_appointments") if user.role == "DOCTOR"
            else reverse("my_appointments")
        ),
    }
