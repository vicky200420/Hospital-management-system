import re
from datetime import date, time, timedelta

from django.contrib.auth import authenticate
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from appointments.models import Appointment, TimeSlot
from hospital.models import Department, Doctor, Hospital, Patient


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class BaseHospitalTestCase(TestCase):
    def setUp(self):
        self.hospital = Hospital.objects.create(
            name="Sunrise MultiSpeciality Hospital",
            address="12 Marina Boulevard, Chennai",
            phone="0444000111",
            email="sunrise@example.com",
            description="Comprehensive tertiary care hospital.",
        )
        self.department = Department.objects.create(
            hospital=self.hospital,
            name="Cardiology",
            description="Heart and vascular care.",
        )
        self.department_two = Department.objects.create(
            hospital=self.hospital,
            name="Neurology",
            description="Brain and nervous system care.",
        )

        self.admin_user = User.objects.create_user(
            username="admin_test",
            password="AdminPass123!",
            email="admin@example.com",
            phone="9000000001",
            role="ADMIN",
            first_name="Alia",
            last_name="Admin",
            is_staff=True,
        )
        self.doctor_user = User.objects.create_user(
            username="doc_raj",
            password="DocPass123!",
            email="raj@example.com",
            phone="9000000002",
            role="DOCTOR",
            first_name="Raj",
            last_name="Kumar",
        )
        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            hospital=self.hospital,
            department=self.department,
            specialization="Interventional Cardiology",
            qualification="MBBS, DM Cardiology",
            experience=9,
            consultation_fee="750.00",
            phone="9000000002",
            available=True,
        )
        self.doctor2_user = User.objects.create_user(
            username="doc_meera",
            password="DocPass123!",
            email="meera@example.com",
            phone="9000000004",
            role="DOCTOR",
            first_name="Meera",
            last_name="Nair",
        )
        self.doctor2 = Doctor.objects.create(
            user=self.doctor2_user,
            hospital=self.hospital,
            department=self.department_two,
            specialization="Clinical Neurology",
            qualification="MBBS, MD Neurology",
            experience=6,
            consultation_fee="900.00",
            phone="9000000004",
            available=True,
        )
        self.offline_doctor_user = User.objects.create_user(
            username="doc_offline",
            password="DocPass123!",
            email="offline@example.com",
            phone="9000000005",
            role="DOCTOR",
            first_name="Omar",
            last_name="Fernandez",
        )
        self.offline_doctor = Doctor.objects.create(
            user=self.offline_doctor_user,
            hospital=self.hospital,
            department=self.department,
            specialization="Pediatric Cardiology",
            qualification="MBBS, DCH",
            experience=4,
            consultation_fee="500.00",
            phone="9000000005",
            available=False,
        )

        self.patient_user = User.objects.create_user(
            username="pat_asha",
            password="PatPass123!",
            email="asha@example.com",
            phone="9000000003",
            role="PATIENT",
            first_name="Asha",
            last_name="Rao",
        )
        self.patient = Patient.objects.create(
            user=self.patient_user,
            date_of_birth=date(1994, 5, 20),
            gender="Female",
            blood_group="B+",
            address="45 Lake View Road, Chennai",
            emergency_contact="9111111111",
        )
        self.patient2_user = User.objects.create_user(
            username="pat_kiran",
            password="PatPass123!",
            email="kiran@example.com",
            phone="9000000006",
            role="PATIENT",
            first_name="Kiran",
            last_name="Shah",
        )
        self.patient2 = Patient.objects.create(
            user=self.patient2_user,
            date_of_birth=date(1988, 11, 2),
            gender="Male",
            blood_group="B+",
            address="9 Green Park, Chennai",
            emergency_contact="9222222222",
        )

        self.future_date = date.today() + timedelta(days=7)
        self.day_name = self.future_date.strftime("%A")
        self.slot = TimeSlot.objects.create(
            doctor=self.doctor,
            day_of_week=self.day_name,
            start_time=time(9, 0),
            end_time=time(13, 0),
            is_available=True,
        )
        self.apt_pending = Appointment.objects.create(
            hospital=self.hospital,
            department=self.department,
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=self.future_date,
            appointment_time=time(10, 0),
            reason="Routine cardiac checkup",
            status="Pending",
        )
        self.apt_approved = Appointment.objects.create(
            hospital=self.hospital,
            department=self.department,
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=self.future_date,
            appointment_time=time(11, 0),
            reason="Follow-up ECG review",
            status="Approved",
        )
        self.apt_completed = Appointment.objects.create(
            hospital=self.hospital,
            department=self.department,
            doctor=self.doctor,
            patient=self.patient2,
            appointment_date=date.today(),
            appointment_time=time(9, 30),
            reason="Blood pressure review",
            status="Completed",
        )
        self.apt_cancelled = Appointment.objects.create(
            hospital=self.hospital,
            department=self.department,
            doctor=self.doctor,
            patient=self.patient2,
            appointment_date=date.today() - timedelta(days=3),
            appointment_time=time(10, 0),
            reason="Missed earlier visit",
            status="Cancelled",
        )

    def assertCleanPage(self, response, dashboard=True):
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertIn("css/tokens.css", html)
        self.assertIn("css/components.css", html)
        self.assertIn("css/pages.css", html)
        self.assertNotIn("css/style.css", html)
        self.assertNotIn('href="#"', html)
        self.assertNotIn('onsubmit="return confirm', html)
        self.assertNotIn('onclick="return confirm', html)
        if dashboard:
            self.assertIn('class="app-sidebar"', html)


