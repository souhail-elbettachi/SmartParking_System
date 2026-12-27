from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import CheckInForm
from .models import ParkingSession, ParkingSlot, Zone
from .services import OperationImpossible, enregistrer_entree, enregistrer_sortie
from .tickets import generer_ticket


@login_required
def dashboard(request):
    slots = sorted(
        ParkingSlot.objects.all(), key=lambda s: (s.slot_number[:1], len(s.slot_number), s.slot_number)
    )
    libres = sum(slot.status == 'available' for slot in slots)
    sessions = ParkingSession.objects.filter(exit_time__isnull=True)
    zones = Zone.objects.annotate(
        occupees=Count('parkingslot', filter=Q(parkingslot__status='occupied'))
    ).order_by('pk')
    return render(request, 'management/dashboard.html', {
        'zones_labels': [zone.name for zone in zones],
        'zones_occupees': [zone.occupees for zone in zones],
        'total_slots': len(slots),
        'available_slots': libres,
        'occupied_slots': len(slots) - libres,
        'all_slots': slots,
        'recent_sessions': sessions.select_related('vehicle', 'slot').order_by('-entry_time'),
        'today': timezone.now(),
    })


@login_required
def history(request):
    sessions = ParkingSession.objects.select_related('vehicle', 'slot__zone').order_by('-entry_time')
    return render(request, 'management/history.html', {'sessions': sessions})


@login_required
def check_in(request):
    form = CheckInForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        donnees = form.cleaned_data
        try:
            enregistrer_entree(donnees['plate_number'], donnees['vehicle_type'], donnees['slot'])
        except OperationImpossible as erreur:
            form.add_error(None, str(erreur))
        else:
            messages.success(
                request,
                f"Véhicule {donnees['plate_number']} enregistré à la place {donnees['slot'].slot_number}.",
            )
            return redirect('dashboard')
    return render(request, 'management/check_in.html', {'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def checkout_vehicle(request, session_id):
    """GET : montant à payer. POST : clôture de la session et reçu PDF."""
    session = get_object_or_404(
        ParkingSession.objects.select_related('vehicle__vehicle_type', 'slot__zone'), pk=session_id
    )
    if request.method == 'GET' and session.exit_time is None:
        maintenant = timezone.now()
        return render(request, 'management/checkout_confirm.html', {
            'session': session,
            'duration_hours': session.billed_hours(maintenant),
            'total_price': session.calculate_price(maintenant),
        })
    if session.exit_time is None and request.method == 'POST':
        try:
            enregistrer_sortie(session)
        except OperationImpossible as erreur:
            messages.error(request, str(erreur))
            return redirect('dashboard')
        reponse = HttpResponse(generer_ticket(session), content_type='application/pdf')
        reponse['Content-Disposition'] = f'inline; filename="recu-{session.pk}.pdf"'
        return reponse
    messages.error(request, "Ce véhicule est déjà sorti.")
    return redirect('dashboard')
