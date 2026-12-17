from django.contrib import admin
from django.utils.html import format_html
from .models import Brand, Categorie, SediuCompanie, Raion, ServiciuAditional, Produs
import csv
from django.http import HttpResponse


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('nume_brand', 'tara_origine', 'site_oficial')
    search_fields = ('nume_brand',)
    search_fields = ('nume', 'tara_origine')
    search_help_text = 'Caută branduri după nume sau țara de origine.'

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nume', 'nivel_recomandat', 'culoare')
    list_filter = ('nivel_recomandat',)
    prepopulated_fields = {'slug': ('nume',)}
    search_fields = ('nume', 'descriere')
    search_help_text = 'Caută categorii după nume sau descriere.'

@admin.register(SediuCompanie)
class SediuCompanieAdmin(admin.ModelAdmin):
    list_display = ('oras', 'adresa', 'suprafata_mp', 'telefon_contact')
    search_fields = ('oras', 'adresa')
    search_help_text = 'Caută sedii după oraș sau adresă.'

@admin.register(Raion)
class RaionAdmin(admin.ModelAdmin):
    list_display = ('cod_raion', 'nume_sector', 'sediu', 'capacitate_rafturi')
    list_filter = ('sediu',)
    search_fields = ('nume', 'sediu__oras')
    search_help_text = 'Caută raioane după nume sau orașul sediului.'

@admin.register(ServiciuAditional)
class ServiciuAditionalAdmin(admin.ModelAdmin):
    list_display = ('nume_serviciu', 'pret_serviciu', 'durata_minute')
    search_fields = ('nume', 'descriere')
    search_help_text = 'Caută servicii după nume sau descriere.'

@admin.register(Produs)
class ProdusAdmin(admin.ModelAdmin):
    list_display = ('nume', 'brand', 'tara_brand', 'categorie', 'pret_formatat', 'stoc', 'este_activ', 'data_adaugare')
    list_filter = ('este_activ', 'categorie', 'brand')



    search_fields = ('nume', 'descriere')
    search_help_text = 'Caută produse după nume sau descriere.'
    ordering = ('-pret',)
    list_per_page = 5


    fieldsets = (
        ('Informații principale', {
            'fields': ('nume', 'brand', 'categorie', 'pret', 'stoc', 'este_activ')
        }),
        ('Detalii opționale', {
            'classes': ('collapse',),
            'fields': ('descriere', 'raion', 'servicii'),
        }),
    )





    #Lab4 Task1

    #Coloana custom
    def tara_brand(self, obj):
        return obj.brand.tara_origine
    tara_brand.short_description = 'Țara brandului'

    #format_html
    @admin.display(description='Preț', ordering='pret')
    def pret_formatat(self, obj):
        culoare = 'red' if obj.pret >= 1500 else 'green'
        return format_html(
            '<span style="color: {}; font-weight: bold; font-style: italic;">{} RON</span>',
            culoare,
            obj.pret
        )


        
    actions = ('exporta_csv', 'dezactiveaza_produse')

    @admin.action(description='Exportă produsele selectate în CSV')
    def exporta_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="produse_selectate.csv"'
        response.write('\ufeff')
        writer = csv.writer(response)
        writer.writerow(['Nume', 'Brand', 'Categorie', 'Preț', 'Stoc', 'Activ'])
        for produs in queryset:
            writer.writerow([
                produs.nume,
                produs.brand,
                produs.categorie,
                produs.pret,
                produs.stoc,
                'Da' if produs.este_activ else 'Nu',
            ])
        return response

    @admin.action(description='Dezactivează produsele selectate')
    def dezactiveaza_produse(self, request, queryset):
        nr = queryset.update(este_activ=False)
        self.message_user(request, f'{nr} produse au fost dezactivate.')



admin.site.site_title = 'Administrare Magazin Snowboard'
admin.site.site_header = 'Panou Administrare — Magazin Snowboard'
admin.site.index_title = 'Gestionare date magazin'
admin.site.site_url = '/magazinSnowboardStart/'




from .models import Departament, TipMesaj, TipMesajDepartament

admin.site.register(Departament)
admin.site.register(TipMesaj)
admin.site.register(TipMesajDepartament)
