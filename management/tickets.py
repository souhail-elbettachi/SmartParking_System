import io

import qrcode
from django.utils import timezone
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


def generer_ticket(session):
    """Ticket de sortie au format 80 x 150 mm, avec un QR code qui résume la session."""
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=(80 * mm, 150 * mm))
    entree = timezone.localtime(session.entry_time)
    sortie = timezone.localtime(session.exit_time)

    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(40 * mm, 140 * mm, "SMART PARKING")
    p.setFont("Helvetica", 8)
    p.drawCentredString(40 * mm, 135 * mm, f"Reçu de paiement n° {session.pk}")
    p.line(5 * mm, 130 * mm, 75 * mm, 130 * mm)

    p.setFont("Helvetica", 9)
    lignes = [
        f"Plaque : {session.vehicle.plate_number} ({session.vehicle.vehicle_type})",
        f"Place : {session.slot}",
        f"Entrée : {entree:%d/%m/%Y %H:%M}",
        f"Sortie : {sortie:%d/%m/%Y %H:%M}",
        f"Durée facturée : {session.billed_hours()} h à {session.hourly_rate} DH",
    ]
    for i, ligne in enumerate(lignes):
        p.drawString(8 * mm, (122 - 7 * i) * mm, ligne)
    p.line(5 * mm, 88 * mm, 75 * mm, 88 * mm)

    p.setFont("Helvetica-Bold", 12)
    p.drawString(8 * mm, 80 * mm, "TOTAL PAYÉ")
    p.drawRightString(72 * mm, 80 * mm, f"{session.total_price} DH")

    image = io.BytesIO()
    qrcode.make(
        f"RECU {session.pk} | {session.vehicle.plate_number} | {session.total_price} DH"
    ).save(image, format="PNG")
    image.seek(0)
    p.drawImage(ImageReader(image), 23 * mm, 32 * mm, width=34 * mm, height=34 * mm)

    p.setFont("Helvetica-Oblique", 8)
    p.drawCentredString(40 * mm, 20 * mm, "Merci de votre visite !")
    p.save()
    return buffer.getvalue()
