from django import forms
from django.utils import timezone
from .models import Brand, Categorie, Raion, ServiciuAditional


class ProdusFilterForm(forms.Form):
    PAGINARE_CHOICES = [
        ('6', '6 produse / pagină'),
        ('12', '12 produse / pagină'),
        ('18', '18 produse / pagină'),
        ('24', '24 produse / pagină'),
    ]
    COLOANE_CHOICES = [
        ('1', '1 coloană'),
        ('2', '2 coloane'),
        ('3', '3 coloane'),
    ]
    BOOLEAN_CHOICES = [
        ('', 'Toate'),
        ('1', 'Da'),
        ('0', 'Nu'),
    ]

    nume = forms.CharField(
        label='Nume produs',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Caută după nume...'}),
    )
    descriere = forms.CharField(
        label='Descriere',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Cuvânt cheie în descriere...'}),
    )
    brand = forms.ModelChoiceField(
        label='Brand',
        queryset=Brand.objects.all(),
        required=False,
        empty_label='Toate brandurile',
        widget=forms.Select(),
    )
    raion = forms.ModelChoiceField(
        label='Raion',
        queryset=Raion.objects.all(),
        required=False,
        empty_label='Toate raioanele',
        widget=forms.Select(),
    )
    categorie = forms.ModelChoiceField(
        label='Categorie',
        queryset=Categorie.objects.all(),
        required=False,
        empty_label='Toate categoriile',
        widget=forms.Select(),
    )
    servicii = forms.ModelMultipleChoiceField(
        label='Servicii adiționale',
        queryset=ServiciuAditional.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple(),
    )
    pret_min = forms.DecimalField(
        label='Preț minim (RON)',
        required=False,
        decimal_places=2,
        error_messages={'invalid': 'Prețul minim trebuie să fie un număr valid.'},
        widget=forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Minim'}),
    )
    pret_max = forms.DecimalField(
        label='Preț maxim (RON)',
        required=False,
        decimal_places=2,
        error_messages={'invalid': 'Prețul maxim trebuie să fie un număr valid.'},
        widget=forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Maxim'}),
    )
    stoc_min = forms.IntegerField(
        label='Stoc minim',
        required=False,
        error_messages={'invalid': 'Stocul minim trebuie să fie un număr întreg.'},
        widget=forms.NumberInput(attrs={'placeholder': 'Minim'}),
    )
    stoc_max = forms.IntegerField(
        label='Stoc maxim',
        required=False,
        error_messages={'invalid': 'Stocul maxim trebuie să fie un număr întreg.'},
        widget=forms.NumberInput(attrs={'placeholder': 'Maxim'}),
    )
    este_activ = forms.ChoiceField(
        label='Produs activ',
        required=False,
        choices=BOOLEAN_CHOICES,
        widget=forms.Select(),
    )
    are_imagine = forms.ChoiceField(
        label='Are imagine',
        required=False,
        choices=BOOLEAN_CHOICES,
        widget=forms.Select(),
    )
    data_adaugare_min = forms.DateField(
        label='Adăugat de la',
        required=False,
        error_messages={'invalid': 'Introdu o dată validă pentru începutul intervalului.'},
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    data_adaugare_max = forms.DateField(
        label='Adăugat până la',
        required=False,
        error_messages={'invalid': 'Introdu o dată validă pentru sfârșitul intervalului.'},
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    produse_pe_pagina = forms.ChoiceField(
        label='Produse pe pagină',
        required=False,
        initial='6',
        choices=PAGINARE_CHOICES,
        error_messages={'invalid_choice': 'Alege o paginare validă (6, 12, 18 sau 24).'},
        widget=forms.Select(),
    )
    coloane = forms.ChoiceField(
        label='Coloane în grid',
        required=False,
        initial='3',
        choices=COLOANE_CHOICES,
        error_messages={'invalid_choice': 'Poți alege doar 1, 2 sau 3 coloane.'},
        widget=forms.Select(),
    )

    def __init__(self, *args, categorie_fixa=None, **kwargs):
        super().__init__(*args, **kwargs)
        if categorie_fixa is not None:
            self.fields['categorie'].widget = forms.HiddenInput(
                attrs={'readonly': 'readonly'}
            )
            self.fields['categorie'].initial = categorie_fixa.id

    def clean_nume(self):
        val = (self.cleaned_data.get('nume') or '').strip()
        if val:
            if len(val) < 2:
                raise forms.ValidationError('Numele căutat trebuie să conțină cel puțin 2 caractere.')
            if val.isdigit():
                raise forms.ValidationError('Numele produsului nu poate conține exclusiv cifre.')
        return val

    def clean_pret_min(self):
        val = self.cleaned_data.get('pret_min')
        if val is not None and val < 0:
            raise forms.ValidationError('Prețul minim nu poate fi negativ.')
        return val

    def clean_pret_max(self):
        val = self.cleaned_data.get('pret_max')
        if val is not None:
            if val < 0:
                raise forms.ValidationError('Prețul maxim nu poate fi negativ.')
            if val > 50000:
                raise forms.ValidationError('Prețul maxim nu poate depăși 50.000 RON.')
        return val

    def clean_stoc_min(self):
        val = self.cleaned_data.get('stoc_min')
        if val is not None and val < 0:
            raise forms.ValidationError('Stocul minim nu poate fi negativ.')
        return val

    def clean_stoc_max(self):
        val = self.cleaned_data.get('stoc_max')
        if val is not None and val < 0:
            raise forms.ValidationError('Stocul maxim nu poate fi negativ.')
        return val

    def clean_data_adaugare_min(self):
        val = self.cleaned_data.get('data_adaugare_min')
        if val and val > timezone.localdate():
            raise forms.ValidationError('Data de început nu poate fi în viitor.')
        return val

    def clean_data_adaugare_max(self):
        val = self.cleaned_data.get('data_adaugare_max')
        if val and val > timezone.localdate():
            raise forms.ValidationError('Data de sfârșit nu poate fi în viitor.')
        return val

    def clean(self):
        cleaned_data = super().clean()
        pret_min = cleaned_data.get('pret_min')
        pret_max = cleaned_data.get('pret_max')
        if pret_min is not None and pret_max is not None and pret_min > pret_max:
            self.add_error('pret_max', 'Prețul maxim trebuie să fie mai mare sau egal cu prețul minim.')

        stoc_min = cleaned_data.get('stoc_min')
        stoc_max = cleaned_data.get('stoc_max')
        if stoc_min is not None and stoc_max is not None and stoc_min > stoc_max:
            self.add_error('stoc_max', 'Stocul maxim trebuie să fie mai mare sau egal cu stocul minim.')

        data_min = cleaned_data.get('data_adaugare_min')
        data_max = cleaned_data.get('data_adaugare_max')
        if data_min and data_max and data_min > data_max:
            self.add_error('data_adaugare_max', 'Data de sfârșit trebuie să fie după sau egală cu data de început.')

        return cleaned_data











































import random
import re
import string
from datetime import date
from django.utils.html import escape
from .models import Departament, TipMesaj, TipMesajDepartament


def calculeaza_varsta_ani_luni(data_nasterii, data_referinta=None):
    if data_referinta is None:
        data_referinta = timezone.localdate()
    ani = data_referinta.year - data_nasterii.year
    luni = data_referinta.month - data_nasterii.month
    if data_referinta.day < data_nasterii.day:
        luni -= 1
    if luni < 0:
        ani -= 1
        luni += 12
    return ani, luni


def genereaza_cod_cerere():
    """Format propriu: 4 cifre - 3 litere mari - 2 litere mici + 2 cifre - cifra de control."""
    cifre_start = ''.join(random.choices(string.digits, k=4))
    litere_mari = ''.join(random.choices(string.ascii_uppercase, k=3))
    litere_mici = ''.join(random.choices(string.ascii_lowercase, k=2))
    cifre_final = ''.join(random.choices(string.digits, k=2))
    corp = f'{cifre_start}-{litere_mari}-{litere_mici}{cifre_final}'
    cifra_control = sum(ord(ch) for ch in corp if ch != '-') % 10
    return f'{corp}-{cifra_control}'


def verifica_cod_cerere(cod):
    if not cod or not re.fullmatch(r'\d{4}-[A-Z]{3}-[a-z]{2}\d{2}-\d', cod):
        return False
    corp, cifra_str = cod.rsplit('-', 1)
    return int(cifra_str) == sum(ord(ch) for ch in corp if ch != '-') % 10


def validator_incepe_litera_mare_litere(valoare):
    if not valoare:
        return
    if not re.fullmatch(r'[A-ZĂÂÎȘȚ][A-Za-zĂÂÎȘȚăâîșț\s-]*', valoare):
        raise forms.ValidationError(
            'Textul trebuie să înceapă cu literă mare și să conțină doar litere, spații și cratime.'
        )


def validator_majuscula_dupa_separator(valoare):
    if not valoare:
        return
    if re.search(r'[\s-](?![A-ZĂÂÎȘȚ])', valoare):
        raise forms.ValidationError(
            'După fiecare spațiu sau cratimă trebuie să urmeze o literă mare.'
        )


def validator_fara_linkuri(valoare):
    if not valoare:
        return
    if re.search(r'(?i)\bhttps?://', valoare):
        raise forms.ValidationError('Textul nu poate conține linkuri (http:// sau https://).')
    if re.search(r'[A-Za-z0-9ăâîșțĂÂÎȘȚ_-]+(?:\.[A-Za-z0-9ăâîșțĂÂÎȘȚ_-]+){2,}', valoare):
        raise forms.ValidationError(
            'Textul nu poate conține mai mult de 2 secvențe separate prin puncte fără spații (ex: a.b.c).'
        )


def majuscule_dupa_terminatori(text):
    return re.sub(
        r'(\.{3}|[.!?])(\s+)([a-zA-ZăâîșțĂÂÎȘȚ])',
        lambda m: m.group(1) + m.group(2) + m.group(3).upper(),
        text,
    )


def proceseaza_mesaj_html(text):
    text = majuscule_dupa_terminatori(text.strip())
    linii = re.split(r'\r?\n+', text)
    paragrafe = []
    for linie in linii:
        linie_curata = re.sub(r'\s+', ' ', linie).strip()
        if linie_curata:
            paragrafe.append(f'<p>{escape(linie_curata)}</p>')
    return ''.join(paragrafe)


class ContactForm(forms.Form):
    nume = forms.CharField(
        label='Nume',
        max_length=10,
        required=True,
        validators=[validator_incepe_litera_mare_litere, validator_majuscula_dupa_separator],
        error_messages={
            'required': 'Te rugăm să completezi numele.',
            'max_length': 'Numele poate avea cel mult 10 caractere.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Ex: Popescu'}),
    )
    prenume = forms.CharField(
        label='Prenume',
        max_length=30,
        required=False,
        help_text='Prenumele pot fi separate prin spațiu sau cratimă.',
        validators=[validator_incepe_litera_mare_litere, validator_majuscula_dupa_separator],
        error_messages={
            'max_length': 'Prenumele poate avea cel mult 30 de caractere.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Ex: Ana-Maria'}),
    )
    cnp = forms.CharField(
        label='CNP',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': '13 cifre (opțional)', 'maxlength': '13'}),
    )
    data_nasterii = forms.DateField(
        label='Data nașterii',
        required=True,
        error_messages={
            'required': 'Data nașterii este obligatorie.',
            'invalid': 'Introdu o dată calendaristică validă.',
        },
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    email = forms.EmailField(
        label='E-mail',
        required=True,
        error_messages={
            'required': 'Adresa de e-mail este obligatorie.',
            'invalid': 'Introdu o adresă de e-mail validă.',
        },
        widget=forms.EmailInput(attrs={'placeholder': 'exemplu@domeniu.ro'}),
    )
    confirmare_email = forms.EmailField(
        label='Confirmare e-mail',
        required=True,
        error_messages={
            'required': 'Te rugăm să confirmi adresa de e-mail.',
            'invalid': 'Confirmarea e-mailului trebuie să fie o adresă validă.',
        },
        widget=forms.EmailInput(attrs={'placeholder': 'Repetă adresa de e-mail'}),
    )
    telefon = forms.CharField(
        label='Telefon',
        max_length=20,
        required=False,
        help_text='Format acceptat: 07XXXXXXXX (opțional cu prefixul țării, ex. +407XXXXXXXX).',
        widget=forms.TextInput(attrs={'placeholder': '+40 7XX XXX XXX'}),
    )
    tip_mesaj = forms.ChoiceField(
        label='Tip mesaj',
        required=True,
        initial='neselectat',
        choices=[('neselectat', 'Neselectat')],
        error_messages={
            'required': 'Te rugăm să alegi tipul mesajului.',
            'invalid_choice': 'Tipul de mesaj selectat nu este valid.',
        },
        widget=forms.Select(),
    )
    departament = forms.ChoiceField(
        label='Departament destinație',
        required=True,
        initial='neselectat',
        choices=[('neselectat', 'Neselectat')],
        error_messages={
            'required': 'Te rugăm să alegi departamentul destinație.',
            'invalid_choice': 'Departamentul selectat nu este valid.',
        },
        widget=forms.Select(),
    )
    subiect = forms.CharField(
        label='Subiect',
        max_length=100,
        required=True,
        validators=[validator_incepe_litera_mare_litere, validator_fara_linkuri],
        error_messages={
            'required': 'Subiectul mesajului este obligatoriu.',
            'max_length': 'Subiectul poate avea cel mult 100 de caractere.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Subiectul pe scurt (doar litere, spații, cratimă)'}),
    )
    minim_zile_asteptare = forms.IntegerField(
        label=(
            'Minim zile așteptare (Pentru review-uri/cereri minimul de zile de așteptare '
            'trebuie setat de la 4 încolo iar pentru cereri/întrebări de la 2 încolo. Maximul e 30.)'
        ),
        required=True,
        error_messages={
            'required': 'Specifică numărul minim de zile de așteptare.',
            'invalid': 'Numărul de zile trebuie să fie un număr întreg.',
        },
        widget=forms.NumberInput(attrs={'min': 0, 'max': 30, 'placeholder': 'Ex: 4'}),
    )
    mesaj = forms.CharField(
        label='Mesaj (te rugăm să te semnezi la final cu numele tău)',
        required=True,
        validators=[validator_fara_linkuri],
        error_messages={
            'required': 'Te rugăm să scrii conținutul mesajului.',
        },
        widget=forms.Textarea(attrs={'rows': 5, 'placeholder': 'Scrie mesajul aici și semnează-te la final...'}),
    )
    imagine_1 = forms.ImageField(
        label='Imagine 1 (opțional)',
        required=False,
        error_messages={'invalid_image': 'Fișierul încărcat la Imagine 1 nu este o imagine validă.'},
    )
    imagine_2 = forms.ImageField(
        label='Imagine 2 (opțional)',
        required=False,
        error_messages={'invalid_image': 'Fișierul încărcat la Imagine 2 nu este o imagine validă.'},
    )
    imagine_3 = forms.ImageField(
        label='Imagine 3 (opțional)',
        required=False,
        error_messages={'invalid_image': 'Fișierul încărcat la Imagine 3 nu este o imagine validă.'},
    )
    acord_gdpr = forms.BooleanField(
        label='Sunt de acord cu prelucrarea datelor personale (GDPR)',
        required=True,
        initial=False,
        error_messages={
            'required': 'Trebuie să îți exprimi acordul GDPR pentru a trimite mesajul.',
        },
    )
    cod_cerere = forms.CharField(
        required=True,
        error_messages={'required': 'Codul cererii lipsește. Reîncarcă pagina și încearcă din nou.'},
        widget=forms.HiddenInput(),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tip_mesaj'].choices = [('neselectat', 'Neselectat')] + [
            (t.cod, t.nume) for t in TipMesaj.objects.all()
        ]
        self.fields['departament'].choices = [('neselectat', 'Neselectat')] + [
            (d.slug, d.nume) for d in Departament.objects.all()
        ]

    def clean_data_nasterii(self):
        data_n = self.cleaned_data.get('data_nasterii')
        if data_n:
            ani, _ = calculeaza_varsta_ani_luni(data_n)
            if ani < 18:
                raise forms.ValidationError('Trebuie să ai cel puțin 18 ani împliniți pentru a trimite un mesaj.')
        return data_n

    def clean_cnp(self):
        cnp = (self.cleaned_data.get('cnp') or '').strip()
        if not cnp:
            return cnp
        if len(cnp) != 13 or not cnp.isdigit():
            raise forms.ValidationError('CNP-ul trebuie să conțină exact 13 cifre.')
        if cnp[0] not in ('1', '2', '5', '6'):
            raise forms.ValidationError('CNP-ul trebuie să înceapă cu 1, 2, 5 sau 6.')
        secol = 1900 if cnp[0] in ('1', '2') else 2000
        try:
            date(secol + int(cnp[1:3]), int(cnp[3:5]), int(cnp[5:7]))
        except ValueError:
            raise forms.ValidationError('Următoarele 6 cifre ale CNP-ului nu formează o dată validă.')
        return cnp

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip()
        domeniu = email.split('@')[-1].lower() if '@' in email else ''
        blocate = ('guerillamail.com', 'yopmail.com')
        if domeniu in blocate or any(domeniu.endswith('.' + d) for d in blocate):
            raise forms.ValidationError('Adresele temporare (guerillamail.com, yopmail.com) nu sunt acceptate.')
        return email

    def clean_tip_mesaj(self):
        cod = self.cleaned_data.get('tip_mesaj')
        if cod == 'neselectat':
            raise forms.ValidationError('Te rugăm să selectezi un tip de mesaj (nu poate rămâne „Neselectat”).')
        if not TipMesaj.objects.filter(cod=cod).exists():
            raise forms.ValidationError('Tipul de mesaj selectat nu există în baza de date.')
        return cod

    def clean_departament(self):
        slug = self.cleaned_data.get('departament')
        if slug == 'neselectat':
            raise forms.ValidationError('Te rugăm să selectezi un departament (nu poate rămâne „Neselectat”).')
        if not Departament.objects.filter(slug=slug).exists():
            raise forms.ValidationError('Departamentul selectat nu există în baza de date.')
        return slug

    def clean_minim_zile_asteptare(self):
        zile = self.cleaned_data.get('minim_zile_asteptare')
        if zile is None:
            return zile
        if zile < 0:
            raise forms.ValidationError('Numărul de zile trebuie să fie un număr natural (minim 0).')
        if zile > 30:
            raise forms.ValidationError('Numărul maxim de zile de așteptare este 30.')
        return zile

    def clean_mesaj(self):
        mesaj = (self.cleaned_data.get('mesaj') or '').strip()
        cuvinte = re.findall(r'[A-Za-z0-9ăâîșțĂÂÎȘȚ]+', mesaj)
        if len(cuvinte) < 5:
            raise forms.ValidationError(
                f'Mesajul trebuie să conțină cel puțin 5 cuvinte (ai scris doar {len(cuvinte)}).'
            )
        if len(cuvinte) > 100:
            raise forms.ValidationError(
                f'Mesajul poate conține cel mult 100 de cuvinte (ai scris {len(cuvinte)}).'
            )
        for cuvant in cuvinte:
            if len(cuvant) > 15:
                raise forms.ValidationError(
                    f'Cuvântul „{cuvant}” depășește lungimea maximă permisă de 15 caractere.'
                )
        return mesaj

    def clean_acord_gdpr(self):
        acord = self.cleaned_data.get('acord_gdpr')
        if not acord:
            raise forms.ValidationError('Trebuie să îți dai acordul GDPR pentru a trimite mesajul.')
        return acord

    def clean_cod_cerere(self):
        cod = (self.cleaned_data.get('cod_cerere') or '').strip()
        if not verifica_cod_cerere(cod):
            raise forms.ValidationError('Codul cererii este invalid sau a fost modificat neautorizat.')
        return cod

    def clean(self):
        cleaned_data = super().clean()

        email = cleaned_data.get('email')
        confirmare = cleaned_data.get('confirmare_email')
        if email and confirmare and email.lower() != confirmare.lower():
            self.add_error('confirmare_email', 'E-mailul și confirmarea e-mailului nu coincid.')

        nume = cleaned_data.get('nume')
        mesaj = cleaned_data.get('mesaj')
        if nume and mesaj:
            cuvinte = re.findall(r'[A-Za-z0-9ăâîșțĂÂÎȘȚ]+', mesaj)
            if cuvinte and cuvinte[-1].lower() != nume.strip().lower():
                self.add_error(
                    'mesaj',
                    f'Mesajul trebuie să se termine cu numele tău ca semnătură („{nume}”).',
                )

        cnp = cleaned_data.get('cnp')
        data_nasterii = cleaned_data.get('data_nasterii')
        if cnp and data_nasterii:
            secol = 1900 if cnp[0] in ('1', '2') else 2000
            data_din_cnp = date(secol + int(cnp[1:3]), int(cnp[3:5]), int(cnp[5:7]))
            if data_din_cnp != data_nasterii:
                self.add_error('cnp', 'Data nașterii din CNP nu coincide cu data nașterii introdusă.')

        tip_cod = cleaned_data.get('tip_mesaj')
        dep_slug = cleaned_data.get('departament')
        zile = cleaned_data.get('minim_zile_asteptare')

        if tip_cod:
            tip_obj = TipMesaj.objects.filter(cod=tip_cod).first()
            if tip_obj and zile is not None and zile < tip_obj.minim_zile:
                self.add_error(
                    'minim_zile_asteptare',
                    f'Pentru tipul „{tip_obj.nume}”, numărul minim de zile de așteptare este {tip_obj.minim_zile}.',
                )
            if tip_obj and dep_slug:
                dep_obj = Departament.objects.filter(slug=dep_slug).first()
                if dep_obj and not TipMesajDepartament.objects.filter(
                    tip_mesaj=tip_obj, departament=dep_obj
                ).exists():
                    self.add_error(
                        'departament',
                        f'Departamentul „{dep_obj.nume}” nu poate primi mesaje de tip „{tip_obj.nume}”.',
                    )

        return cleaned_data







