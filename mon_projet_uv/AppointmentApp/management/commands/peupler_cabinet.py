from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment

SPECIALTIES = ["Cardiologie", "Dermatologie", "Pédiatrie", "Ophtalmologie", "Médecine générale"]
DOCTORS = [
    ("dr.benali", "Sami", "Ben Ali", "100001", "71234567", ["Cardiologie"]),
    ("dr.trabelsi", "Amira", "Trabelsi", "100002", "71234568", ["Dermatologie"]),
    ("dr.gharbi", "Youssef", "Gharbi", "100003", "71234569", ["Pédiatrie", "Médecine générale"]),
    ("dr.mansour", "Leila", "Mansour", "100004", "71234570", ["Ophtalmologie"]),
    ("dr.jaziri", "Karim", "Jaziri", "100005", "71234571", ["Médecine générale", "Cardiologie"]),
]
PATIENTS = [
    ("p.hammami", "Ines", "Hammami", "09876543", "22111111", date(1990, 4, 12)),
    ("p.sassi", "Mehdi", "Sassi", "09876544", "22111112", date(1985, 9, 3)),
    ("p.khelifi", "Nour", "Khelifi", "09876545", "22111113", date(2015, 1, 27)),
    ("p.bouaziz", "Omar", "Bouaziz", "09876546", "22111114", date(1972, 11, 8)),
    ("p.chaabane", "Salma", "Chaabane", "09876547", "22111115", date(2001, 6, 19)),
]
REASONS = ["Douleurs thoraciques", "Contrôle annuel", "Éruption cutanée", "Fièvre persistante",
           "Baisse de la vue", "Vaccination", "Suivi tension artérielle", "Allergie saisonnière",
           "Certificat médical", "Maux de tête fréquents"]


class Command(BaseCommand):
    help = "Données de test + groupe Secrétaires"

    @transaction.atomic
    def handle(self, *args, **options):
        specs = {n: Specialty.objects.get_or_create(name=n)[0] for n in SPECIALTIES}
        doctors = []
        for username, first, last, lic, phone, sp in DOCTORS:
            d = Doctor.objects.filter(username=username).first()
            if d is None:
                d = Doctor(username=username, first_name=first, last_name=last,
                           email=f"{username}@cabinet.tn", license_number=lic, phone=phone)
                d.set_password("Docteur2026!")
                d.full_clean()
                d.save()
            d.specialties.set([specs[s] for s in sp])
            doctors.append(d)
        patients = []
        for username, first, last, cin, phone, birth in PATIENTS:
            p = Patient.objects.filter(username=username).first()
            if p is None:
                p = Patient(username=username, first_name=first, last_name=last,
                            email=f"{username}@mail.tn", national_id=cin, phone=phone,
                            birth_date=birth)
                p.set_password("Patient2026!")
                p.full_clean()
                p.save()
            patients.append(p)
        if not Appointment.objects.exists():
            base = timezone.localtime().replace(minute=0, second=0, microsecond=0)
            statuses = list(Appointment.Status)
            for i in range(10):
                a = Appointment(doctor=doctors[i % 5], patient=patients[(i * 2) % 5],
                                appointment_date=base + timedelta(days=i // 3, hours=2 + i),
                                reason=REASONS[i], duration_minutes=[30, 45, 20][i % 3],
                                status=statuses[i % 3])
                a.full_clean()
                a.save()
        group, _ = Group.objects.get_or_create(name="Secrétaires")
        group.permissions.set(Permission.objects.filter(codename__in=[
            "view_appointment", "add_appointment", "change_appointment",
            "view_doctor", "view_patient", "view_specialty"]))
        sec, created = get_user_model().objects.get_or_create(
            username="secretaire1", defaults={"is_staff": True, "first_name": "Rim"})
        if created:
            sec.set_password("Secret2026!")
            sec.save()
        sec.groups.add(group)
        self.stdout.write(self.style.SUCCESS("Données créées."))
