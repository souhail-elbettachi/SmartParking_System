from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import ParkingSession, ParkingSlot, Vehicle, VehicleType


class ParkingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('init_parking', stdout=StringIO())
        cls.suv = VehicleType.objects.get(name='SUV/4x4')
        cls.agent = User.objects.create_user('agent')

    def setUp(self):
        self.client.force_login(self.agent)
        self.slot = ParkingSlot.objects.get(slot_number='A1')

    def entrer(self, plaque='1234-a-1', slot=None):
        return self.client.post(reverse('check_in'), {
            'plate_number': plaque, 'vehicle_type': self.suv.pk, 'slot': (slot or self.slot).pk,
        })

    def sortir(self, session):
        return self.client.post(reverse('checkout_vehicle', args=[session.pk]))

    def test_init_parking_sans_doublons(self):
        call_command('init_parking', stdout=StringIO())
        self.assertEqual(ParkingSlot.objects.count(), 40)

    def test_connexion_obligatoire(self):
        self.client.logout()
        for nom in ('dashboard', 'history', 'check_in'):
            self.assertEqual(self.client.get(reverse(nom)).status_code, 302)

    def test_entree_occupe_la_place(self):
        self.assertRedirects(self.entrer(), reverse('dashboard'))
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, 'occupied')
        self.assertEqual(ParkingSession.objects.get().vehicle.plate_number, '1234-A-1')

    def test_vehicule_deja_gare_refuse(self):
        self.entrer()
        reponse = self.entrer(slot=ParkingSlot.objects.get(slot_number='A2'))
        self.assertContains(reponse, 'déjà garé')
        self.assertEqual(ParkingSession.objects.count(), 1)

    def test_place_occupee_refusee(self):
        self.entrer()
        self.entrer(plaque='999-B-2')
        self.assertEqual(ParkingSession.objects.count(), 1)

    def test_tarif_zone_plus_supplement_par_heure_commencee(self):
        debut = timezone.now()
        vehicule = Vehicle(plate_number='1-A-1', vehicle_type=self.suv)
        session = ParkingSession(vehicle=vehicule, slot=self.slot, entry_time=debut)
        for minutes, prix in [(5, 20), (60, 20), (65, 40), (120, 40)]:
            with self.subTest(minutes=minutes):
                self.assertEqual(session.calculate_price(debut + timedelta(minutes=minutes)), Decimal(prix))

    def test_page_de_paiement_ne_cloture_pas(self):
        self.entrer()
        session = ParkingSession.objects.get()
        self.assertContains(self.client.get(reverse('checkout_vehicle', args=[session.pk])), 'TOTAL À PAYER')
        session.refresh_from_db()
        self.assertIsNone(session.exit_time)

    def test_donnees_de_demonstration(self):
        call_command('init_parking', '--demo', stdout=StringIO())
        self.assertEqual(ParkingSlot.objects.filter(status='occupied').count(), ParkingSession.objects.count())
        self.assertGreater(ParkingSession.objects.count(), 20)

    def test_sortie_libere_la_place_et_donne_un_pdf(self):
        self.entrer()
        reponse = self.sortir(ParkingSession.objects.get())
        self.assertEqual(reponse['Content-Type'], 'application/pdf')
        self.assertTrue(reponse.content.startswith(b'%PDF'))
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, 'available')

    def test_double_sortie_ne_change_rien(self):
        self.entrer()
        session = ParkingSession.objects.get()
        self.sortir(session)
        session.refresh_from_db()
        self.assertRedirects(self.sortir(session), reverse('dashboard'))
        self.assertEqual(ParkingSession.objects.get().exit_time, session.exit_time)

    def test_les_quatre_zones_sont_sur_le_plan(self):
        reponse = self.client.get(reverse('dashboard'))
        for place in ('A1', 'B1', 'C1', 'D1'):
            self.assertContains(reponse, f'id="slot-{place}"')
        self.assertEqual(self.client.get(reverse('history')).status_code, 200)
