"""Règles métier : entrée et sortie d'un véhicule."""
from django.db import transaction
from django.utils import timezone

from .models import ParkingSession, ParkingSlot, Vehicle


class OperationImpossible(Exception):
    pass


@transaction.atomic
def enregistrer_entree(plaque, type_vehicule, slot):
    if ParkingSession.objects.filter(vehicle__plate_number=plaque, exit_time__isnull=True).exists():
        raise OperationImpossible(f"Le véhicule {plaque} est déjà garé.")
    # Mise à jour conditionnelle : deux agents ne peuvent pas prendre la même place.
    if not ParkingSlot.objects.filter(pk=slot.pk, status='available').update(status='occupied'):
        raise OperationImpossible(f"La place {slot.slot_number} vient d'être occupée.")
    vehicule, _ = Vehicle.objects.update_or_create(
        plate_number=plaque, defaults={'vehicle_type': type_vehicule}
    )
    return ParkingSession.objects.create(vehicle=vehicule, slot=slot)


@transaction.atomic
def enregistrer_sortie(session):
    session.exit_time = timezone.now()
    session.total_price = session.calculate_price()
    modifiees = ParkingSession.objects.filter(pk=session.pk, exit_time__isnull=True).update(
        exit_time=session.exit_time, total_price=session.total_price
    )
    if not modifiees:
        raise OperationImpossible("Ce véhicule est déjà sorti.")
    ParkingSlot.objects.filter(pk=session.slot_id).update(status='available')
    return session