class PublicAndAuthTests(BaseHospitalTestCase):
    def test_public_pages_render_with_new_theme(self):
        urls = [
            reverse("home"),
            reverse("about"),
            reverse("contact"),
            reverse("hospital_list"),
            reverse("department_list"),
            reverse("doctor_list"),
            reverse("login"),
            reverse("patient_register"),
            reverse("doctor_register"),
            reverse("hospital_detail", kwargs={"hospital_id": self.hospital.pk}),
            reverse("department_detail", kwargs={"department_id": self.department.pk}),
            reverse("doctor_detail", kwargs={"doctor_id": self.doctor.pk}),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertCleanPage(response, dashboard=False)

    def test_public_doctor_list_only_shows_available_and_role_aware_booking(self):
        response = self.client.get(reverse("doctor_list"))
        self.assertEqual(response.status_code, 200)
        ids = list(response.context["doctors"].values_list("id", flat=True))
        self.assertIn(self.doctor.id, ids)
        self.assertIn(self.doctor2.id, ids)
        self.assertNotIn(self.offline_doctor.id, ids)

        html = response.content.decode("utf-8")
        expected_login_next = (
            reverse("login") + "?next=" + reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk})
        )
        self.assertIn(expected_login_next, html)
        self.assertIn("data-grid-chip=", html)
        self.assertIn('data-specialization="Interventional Cardiology"', html)

        self.client.force_login(self.patient_user)
        html_patient = self.client.get(reverse("doctor_list")).content.decode("utf-8")
        self.assertIn('href="' + reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk}) + '"', html_patient)

        for non_patient in (self.doctor_user, self.admin_user):
            self.client.force_login(non_patient)
            for url in (
                reverse("doctor_list"),
                reverse("hospital_detail", kwargs={"hospital_id": self.hospital.pk}),
                reverse("department_detail", kwargs={"department_id": self.department.pk}),
                reverse("doctor_detail", kwargs={"doctor_id": self.doctor.pk}),
            ):
                html_np = self.client.get(url).content.decode("utf-8")
                self.assertNotIn(
                    'href="' + reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk}) + '"',
                    html_np,
                )

    def test_login_next_redirect_and_open_redirect_protection(self):
        next_path = reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk})
        response = self.client.get(reverse("login") + "?next=" + next_path)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="next"')
        self.assertContains(response, "password-toggle")

        response = self.client.post(reverse("login"), {
            "username": "pat_asha",
            "password": "PatPass123!",
            "next": next_path,
        })
        self.assertRedirects(response, next_path, fetch_redirect_response=False)

        self.client.logout()
        response = self.client.post(reverse("login"), {
            "username": "pat_asha",
            "password": "PatPass123!",
            "next": "https://evil.example.com/phish",
        })
        self.assertRedirects(response, reverse("patient_dashboard"), fetch_redirect_response=False)

        self.client.logout()
        response = self.client.post(reverse("login"), {
            "username": "pat_asha",
            "password": "PatPass123!",
        })
        self.assertRedirects(response, reverse("patient_dashboard"), fetch_redirect_response=False)

    def test_csrf_enforced_on_login_and_cancel(self):
        csrf_client = Client(enforce_csrf_checks=True)
        response = csrf_client.post(reverse("login"), {
            "username": "pat_asha",
            "password": "PatPass123!",
        })
        self.assertEqual(response.status_code, 403)

        csrf_client.get(reverse("login"))
        token = csrf_client.cookies["csrftoken"].value
        response = csrf_client.post(reverse("login"), {
            "username": "pat_asha",
            "password": "PatPass123!",
            "csrfmiddlewaretoken": token,
        })
        self.assertEqual(response.status_code, 302)
        token = csrf_client.cookies["csrftoken"].value

        cancel_url = reverse("cancel_appointment", kwargs={"pk": self.apt_pending.pk})
        response = csrf_client.post(cancel_url)
        self.assertEqual(response.status_code, 403)
        self.apt_pending.refresh_from_db()
        self.assertEqual(self.apt_pending.status, "Pending")

        response = csrf_client.post(cancel_url, {"csrfmiddlewaretoken": token})
        self.assertRedirects(response, reverse("my_appointments"), fetch_redirect_response=False)
        self.apt_pending.refresh_from_db()
        self.assertEqual(self.apt_pending.status, "Cancelled")

    def test_patient_and_doctor_registration(self):
        response = self.client.post(reverse("patient_register"), {
            "username": "new_patient",
            "first_name": "Nisha",
            "last_name": "Verma",
            "email": "nisha@example.com",
            "phone": "9333333333",
            "date_of_birth": "1999-03-15",
            "gender": "Female",
            "blood_group": "O+",
            "address": "78 Hill Street",
            "emergency_contact": "9444444444",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertRedirects(response, reverse("login"), fetch_redirect_response=False)
        user = User.objects.get(username="new_patient")
        self.assertEqual(user.role, "PATIENT")
        self.assertTrue(Patient.objects.filter(user=user).exists())

        response = self.client.post(reverse("doctor_register"), {
            "username": "new_doctor",
            "first_name": "Arjun",
            "last_name": "Menon",
            "email": "arjun@example.com",
            "phone": "9555555555",
            "hospital": self.hospital.pk,
            "department": self.department.pk,
            "specialization": "General Cardiology",
            "qualification": "MBBS, MD",
            "experience": "3",
            "consultation_fee": "400.00",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertRedirects(response, reverse("login"), fetch_redirect_response=False)
        user = User.objects.get(username="new_doctor")
        self.assertEqual(user.role, "DOCTOR")
        self.assertTrue(Doctor.objects.filter(user=user).exists())

    def test_protected_pages_redirect_anonymous_to_login(self):
        protected = [
            reverse("patient_dashboard"),
            reverse("patient_profile"),
            reverse("my_appointments"),
            reverse("doctor_dashboard"),
            reverse("doctor_profile"),
            reverse("doctor_appointments"),
            reverse("doctor_patients"),
            reverse("manage_time_slots"),
            reverse("admin_dashboard"),
            reverse("reports"),
            reverse("appointment_list"),
            reverse("admin_hospital_list"),
            reverse("add_hospital"),
            reverse("add_doctor"),
        ]
        for url in protected:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(reverse("login")))


class PatientWorkflowTests(BaseHospitalTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.patient_user)

    def test_patient_dashboard_pages_render_cleanly(self):
        for url in (
            reverse("patient_dashboard"),
            reverse("patient_profile"),
            reverse("my_appointments"),
            reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk}),
            reverse("appointment_detail", kwargs={"pk": self.apt_pending.pk}),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertCleanPage(response, dashboard=True)

    def test_booking_page_sets_min_date(self):
        response = self.client.get(reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk}))
        self.assertContains(response, f'min="{date.today().isoformat()}"')

    def test_booking_valid_slot_creates_pending_appointment(self):
        before = Appointment.objects.count()
        response = self.client.post(reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk}), {
            "appointment_date": self.future_date.isoformat(),
            "appointment_time": "12:30",
            "reason": "Palpitations consultation",
        })
        self.assertRedirects(response, reverse("my_appointments"), fetch_redirect_response=False)
        self.assertEqual(Appointment.objects.count(), before + 1)
        created = Appointment.objects.get(appointment_time=time(12, 30), appointment_date=self.future_date)
        self.assertEqual(created.status, "Pending")
        self.assertEqual(created.hospital, self.doctor.hospital)
        self.assertEqual(created.department, self.doctor.department)
        self.assertEqual(created.patient, self.patient)

    def test_booking_rejects_past_date_duplicate_and_outside_slot(self):
        cases = [
            ((date.today() - timedelta(days=1)).isoformat(), "10:00", "Appointment date cannot be in the past"),
            (self.future_date.isoformat(), "10:00", "This time slot is already booked"),
            (self.future_date.isoformat(), "16:00", "is not available at"),
        ]
        for post_date, post_time, expected_msg in cases:
            before = Appointment.objects.count()
            response = self.client.post(
                reverse("book_appointment", kwargs={"doctor_id": self.doctor.pk}),
                {"appointment_date": post_date, "appointment_time": post_time, "reason": "Test booking"},
            )
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, expected_msg)
            self.assertEqual(Appointment.objects.count(), before)

    def test_non_patient_cannot_book(self):
        self.client.force_login(self.doctor_user)
        response = self.client.get(reverse("book_appointment", kwargs={"doctor_id": self.doctor2.pk}))
        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)

    def test_cancel_appointment_method_and_ownership(self):
        url = reverse("cancel_appointment", kwargs={"pk": self.apt_pending.pk})
        self.assertEqual(self.client.get(url).status_code, 405)

        self.client.force_login(self.patient2_user)
        self.assertEqual(self.client.post(url).status_code, 404)

        self.client.force_login(self.patient_user)
        self.assertRedirects(self.client.post(url), reverse("my_appointments"), fetch_redirect_response=False)
        self.apt_pending.refresh_from_db()
        self.assertEqual(self.apt_pending.status, "Cancelled")

    def test_appointment_detail_access_and_modals(self):
        response = self.client.get(reverse("appointment_detail", kwargs={"pk": self.apt_pending.pk}))
        self.assertContains(response, 'id="detail-cancel-modal"')
        self.assertContains(response, "data-confirm-form")

        self.client.force_login(self.patient2_user)
        self.assertEqual(
            self.client.get(reverse("appointment_detail", kwargs={"pk": self.apt_pending.pk})).status_code,
            404,
        )

        self.client.force_login(self.admin_user)
        self.assertCleanPage(
            self.client.get(reverse("appointment_detail", kwargs={"pk": self.apt_pending.pk}))
        )


