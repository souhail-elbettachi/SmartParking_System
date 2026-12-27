from django.contrib import admin

from .models import ParkingSession, ParkingSlot, Vehicle, VehicleType, Zone

admin.site.register([Zone, ParkingSlot, VehicleType, Vehicle, ParkingSession])
