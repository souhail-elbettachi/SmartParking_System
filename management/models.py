import math

from django.db import models
from django.utils import timezone


class Zone(models.Model):
    name = models.CharField(max_length=50)
    price_per_hour = models.DecimalField(
        max_digits=6, decimal_places=2, help_text="Prix de base de la zone"
    )
    max_duration = models.IntegerField(help_text="En heures")

    def __str__(self):
        return self.name


class ParkingSlot(models.Model):
    STATUS_CHOICES = [('available', 'Available'), ('occupied', 'Occupied')]
    slot_number = models.CharField(max_length=10, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.slot_number} ({self.zone.name})"


class VehicleType(models.Model):
    name = models.CharField(max_length=50)
    extra_rate = models.DecimalField(
        max_digits=6, decimal_places=2, default=0.00, help_text="Supplément pour ce type"
    )

    def __str__(self):
        return self.name


class Vehicle(models.Model):
    plate_number = models.CharField(max_length=20, unique=True)
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.CASCADE)

    def __str__(self):
        return self.plate_number


class ParkingSession(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE)
    entry_time = models.DateTimeField(default=timezone.now)
    exit_time = models.DateTimeField(null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.vehicle} - {self.slot.slot_number}"

    @property
    def hourly_rate(self):
        """Tarif de la zone plus supplément du type de véhicule."""
        return self.slot.zone.price_per_hour + self.vehicle.vehicle_type.extra_rate

    def billed_hours(self, fin=None):
        """Toute heure commencée est due, avec une heure minimum."""
        duree = (fin or self.exit_time or timezone.now()) - self.entry_time
        return max(1, math.ceil(duree.total_seconds() / 3600))

    def calculate_price(self, fin=None):
        return self.billed_hours(fin) * self.hourly_rate