from decimal import Decimal, ROUND_HALF_UP
from .models import Produs


def validator_incepe_cu_majuscula(valoare):
    text = (valoare or '').strip()
    if text and not text[0].isupper():
        raise forms.ValidationError('Textul trebuie să înceapă cu literă mare.')


class ProdusModelForm(forms.ModelForm):
    nume = forms.CharField(
        label='Denumire produs',
        max_length=100,
        required=True,
        help_text='Introdu modelul produsului (ex: Burton Custom 156). Începe cu majusculă și nu conține linkuri.',
        validators=[validator_incepe_cu_majuscula, validator_fara_linkuri],
        error_messages={
            'required': 'Denumirea produsului este obligatorie.',
            'max_length': 'Denumirea produsului poate avea cel mult 100 de caractere.',
        },
        widget=forms.TextInput(attrs={'placeholder': 'Ex: Burton Custom 156'}),
    )
    descriere = forms.CharField(
        label='Descriere detaliată',
        required=True,
        help_text='Minim 10 caractere, fără linkuri sau adrese web.',
        validators=[validator_fara_linkuri],
        error_messages={
            'required': 'Te rugăm să introduci o descriere pentru produs.',
        },
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Descrie caracteristicile produsului...'}),
    )

    pret_achizitie = forms.DecimalField(
        label='Preț achiziție furnizor (RON)',
        max_digits=10,
        decimal_places=2,
        required=True,
        help_text='Costul de cumpărare al produsului de la importator/furnizor.',
        error_messages={
            'required': 'Introdu prețul de achiziție.',
            'invalid': 'Prețul de achiziție trebuie să fie un număr valid.',
            'max_digits': 'Prețul de achiziție poate avea cel mult 10 cifre în total.',
            'max_decimal_places': 'Prețul de achiziție poate avea cel mult 2 zecimale.',
        },
        widget=forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Ex: 1200.00'}),
    )
    adaos_procentual = forms.DecimalField(
        label='Adaos comercial (%)',
        max_digits=5,
        decimal_places=2,
        required=True,
        help_text='Procentul adăugat peste prețul de achiziție (între 5% și 200%).',
        error_messages={
            'required': 'Introdu adaosul comercial procentual.',
            'invalid': 'Adaosul comercial trebuie să fie un număr valid.',
            'max_digits': 'Adaosul procentual poate avea cel mult 5 cifre în total.',
            'max_decimal_places': 'Adaosul procentual poate avea cel mult 2 zecimale.',
        },
        widget=forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Ex: 25'}),
    )

    class Meta:
        model = Produs
        fields = [
            'nume',
            'descriere',
            'brand',
            'categorie',
            'raion',
            'stoc',
            'este_activ',
            'servicii',
            'imagine',
        ]
        labels = {
            'brand': 'Marca / Producător',
            'categorie': 'Categoria produsului',
            'raion': 'Raionul de expunere',
            'stoc': 'Cantitate în stoc (buc.)',
            'este_activ': 'Disponibil la vânzare (activ)',
            'servicii': 'Servicii adiționale incluse',
            'imagine': 'Fotografie produs (opțional)',
        }
        widgets = {
            'servicii': forms.CheckboxSelectMultiple(),
        }
        error_messages = {
            'brand': {
                'required': 'Alege marca/producătorul produsului.',
                'invalid_choice': 'Marca selectată nu există în baza de date.',
            },
            'categorie': {
                'required': 'Alege categoria produsului.',
                'invalid_choice': 'Categoria selectată nu există în baza de date.',
            },
            'raion': {
                'required': 'Alege raionul de expunere.',
                'invalid_choice': 'Raionul selectat nu există în baza de date.',
            },
            'stoc': {
                'required': 'Specifică numărul de bucăți din stoc.',
                'invalid': 'Stocul trebuie să fie un număr întreg.',
            },
            'servicii': {
                'invalid_choice': 'Unul dintre serviciile adiționale selectate nu este valid.',
                'invalid_list': 'Lista de servicii selectate nu este validă.',
            },
            'imagine': {
                'invalid_image': 'Fișierul încărcat nu este o imagine validă.',
                'invalid': 'Datele fișierului încărcat sunt invalide.',
            },
        }

    def clean_nume(self):
        val = (self.cleaned_data.get('nume') or '').strip()
        if len(val) < 3:
            raise forms.ValidationError('Denumirea produsului trebuie să conțină cel puțin 3 caractere.')
        if val.isdigit():
            raise forms.ValidationError('Denumirea produsului nu poate conține doar cifre.')
        return val

    def clean_descriere(self):
        val = (self.cleaned_data.get('descriere') or '').strip()
        if len(val) < 10:
            raise forms.ValidationError('Descrierea trebuie să conțină cel puțin 10 caractere.')
        return val

    def clean_pret_achizitie(self):
        val = self.cleaned_data.get('pret_achizitie')
        if val is not None:
            if val <= 0:
                raise forms.ValidationError('Prețul de achiziție trebuie să fie strict pozitiv.')
            if val > Decimal('30000'):
                raise forms.ValidationError('Prețul de achiziție nu poate depăși 30.000 RON.')
        return val

    def clean_adaos_procentual(self):
        val = self.cleaned_data.get('adaos_procentual')
        if val is not None:
            if val < Decimal('5'):
                raise forms.ValidationError('Adaosul comercial trebuie să fie de cel puțin 5%.')
            if val > Decimal('200'):
                raise forms.ValidationError('Adaosul comercial nu poate depăși 200%.')
        return val

    def clean_stoc(self):
        val = self.cleaned_data.get('stoc')
        if val is not None:
            if val < 0:
                raise forms.ValidationError('Stocul nu poate fi negativ.')
            if val > 1000:
                raise forms.ValidationError('Stocul inițial introdus nu poate depăși 1000 de bucăți.')
        return val

    def clean(self):
        cleaned_data = super().clean()

        pret_achizitie = cleaned_data.get('pret_achizitie')
        adaos = cleaned_data.get('adaos_procentual')
        if pret_achizitie is not None and adaos is not None:
            pret_final = (
                pret_achizitie * (Decimal('1') + adaos / Decimal('100'))
            ).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            if pret_final > Decimal('50000'):
                raise forms.ValidationError(
                    f'Prețul final calculat ({pret_final} RON) depășește limita maximă permisă de 50.000 RON. '
                    'Redu prețul de achiziție sau adaosul comercial.'
                )

        nume = cleaned_data.get('nume')
        descriere = cleaned_data.get('descriere')
        if nume and descriere and nume.strip().lower() == descriere.strip().lower():
            self.add_error('descriere', 'Descrierea nu poate fi identică cu denumirea produsului.')

        return cleaned_data