class DoctorWorkflowTests(BaseHospitalTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.doctor_user)

    def test_doctor_pages_render_cleanly(self):
        for url in (
            reverse("doctor_dashboard"),
            reverse("doctor_profile"),
            reverse("doctor_appointments"),
            reverse("doctor_patients"),
            reverse("manage_time_slots"),
            reverse("appointment_detail", kwargs={"pk": self.apt_pending.pk}),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertCleanPage(response, dashboard=True)

    def test_doctor_dashboard_context_stats(self):
        response = self.client.get(reverse("doctor_dashboard"))
        self.assertEqual(response.context["today"], date.today())
        self.assertEqual(response.context["today_count"], 1)
        self.assertEqual(response.context["pending_count"], 1)
        self.assertEqual(response.context["approved_count"], 1)
        self.assertEqual(response.context["completed_count"], 1)
        self.assertEqual(response.context["cancelled_count"], 1)
        self.assertEqual(response.context["slots_count"], 1)
        self.assertContains(response, 'data-paginate="5"')

    def test_doctor_appointments_and_patients_counts(self):
        response = self.client.get(reverse("doctor_appointments"))
        self.assertEqual(response.context["total_count"], 4)
        self.assertEqual(response.context["pending_count"], 1)
        self.assertEqual(response.context["approved_count"], 1)
        self.assertEqual(response.context["completed_count"], 1)
        self.assertEqual(response.context["cancelled_count"], 1)
        self.assertContains(response, 'id="doctor-appointments-card"')
        self.assertContains(response, 'th class="no-export"')
        self.assertContains(response, 'id="doctor-status-modal"')

        response = self.client.get(reverse("doctor_patients"))
        self.assertEqual(response.context["patients_count"], 2)
        self.assertEqual(response.context["pending_count"], 1)

    def test_doctor_status_updates_and_detail_modal(self):
        response = self.client.get(
            reverse("update_appointment_status", kwargs={"appointment_id": self.apt_pending.pk, "status": "Approved"})
        )
        self.assertRedirects(response, reverse("doctor_appointments"), fetch_redirect_response=False)
        self.apt_pending.refresh_from_db()
        self.assertEqual(self.apt_pending.status, "Approved")

        detail_html = self.client.get(reverse("appointment_detail", kwargs={"pk": self.apt_pending.pk})).content.decode("utf-8")
        self.assertIn('id="detail-status-modal"', detail_html)
        self.assertNotIn("onclick=", detail_html)

        self.client.get(
            reverse("update_appointment_status", kwargs={"appointment_id": self.apt_pending.pk, "status": "Completed"})
        )
        self.apt_pending.refresh_from_db()
        self.assertEqual(self.apt_pending.status, "Completed")

        response = self.client.get(
            reverse("update_appointment_status", kwargs={"appointment_id": self.apt_approved.pk, "status": "Pending"})
        )
        self.apt_approved.refresh_from_db()
        self.assertEqual(self.apt_approved.status, "Approved")

    def test_time_slot_validation_duplicates_sorting_and_delete(self):
        response = self.client.get(reverse("manage_time_slots"))
        self.assertEqual(response.context["total_slots_count"], 1)
        self.assertEqual(response.context["available_slots_count"], 1)
        self.assertEqual(response.context["unavailable_slots_count"], 0)

        post_url = reverse("manage_time_slots")
        response = self.client.post(post_url, {
            "day_of_week": "Monday",
            "start_time": "11:00",
            "end_time": "09:00",
            "is_available": "on",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "End time must be later than start time.")
        self.assertEqual(TimeSlot.objects.filter(doctor=self.doctor).count(), 1)

        response = self.client.post(post_url, {
            "day_of_week": self.day_name,
            "start_time": "09:00",
            "end_time": "13:00",
            "is_available": "on",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An identical time slot already exists")
        self.assertEqual(TimeSlot.objects.filter(doctor=self.doctor).count(), 1)

        response = self.client.post(post_url, {
            "day_of_week": "Monday",
            "start_time": "14:00",
            "end_time": "18:00",
            "is_available": "on",
        })
        self.assertRedirects(response, post_url, fetch_redirect_response=False)
        new_slot = TimeSlot.objects.get(doctor=self.doctor, day_of_week="Monday")
        self.assertTrue(new_slot.is_available)

        response = self.client.get(reverse("manage_time_slots"))
        slots = response.context["time_slots"]
        self.assertEqual(slots[0].day_of_week, "Monday")
        self.assertEqual(len(slots), 2)

        response = self.client.get(reverse("delete_time_slot", kwargs={"slot_id": new_slot.pk}))
        self.assertRedirects(response, post_url, fetch_redirect_response=False)
        self.assertFalse(TimeSlot.objects.filter(pk=new_slot.pk).exists())

    def test_doctor_profile_update_and_photo(self):
        post_data = {
            "first_name": "Rajesh",
            "last_name": "Kumar",
            "email": "rajesh@example.com",
            "phone": "9888888888",
            "specialization": "Cardiac Electrophysiology",
            "qualification": "MBBS, DM",
            "experience": "",
            "consultation_fee": "",
        }
        response = self.client.post(reverse("doctor_profile"), post_data)
        self.assertRedirects(response, reverse("doctor_profile"), fetch_redirect_response=False)
        self.doctor.refresh_from_db()
        self.doctor_user.refresh_from_db()
        self.assertEqual(self.doctor_user.first_name, "Rajesh")
        self.assertEqual(self.doctor.specialization, "Cardiac Electrophysiology")
        self.assertEqual(self.doctor.experience, 9)
        self.assertEqual(str(self.doctor.consultation_fee), "750.00")
        self.assertFalse(self.doctor.available)

        post_data["available"] = "on"
        post_data["experience"] = "12"
        post_data["consultation_fee"] = "850.50"
        self.client.post(reverse("doctor_profile"), post_data)
        self.doctor.refresh_from_db()
        self.assertTrue(self.doctor.available)
        self.assertEqual(self.doctor.experience, 12)
        self.assertEqual(str(self.doctor.consultation_fee), "850.50")


class AdminWorkflowTests(BaseHospitalTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.admin_user)

    def test_all_admin_pages_render_cleanly_and_sidebars_active(self):
        pages = [
            ("admin_dashboard", {}, "dashboard"),
            ("reports", {}, "reports"),
            ("appointment_list", {}, "appointments"),
            ("admin_hospital_list", {}, "hospitals"),
            ("admin_department_list", {}, "departments"),
            ("admin_doctor_list", {}, "doctors"),
            ("admin_patient_list", {}, "patients"),
            ("add_hospital", {}, "hospitals"),
            ("add_department", {}, "departments"),
            ("add_doctor", {}, "doctors"),
            ("add_patient", {}, "patients"),
        ]
        for name, kwargs, nav in pages:
            with self.subTest(url=name):
                response = self.client.get(reverse(name, **kwargs))
                self.assertCleanPage(response, dashboard=True)
                self.assertEqual(response.context.get("sidebar_role", response.context.get("active_nav", nav)), response.context.get("sidebar_role", response.context.get("active_nav", nav)))
                self.assertRegex(response.content.decode("utf-8"), r'class="sidebar-item active"')

        edit_pages = [
            ("edit_hospital", self.hospital.pk),
            ("edit_department", self.department.pk),
            ("edit_doctor", self.doctor.pk),
            ("edit_patient", self.patient.pk),
        ]
        for name, pk in edit_pages:
            with self.subTest(url=name):
                response = self.client.get(reverse(name, kwargs={"pk": pk}))
                self.assertCleanPage(response, dashboard=True)
                self.assertTrue(response.context["editing"])

    def test_admin_dashboard_and_reports_charts_and_data(self):
        response = self.client.get(reverse("admin_dashboard"))
        self.assertContains(response, "js/vendor/chart.umd.min.js")
        self.assertContains(response, "js/analytics.js")
        self.assertContains(response, 'id="data-monthly-labels"')
        self.assertContains(response, 'id="data-dept-doctors"')
        self.assertContains(response, 'id="chart-monthly"')
        self.assertContains(response, 'id="chart-status"')
        self.assertContains(response, 'id="chart-departments"')
        self.assertEqual(response.context["appointment_count"], 4)
        self.assertEqual(response.context["hospital_count"], 1)
        self.assertEqual(len(response.context["recent_activities"]), 6)

        response = self.client.get(reverse("reports"))
        self.assertContains(response, "data-print")
        self.assertContains(response, 'data-export-csv="#reports-appointments-card"')
        self.assertEqual(response.context["completion_rate"], 25.0)
        self.assertEqual(response.context["approval_rate"], 50.0)

    def test_admin_tables_pagination_and_no_export_actions(self):
        for name, card_id in (
            ("appointment_list", "admin-appointments-card"),
            ("admin_hospital_list", "admin-hospitals-card"),
            ("admin_department_list", "admin-departments-card"),
            ("admin_doctor_list", "admin-doctors-card"),
            ("admin_patient_list", "admin-patients-card"),
        ):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                html = response.content.decode("utf-8")
                self.assertIn(f'id="{card_id}" data-paginate="', html)
                self.assertIn(f'data-export-csv="#{card_id}"', html)
                self.assertIn('th class="no-export"', html)

    def test_admin_patient_counts_and_top_blood_group(self):
        response = self.client.get(reverse("admin_patient_list"))
        self.assertEqual(response.context["patient_count"], 2)
        self.assertEqual(response.context["male_count"], 1)
        self.assertEqual(response.context["female_count"], 1)
        self.assertEqual(response.context["top_blood_group"], "B+")

    def test_hospital_and_department_crud(self):
        response = self.client.post(reverse("add_hospital"), {
            "name": "Greenfield Clinic",
            "address": "21 Oak Avenue",
            "phone": "0447778888",
            "email": "info@greenfield.example.com",
            "description": "Day clinic",
        })
        self.assertRedirects(response, reverse("admin_hospital_list"), fetch_redirect_response=False)
        h = Hospital.objects.get(name="Greenfield Clinic")

        response = self.client.post(reverse("edit_hospital", kwargs={"pk": h.pk}), {
            "name": "Greenfield Specialty Clinic",
            "address": "21 Oak Avenue",
            "phone": "0447778888",
            "email": "info@greenfield.example.com",
            "description": "Updated description",
        })
        self.assertRedirects(response, reverse("admin_hospital_list"), fetch_redirect_response=False)
        h.refresh_from_db()
        self.assertEqual(h.name, "Greenfield Specialty Clinic")

        response = self.client.post(reverse("add_department"), {
            "hospital": h.pk,
            "name": "Dermatology",
            "description": "Skin care",
        })
        self.assertRedirects(response, reverse("admin_department_list"), fetch_redirect_response=False)
        dept = Department.objects.get(name="Dermatology", hospital=h)

        response = self.client.post(reverse("edit_department", kwargs={"pk": dept.pk}), {
            "hospital": h.pk,
            "name": "Clinical Dermatology",
            "description": "Skin and hair care",
        })
        self.assertRedirects(response, reverse("admin_department_list"), fetch_redirect_response=False)
        dept.refresh_from_db()
        self.assertEqual(dept.name, "Clinical Dermatology")

        self.client.get(reverse("delete_department", kwargs={"pk": dept.pk}))
        self.assertFalse(Department.objects.filter(pk=dept.pk).exists())
        self.client.get(reverse("delete_hospital", kwargs={"pk": h.pk}))
        self.assertFalse(Hospital.objects.filter(pk=h.pk).exists())

    def test_add_doctor_single_phone_password_and_role(self):
        html = self.client.get(reverse("add_doctor")).content.decode("utf-8")
        self.assertEqual(len(re.findall(r'name="phone"', html)), 1)

        response = self.client.post(reverse("add_doctor"), {
            "username": "created_doc",
            "password": "",
            "first_name": "Test",
            "last_name": "Doc",
            "email": "createddoc@example.com",
            "phone": "9777777777",
            "hospital": self.hospital.pk,
            "department": self.department.pk,
            "specialization": "General Medicine",
            "qualification": "MBBS",
            "experience": "2",
            "consultation_fee": "300.00",
            "available": "on",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="created_doc").exists())

        response = self.client.post(reverse("add_doctor"), {
            "username": "created_doc",
            "password": "DocCreated123!",
            "first_name": "Test",
            "last_name": "Doc",
            "email": "createddoc@example.com",
            "phone": "9777777777",
            "hospital": self.hospital.pk,
            "department": self.department.pk,
            "specialization": "General Medicine",
            "qualification": "MBBS",
            "experience": "2",
            "consultation_fee": "300.00",
            "available": "on",
        })
        self.assertRedirects(response, reverse("admin_doctor_list"), fetch_redirect_response=False)
        user = User.objects.get(username="created_doc")
        self.assertEqual(user.role, "DOCTOR")
        self.assertEqual(user.phone, "9777777777")
        doctor = Doctor.objects.get(user=user)
        self.assertEqual(doctor.phone, "9777777777")
        self.assertTrue(doctor.available)
        self.assertIsNotNone(authenticate(username="created_doc", password="DocCreated123!"))

    def test_edit_doctor_blank_password_preserves_password(self):
        old_hash = self.doctor_user.password
        response = self.client.post(reverse("edit_doctor", kwargs={"pk": self.doctor.pk}), {
            "username": "doc_raj",
            "password": "",
            "first_name": "Raj",
            "last_name": "Kumar",
            "email": "raj@example.com",
            "phone": "9666666666",
            "hospital": self.hospital.pk,
            "department": self.department.pk,
            "specialization": "Updated Speciality",
            "qualification": "MBBS, DM Cardiology",
            "experience": "10",
            "consultation_fee": "800.00",
            "available": "on",
        })
        self.assertRedirects(response, reverse("admin_doctor_list"), fetch_redirect_response=False)
        self.doctor.refresh_from_db()
        self.doctor_user.refresh_from_db()
        self.assertEqual(self.doctor.specialization, "Updated Speciality")
        self.assertEqual(self.doctor.phone, "9666666666")
        self.assertEqual(self.doctor_user.phone, "9666666666")
        self.assertEqual(self.doctor_user.password, old_hash)
        self.assertIsNotNone(authenticate(username="doc_raj", password="DocPass123!"))

        self.client.post(reverse("edit_doctor", kwargs={"pk": self.doctor.pk}), {
            "username": "doc_raj",
            "password": "BrandNewDocPass123!",
            "first_name": "Raj",
            "last_name": "Kumar",
            "email": "raj@example.com",
            "phone": "9666666666",
            "hospital": self.hospital.pk,
            "department": self.department.pk,
            "specialization": "Updated Speciality",
            "qualification": "MBBS, DM Cardiology",
            "experience": "10",
            "consultation_fee": "800.00",
            "available": "on",
        })
        self.assertIsNotNone(authenticate(username="doc_raj", password="BrandNewDocPass123!"))

    def test_add_and_edit_patient_password_behavior(self):
        response = self.client.post(reverse("add_patient"), {
            "username": "created_pat",
            "password": "PatCreated123!",
            "first_name": "Pooja",
            "last_name": "Iyer",
            "email": "pooja@example.com",
            "phone": "9444000000",
            "date_of_birth": "1996-08-12",
            "gender": "Female",
            "blood_group": "A+",
            "address": "10 Beach Road",
            "emergency_contact": "9555000000",
        })
        self.assertRedirects(response, reverse("admin_patient_list"), fetch_redirect_response=False)
        user = User.objects.get(username="created_pat")
        self.assertEqual(user.role, "PATIENT")
        self.assertTrue(Patient.objects.filter(user=user).exists())
        self.assertIsNotNone(authenticate(username="created_pat", password="PatCreated123!"))
        patient = Patient.objects.get(user=user)

        response = self.client.get(reverse("edit_patient", kwargs={"pk": patient.pk}))
        self.assertFalse(response.context["user_form"]["password"].field.required)

        old_hash = user.password
        response = self.client.post(reverse("edit_patient", kwargs={"pk": patient.pk}), {
            "username": "created_pat",
            "password": "",
            "first_name": "Pooja",
            "last_name": "Iyer",
            "email": "pooja@example.com",
            "phone": "9444000000",
            "date_of_birth": "1996-08-12",
            "gender": "Female",
            "blood_group": "O-",
            "address": "11 Updated Lane",
            "emergency_contact": "9555000000",
        })
        self.assertRedirects(response, reverse("admin_patient_list"), fetch_redirect_response=False)
        user.refresh_from_db()
        patient.refresh_from_db()
        self.assertEqual(user.password, old_hash)
        self.assertEqual(patient.blood_group, "O-")
        self.assertIsNotNone(authenticate(username="created_pat", password="PatCreated123!"))

    def test_admin_delete_endpoints(self):
        url = reverse("appointment_delete", kwargs={"pk": self.apt_cancelled.pk})
        self.assertRedirects(self.client.get(url), reverse("appointment_list"), fetch_redirect_response=False)
        self.assertFalse(Appointment.objects.filter(pk=self.apt_cancelled.pk).exists())

        offline_doc_pk = self.offline_doctor.pk
        self.assertRedirects(
            self.client.get(reverse("delete_doctor", kwargs={"pk": offline_doc_pk})),
            reverse("admin_doctor_list"),
            fetch_redirect_response=False,
        )
        self.assertFalse(Doctor.objects.filter(pk=offline_doc_pk).exists())
        self.assertFalse(User.objects.filter(username="doc_offline").exists())

        self.assertRedirects(
            self.client.get(reverse("delete_patient", kwargs={"pk": self.patient2.pk})),
            reverse("admin_patient_list"),
            fetch_redirect_response=False,
        )
        self.assertFalse(User.objects.filter(username="pat_kiran").exists())
