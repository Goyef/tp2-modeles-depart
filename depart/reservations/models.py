from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse

# À vous : les modèles de Campus (parties A et C).
class Categorie(models.Model):
 nom = models.CharField(max_length=60, unique=True)
 slug = models.SlugField(unique=True)

class Materiel(models.Model):
 class Etat(models.TextChoices):
  EN_SERVICE = "en_service", "En service"
  MAINTENANCE = "maintenance", "En maintenance"
  RETIRE = "retire", "Retiré"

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
 etat = models.CharField(choices=Etat, default="en_service",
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