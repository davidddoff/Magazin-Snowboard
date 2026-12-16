from django.contrib import admin
from .models import Brand, Categorie, SediuCompanie, Raion, ServiciuAditional, Produs

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('nume_brand', 'tara_origine', 'site_oficial')
    search_fields = ('nume_brand',)

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nume', 'nivel_recomandat', 'culoare')
    list_filter = ('nivel_recomandat',)
    prepopulated_fields = {'slug': ('nume',)}

@admin.register(SediuCompanie)
class SediuCompanieAdmin(admin.ModelAdmin):
    list_display = ('oras', 'adresa', 'suprafata_mp', 'telefon_contact')

@admin.register(Raion)
class RaionAdmin(admin.ModelAdmin):
    list_display = ('cod_raion', 'nume_sector', 'sediu', 'capacitate_rafturi')
    list_filter = ('sediu',)

@admin.register(ServiciuAditional)
class ServiciuAditionalAdmin(admin.ModelAdmin):
    list_display = ('nume_serviciu', 'pret_serviciu', 'durata_minute')

@admin.register(Produs)
class ProdusAdmin(admin.ModelAdmin):
    list_display = ('nume', 'brand', 'categorie', 'pret', 'stoc', 'este_activ', 'data_adaugare')
    list_filter = ('este_activ', 'categorie', 'brand')
    search_fields = ('nume', 'descriere')