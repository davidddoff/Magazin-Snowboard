from django.db import models
from django.db.models import Q, CheckConstraint


class Brand(models.Model):
    nume_brand = models.CharField(
        max_length=100, 
        unique=True, 
        db_index=True,
        error_messages={'unique': 'Un brand cu acest nume există deja!'}
    )
    tara_origine = models.CharField(max_length=50, default='Necunoscută')
    site_oficial = models.URLField(max_length=200, null=True, blank=True)
    an_infiintare = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "Brand"
        verbose_name_plural = "Branduri"
        ordering = ['nume_brand']

    def __str__(self):
        return f"{self.nume_brand} ({self.tara_origine})"


class Categorie(models.Model):
    NIVEL_CHOICES = [
        ('INCEPATOR', 'Începător'),
        ('INTERMEDIAR', 'Intermediar'),
        ('AVANSAT', 'Avansat'),
    ]

    nume = models.CharField(
        max_length=100, 
        unique=True, 
        db_index=True,
        error_messages={'unique': 'Această categorie există deja!'}
    )
    slug = models.SlugField(max_length=100, unique=True, null=True, blank=True)
    descriere = models.TextField(null=True, blank=True)
    culoare = models.CharField(
        max_length=7, 
        default='#0284c7', 
        help_text="Cod culoare HEX pentru stilizare (ex: #0284c7)"
    )
    sigla = models.CharField(
        max_length=100, 
        default='fa-snowboarding',
        help_text="Nume clasă icon FontAwesome (ex: fa-snowflake)"
    )
    nivel_recomandat = models.CharField(
        max_length=20, 
        choices=NIVEL_CHOICES, 
        default='INTERMEDIAR'
    )

    class Meta:
        verbose_name = "Categorie"
        verbose_name_plural = "Categorii"
        ordering = ['nume']

    def __str__(self):
        return self.nume


class SediuCompanie(models.Model):
    oras = models.CharField(max_length=100)
    adresa = models.CharField(max_length=200)
    suprafata_mp = models.FloatField(
        default=100.0, 
        help_text="Suprafața sediului/magazinului exprimată în m²"
    )
    telefon_contact = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        verbose_name = "Sediu Companie"
        verbose_name_plural = "Sediile Companiei"
        constraints = [
            CheckConstraint(condition=Q(suprafata_mp__gt=0), name='sediu_suprafata_pozitiva')
        ]

    def __str__(self):
        return f"Sediu {self.oras} - {self.adresa}"


class Raion(models.Model):
    sediu = models.ForeignKey(
        SediuCompanie, 
        on_delete=models.CASCADE, 
        related_name='raioane'
    )
    cod_raion = models.CharField(
        max_length=10, 
        error_messages={'max_length': 'Codul raionului nu poate depăși 10 caractere.'}
    )
    nume_sector = models.CharField(max_length=100)
    capacitate_rafturi = models.PositiveIntegerField(default=50)

    class Meta:
        verbose_name = "Raion"
        verbose_name_plural = "Raioane"
        constraints = [
            CheckConstraint(condition=Q(capacitate_rafturi__gt=0), name='raion_capacitate_pozitiva')
        ]

    def __str__(self):
        return f"Raion {self.cod_raion} ({self.nume_sector}) - {self.sediu.oras}"


class ServiciuAditional(models.Model):
    nume_serviciu = models.CharField(max_length=100)
    pret_serviciu = models.DecimalField(
        max_digits=8, 
        decimal_places=2, 
        default=0.00,
        error_messages={'invalid': 'Introduceți un preț valid pentru serviciu.'}
    )
    durata_minute = models.PositiveIntegerField(
        null=True, 
        blank=True, 
        help_text="Durata estimată a serviciului în minute"
    )

    class Meta:
        verbose_name = "Serviciu Adițional"
        verbose_name_plural = "Servicii Adiționale"
        constraints = [
            CheckConstraint(condition=Q(pret_serviciu__gte=0), name='serviciu_pret_pozitiv')
        ]

    def __str__(self):
        return f"{self.nume_serviciu} ({self.pret_serviciu} RON)"


class Produs(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='produse')
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name='produse')
    raion = models.ForeignKey(Raion, on_delete=models.SET_NULL, null=True, blank=True, related_name='produse')
    servicii = models.ManyToManyField(ServiciuAditional, blank=True, related_name='produse')

    nume = models.CharField(
        max_length=150, 
        unique=True, 
        db_index=True,
        error_messages={'unique': 'Un produs cu acest nume este deja înregistrat!'}
    )
    descriere = models.TextField(null=True, blank=True)
    pret = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        db_index=True,
        error_messages={'invalid': 'Introduceți o valoare numerică validă pentru preț.'}
    )
    stoc = models.IntegerField(default=0)
    este_activ = models.BooleanField(
        default=True, 
        blank=True, 
        help_text="Bifați dacă produsul este disponibil la vânzare"
    )
    data_adaugare = models.DateTimeField(auto_now_add=True)
    stil_riding = models.CharField(
        max_length=200, 
        default='All-Mountain',
        help_text="Stiluri de riding separate prin virgulă (ex: Freestyle, All-Mountain)"
    )
    imagine = models.ImageField(upload_to='produse/', null=True, blank=True)

    class Meta:
        verbose_name = "Produs"
        verbose_name_plural = "Produse"
        ordering = ['-data_adaugare', 'nume']
        constraints = [
            CheckConstraint(condition=Q(pret__gte=0), name='produs_pret_pozitiv'),
            CheckConstraint(condition=Q(stoc__gte=0), name='produs_stoc_nenegativ'),
        ]

    def __str__(self):
        return f"{self.nume} - {self.pret} RON"

















class Departament(models.Model):
    nume = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = 'Departamente'
        ordering = ['nume']

    def __str__(self):
        return self.nume


class TipMesaj(models.Model):
    cod = models.CharField(max_length=30, unique=True)
    nume = models.CharField(max_length=50)
    minim_zile = models.PositiveIntegerField(default=2)
    departamente = models.ManyToManyField(
        Departament,
        through='TipMesajDepartament',
        related_name='tipuri_mesaj',
    )

    class Meta:
        verbose_name = 'Tip mesaj'
        verbose_name_plural = 'Tipuri mesaj'
        ordering = ['nume']

    def __str__(self):
        return self.nume


class TipMesajDepartament(models.Model):
    tip_mesaj = models.ForeignKey(TipMesaj, on_delete=models.CASCADE)
    departament = models.ForeignKey(Departament, on_delete=models.CASCADE)

    class Meta:
        verbose_name = 'Asociere tip mesaj - departament'
        verbose_name_plural = 'Asocieri tip mesaj - departament'
        unique_together = ('tip_mesaj', 'departament')

    def __str__(self):
        return f'{self.tip_mesaj} -> {self.departament}'
