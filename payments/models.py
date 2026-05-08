from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_delete
from django.dispatch import receiver

class Client(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.prenom} {self.nom}"

class MethodePaiement(models.Model):
    libelle = models.CharField(max_length=50, unique=True, help_text="e.g. CB, Virement, Espèces, Chèque")
    frais_associes = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    def __str__(self):
        return self.libelle

class Paiement(models.Model):
    STATUT_CHOICES = [
        ('attente', 'En attente'),
        ('valide', 'Validé'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='paiements')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    date_paiement = models.DateField()
    methode_paiement = models.ForeignKey(MethodePaiement, on_delete=models.SET_NULL, null=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='attente')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client} - {self.montant} - {self.statut}"
    
    def est_valide(self):
        return self.statut == 'valide'
    
    class Meta:
        ordering = ['-date_paiement', '-created_at']

@receiver(post_delete, sender=Client)
def delete_associated_user(sender, instance, **kwargs):
    """Delete the User account associated with the Client email if it exists."""
    User.objects.filter(email=instance.email).delete()
