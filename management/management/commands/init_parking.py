import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from management.models import ParkingSession, ParkingSlot, VehicleType, Zone
from management.services import enregistrer_entree

ZONES = {
    'A': ('Zone Nord (A)', 15, 24),
    'B': ('Zone Ouest (B)', 10, 12),
    'C': ('Zone Est (C)', 20, 48),
    'D': ('Zone Sud (D)', 12, 24),
}
TYPES = {'Berline': 0, 'SUV/4x4': 5}


class Command(BaseCommand):
    help = "Crée 4 zones de 10 places et les types de véhicules, sans doublons si on la relance."

    def add_arguments(self, parser):
        parser.add_argument(
            '--demo', action='store_true',
            help="Remplit environ 70 %% des places libres avec des plaques fictives.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        for lettre, (nom, prix, duree) in ZONES.items():
            zone, _ = Zone.objects.get_or_create(
                name=nom, defaults={'price_per_hour': prix, 'max_duration': duree}
            )
            for numero in range(1, 11):
                ParkingSlot.objects.get_or_create(
                    slot_number=f"{lettre}{numero}", defaults={'zone': zone}
                )
        types = [
            VehicleType.objects.get_or_create(name=nom, defaults={'extra_rate': supplement})[0]
            for nom, supplement in TYPES.items()
        ]
        if options['demo']:
            self.remplir(types)
        self.stdout.write(self.style.SUCCESS(f"{ParkingSlot.objects.count()} places en base."))

    def remplir(self, types):
        libres = list(ParkingSlot.objects.filter(status='available'))
        for slot in random.sample(libres, int(len(libres) * 0.7)):
            plaque = f"{random.randint(100, 99999)}-{random.choice('ABDHJWP')}-{random.randint(1, 88)}"
            if ParkingSession.objects.filter(vehicle__plate_number=plaque).exists():
                continue
            session = enregistrer_entree(plaque, random.choice(types), slot)
            session.entry_time = timezone.now() - timedelta(minutes=random.randint(30, 300))
            session.save(update_fields=['entry_time'])
