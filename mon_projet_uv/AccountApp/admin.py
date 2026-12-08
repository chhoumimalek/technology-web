from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from AppointmentApp.admin import AppointmentInline

from .models import Doctor, Patient, Specialty, User

COMPTE = ("Compte", {"fields": ("username", "first_name", "last_name", "email")})


class ProfilAdmin(admin.ModelAdmin):
    identifier_field = None

    def get_readonly_fields(self, request, obj=None):
        # identifiant métier non modifiable après la création
        return (self.identifier_field,) if obj else ()

    def save_model(self, request, obj, form, change):
        # mot de passe défini ensuite depuis « Utilisateurs »
        if not obj.password:
            obj.set_unusable_password()
        super().save_model(request, obj, form, change)


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Doctor)
class DoctorAdmin(ProfilAdmin):
    identifier_field = "license_number"
    list_display = ("last_name", "first_name", "license_number", "phone")
    list_filter = ("specialties",)
    search_fields = ("license_number", "last_name", "first_name")
    ordering = ("last_name",)
    filter_horizontal = ("specialties",)
    fieldsets = (
        COMPTE,
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )


@admin.register(Patient)
class PatientAdmin(ProfilAdmin):
    identifier_field = "national_id"
    list_display = ("last_name", "first_name", "national_id", "phone", "birth_date")
    search_fields = ("last_name", "first_name", "national_id")
    ordering = ("last_name",)
    inlines = [AppointmentInline]
    fieldsets = (
        COMPTE,
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informations personnelles", {"fields": ("first_name", "last_name", "email")}),
    )
