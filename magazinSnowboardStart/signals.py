from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Produs


@receiver(post_save, sender=Produs)
def dupa_salvare_produs(sender, instance, created, **kwargs):
    if kwargs.get('raw'):
        return
    if created:
        print(f"Produsul '{instance.nume}' a fost adăugat cu ID-ul {instance.id}.")
    else:
        print(f"Datele pentru '{instance.nume}' au fost modificate.")
