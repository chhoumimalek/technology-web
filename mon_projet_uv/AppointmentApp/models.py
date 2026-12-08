from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    doctor = models.ForeignKey(
        "AccountApp.Doctor", on_delete=models.CASCADE,
        related_name="appointments", verbose_name="médecin",
    )
    patient = models.ForeignKey(
        "AccountApp.Patient", on_delete=models.CASCADE,
        related_name="appointments", verbose_name="patient",
    )
    appointment_date = models.DateTimeField("date du rendez-vous")
    duration_minutes = models.PositiveIntegerField("durée (minutes)", default=30)
    reason = models.TextField("motif")
    prescription = models.FileField(
        "ordonnance", upload_to="prescriptions/", blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
    )
    status = models.CharField(
        "statut", max_length=10, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("modifié le", auto_now=True)

    class Meta:
        verbose_name = "rendez-vous"
        verbose_name_plural = "rendez-vous"
        ordering = ["appointment_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unique_doctor_appointment_date",
            )
        ]

    def __str__(self):
        if self.appointment_date:
            date = timezone.localtime(self.appointment_date).strftime("%d/%m/%Y %H:%M")
        else:
            date = "?"
        return f"{self.patient} chez {self.doctor} le {date}"

    def clean(self):
        super().clean()
        if self.appointment_date is None:
            return
        # Règle appliquée à la création ou si la date change :
        # un rendez-vous passé reste modifiable (ajout de l'ordonnance).
        date_changed = True
        if self.pk:
            old = type(self).objects.filter(pk=self.pk).values_list(
                "appointment_date", flat=True
            ).first()
            date_changed = old != self.appointment_date
        if date_changed and self.appointment_date <= timezone.now():
            raise ValidationError(
                {"appointment_date": "La date du rendez-vous doit être postérieure à maintenant."}
            )
