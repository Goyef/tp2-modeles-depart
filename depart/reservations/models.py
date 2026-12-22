from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse

# À vous : les modèles de Campus (parties A et C).
class Categorie(models.Model):
 nom = models.CharField(max_length=60, unique=True)
 slug = models.SlugField(unique=True)


class MaterielQuerySet(models.QuerySet):
    def libres(self, debut, fin):
        reservations = Reservation.objects.actives().chevauchant(debut, fin)
        return self(
    
        )

class Materiel(models.Model):
 objects = MaterielQuerySet.as_manager()

 class Etat(models.TextChoices):
  EN_SERVICE = "En service"
  MAINTENANCE = "En maintenance"
  RETIRE = "Retiré"

 reference = models.CharField(
  max_length=8,
  unique=True,
  validators=[RegexValidator(regex="^[A-Z]{3}-[0-9]{4}$")],
 )
 nom = models.CharField(max_length=100)
 description = models.TextField(blank=True)
 categorie = models.ForeignKey(
  Categorie,
  on_delete=models.PROTECT,
  related_name="materiels",
 )
 etat = models.CharField(
  max_length=14,
  choices=Etat.choices,
  default=Etat.EN_SERVICE,
 )

 class Meta:
  ordering = ("nom", "reference")

 def __str__(self):
  return f"{self.nom} ({self.reference})"

 def get_absolute_url(self):
  return reverse(
   "reservations:materiel",
   kwargs={"reference": self.reference},
  )


class ReservationQuerySet(models.QuerySet):
    def actives(self):
        return self.filter(
            statut__in=(
                Reservation.Statut.EN_ATTENTE,
                Reservation.Statut.VALIDEE,
            )
        )

    def chevauchant(self, debut, fin):
        return self.filter(debut__lte=fin, fin__gte=debut)


class Reservation(models.Model):
 objects = ReservationQuerySet.as_manager()

 class Statut(models.TextChoices):
  EN_ATTENTE = "en_attente"
  VALIDEE = "validee"
  REFUSEE = "refusee"
  ANNULEE = "annulee"

 materiel = models.ForeignKey(
  Materiel,
  on_delete=models.PROTECT,
  related_name="reservations",
 )
 emprunteur = models.ForeignKey(
  settings.AUTH_USER_MODEL,
  on_delete=models.CASCADE,
  related_name="reservations",
 )
 debut = models.DateField()
 fin = models.DateField()
 motif = models.CharField(max_length=200)
 statut = models.CharField(
  max_length=10,
  choices=Statut.choices,
  default=Statut.EN_ATTENTE,
 )
 creee_le = models.DateTimeField(auto_now_add=True)

 class Meta:
  constraints = [
   models.CheckConstraint(
    condition=models.Q(fin__gte=models.F("debut")),
    name="reservation_fin_gte_debut",
   ),
  ]