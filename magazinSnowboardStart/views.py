from django.shortcuts import render
from django.http import HttpResponse, HttpResponseBadRequest
import datetime
from collections import Counter

from django.contrib import messages


DESCRIERE_PROIECT = "Bine ai venit la SnowBoard Shop! Suntem un magazin online specializat în echipamente de snowboard: plăci, legături, boots și accesorii de iarnă."

class Accesare:
    _id_counter = 1
    toate_accesarile = []

    def __init__(self, request):
        self.id = Accesare._id_counter
        Accesare._id_counter += 1
        self.ip_client = getattr(request, 'client_ip', 'Necunoscut')
        self.url = request.build_absolute_uri()
        self.path = request.path
        self.parametri = dict(request.GET.items()) if request.GET else {}
        self.data = datetime.datetime.now()

        
        Accesare.toate_accesarile.append(self)

    def lista_parametri(self):
        return [(k, v if v else None) for k, v in self.parametri.items()]

    def string_url(self):
        return self.url

    def pagina(self):
        return self.path

    def calculeaza_data(self, tip_format=""):
        zile_ro = ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"]
        luni_ro = ["", "Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie", "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"]
        ziua_sapt = zile_ro[self.data.weekday()]
        luna = luni_ro[self.data.month]
        ziua = self.data.day
        anul = self.data.year
        ora = self.data.strftime("%H:%M:%S")

        if tip_format == "zi":
            return f"{ziua} {luna} {anul}"
        elif tip_format == "timp":
            return ora
        else:
            return f"{ziua_sapt}, {ziua} {luna} {anul}, {ora}"

    def __str__(self):
        return (f"id: {self.id} | ip_client: {self.ip_client} | "
                f"string_url(): {self.string_url()} | pagina(): {self.pagina()} | "
                f"data: {self.calculeaza_data()} | lista_parametri(): {self.lista_parametri()}")





def index(request):
    accesare = Accesare(request)
    print(accesare)
    return HttpResponse(f"<p>{DESCRIERE_PROIECT}</p>")

def index(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'magazinSnowboardStart/index.html', {'descriere': DESCRIERE_PROIECT})

def despre(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'magazinSnowboardStart/despre.html')

def in_lucru(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'magazinSnowboardStart/in_lucru.html')

def istoric(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'magazinSnowboardStart/in_lucru.html')

def info(request):
    accesare = Accesare(request)
    print(accesare)
    
    param_data = request.GET.get('data', '')
    data_formatata = accesare.calculeaza_data(param_data)
    
    return render(request, 'magazinSnowboardStart/info.html', {'data_formatata': data_formatata})











def log_view(request):
    accesare_curenta = Accesare(request)
    print(accesare_curenta)
    
    lista = list(Accesare.toate_accesarile)
    mesaje_eroare = []
    

    if 'ultimele' in request.GET:
        val_ultimele = request.GET.get('ultimele')
        try:
            n = int(val_ultimele)
            k = len(lista)
            if n > k:
                mesaje_eroare.append(f"Exista doar {k} accesari fata de {n} accesari cerute")
            else:
                lista = lista[-n:]
        except ValueError:
            return HttpResponseBadRequest("<h1>Eroare: Parametrul 'ultimele' trebuie să fie un număr întreg!</h1>")


    if 'iduri' in request.GET:
        raw_iduri = request.GET.getlist('iduri')
        ids_selectate = []
        for item in raw_iduri:
            for bucata in item.split(','):
                bucata = bucata.strip()
                if bucata.isdigit():
                    ids_selectate.append(int(bucata))
        
        dubluri = request.GET.get('dubluri', 'false').lower() == 'true'
        if not dubluri:
            vazute = set()
            ids_unice = []
            for item in ids_selectate:
                if item not in vazute:
                    vazute.add(item)
                    ids_unice.append(item)
            ids_selectate = ids_unice

        dict_acc = {acc.id: acc for acc in Accesare.toate_accesarile}
        lista = [dict_acc[i] for i in ids_selectate if i in dict_acc]


    param_tabel = request.GET.get('tabel', None)
    show_tabel = param_tabel is not None
    cols = []
    randuri_tabel = []
    
    if show_tabel:
        toate_prop = ['id', 'ip_client', 'url', 'pagina', 'data', 'parametri']
        if param_tabel == 'tot':
            cols = toate_prop
        else:
            cols = [c.strip() for c in param_tabel.split(',') if c.strip() in toate_prop]

        for acc in lista:
            rand = []
            for c in cols:
                if c == 'id': val = acc.id
                elif c == 'ip_client': val = acc.ip_client
                elif c == 'url': val = acc.url
                elif c == 'pagina': val = acc.pagina()
                elif c == 'data': val = acc.calculeaza_data()
                elif c == 'parametri': val = acc.lista_parametri()
                else: val = ""
                rand.append(val)
            randuri_tabel.append(rand)


    frecvente = Counter(acc.pagina() for acc in Accesare.toate_accesarile)
    pagina_min = min(frecvente, key=frecvente.get) if frecvente else None
    pagina_max = max(frecvente, key=frecvente.get) if frecvente else None

    context = {
        'lista': lista,
        'mesaje_eroare': mesaje_eroare,
        'nr_parametri': len(request.GET),
        'nume_parametri': ", ".join(request.GET.keys()) if request.GET else "Niciunul",
        'mod_accesari': request.GET.get('accesari', ''),
        'total_accesari': len(Accesare.toate_accesarile),
        'show_tabel': show_tabel,
        'cols': cols,
        'randuri_tabel': randuri_tabel,
        'pagina_min': pagina_min,
        'min_hits': frecvente[pagina_min] if pagina_min else 0,
        'pagina_max': pagina_max,
        'max_hits': frecvente[pagina_max] if pagina_max else 0,
    }

    return render(request, 'magazinSnowboardStart/log.html', context)


def detalii_accesare(request, id_accesare):
    accesare_curenta = Accesare(request)
    print(accesare_curenta)
    
    id_num = int(id_accesare)
    acc = next((a for a in Accesare.toate_accesarile if a.id == id_num), None)
    
    if not acc:
        return HttpResponseBadRequest(f"<h1>Eroare: Accesarea cu ID-ul {id_num} nu există!</h1>")
        
    html = f"""
    <html><head><title>Accesare #{acc.id}</title></head>
    <body>
        <h1>Detalii Accesare #{acc.id}</h1>
        <ul>
            <li><b>ID:</b> {acc.id}</li>
            <li><b>IP Client:</b> {acc.ip_client}</li>
            <li><b>URL:</b> {acc.url}</li>
            <li><b>Pagina:</b> {acc.pagina()}</li>
            <li><b>Data și Ora:</b> {acc.calculeaza_data()} ({acc.data.strftime('%H:%M:%S')})</li>
            <li><b>Lista Parametri:</b> {acc.lista_parametri()}</li>
        </ul>
        <a href="/log">Înapoi la Log</a>
    </body></html>
    """
    return HttpResponse(html)


from django.core.mail import send_mail
from django.http import HttpResponse
from django.conf import settings

def trimite_email_test(request):
    send_mail(
        subject='Bun venit la Magazin Snowboard!',
        message='Salut! Contul tău a fost înregistrat cu succes.',
        html_message='<h1>Salut!</h1><p>Contul tău la <strong>Magazin Snowboard</strong> a fost creat.</p>',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=['destinatar@gmail.com'],
        fail_silently=False,
    )
    return HttpResponse("E-mailul a fost trimis!")



def verificare_permisiuni(request):
    rezultate = []

    if request.user.is_authenticated:
        if request.user.has_perm('magazinSnowboardStart.change_produs'):
            rezultate.append({
                'text': "Confirmare: Ai permisiunea de a modifica produse (provenită din grup).",
                'ok': True
            })
        else:
            rezultate.append({
                'text': "Lipsă permisiune: NU ai dreptul de a modifica produse (change_produs).",
                'ok': False
            })

        if request.user.has_perm('magazinSnowboardStart.add_produs'):
            rezultate.append({
                'text': "Confirmare: Ai permisiunea proprie de a adăuga produse (add_produs).",
                'ok': True
            })
        else:
            rezultate.append({
                'text': "Lipsă permisiune: NU ai dreptul de a adăuga produse (add_produs).",
                'ok': False
            })

        if request.user.has_perm('magazinSnowboardStart.delete_produs'):
            rezultate.append({
                'text': "Confirmare: Ai permisiunea proprie de a șterge produse (delete_produs).",
                'ok': True
            })
        else:
            rezultate.append({
                'text': "Lipsă permisiune: NU ai dreptul de a șterge produse (delete_produs).",
                'ok': False
            })
    else:
        rezultate.append({
            'text': "Nu ești autentificat. Autentifică-te pentru a verifica permisiunile.",
            'ok': False
        })

    context = {
        'rezultate_permisiuni': rezultate,
        'toate_permisiunile': request.user.get_all_permissions() if request.user.is_authenticated else [],
    }
    return render(request, 'magazinSnowboardStart/verificare_permisiuni.html', context)



import os
import logging
from django.http import HttpResponse
from django.template.loader import render_to_string

os.add_dll_directory(r"C:\Program Files\GTK3-Runtime Win64\bin")
from weasyprint import HTML

logger = logging.getLogger(__name__)


def pdf_generare(request):
    try:
        cod_html = render_to_string("magazinSnowboardStart/template.html", {"mesaj": "Buna ziua"})
        html = HTML(string=cod_html)
        print(cod_html)

        pdf_bytes = html.write_pdf()
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'inline; filename="buna_ziua.pdf"'
        return response
    except Exception as e:
        print(f"Eroare: {e}")
        logger.error("Eroare")
        return HttpResponse(f"Eroare la generarea PDF-ului: {e}", status=500)













#LAB 4 TASK 2


from .models import Produs

def lista_produse(request):
    produse = Produs.objects.select_related('categorie', 'brand').all()
    return render(request, 'magazinSnowboardStart/produse.html', {'produse': produse})





from django.shortcuts import get_object_or_404, render
from .models import Produs

def detaliu_produs(request, id):
    produs = get_object_or_404(
        Produs.objects.select_related('brand', 'categorie', 'raion').prefetch_related('servicii'),
        id=id
    )
    messages.debug(request, f'A fost încărcat produsul ID={produs.id} cu {produs.servicii.count()} servicii adiționale.')
    if produs.stoc == 0:
        messages.warning(request, 'Acest produs are stocul epuizat momentan.')
    if not produs.este_activ:
        messages.error(request, 'Acest produs este momentan inactiv și nu poate fi comandat.')


    if produs.este_activ and produs.stoc > 0:
        messages.success(request, 'Produsul este disponibil în stoc și poate fi comandat.')

    return render(request, 'magazinSnowboardStart/detaliu_produs.html', {'produs': produs})







from .models import Produs, ServiciuAditional


from django.core.paginator import Paginator



def lista_produse(request):
    produse = Produs.objects.select_related('categorie', 'brand').all()

    sort = request.GET.get('sort', '')
    doar_stoc = request.GET.get('stoc', '')
    serviciu_id = request.GET.get('serviciu', '')

    serviciu_selectat = None
    if serviciu_id.isdigit():
        serviciu_selectat = int(serviciu_id)
        produse = produse.filter(servicii__id=serviciu_selectat).distinct()

    if doar_stoc == '1':
        produse = produse.filter(stoc__gt=0)

    if sort == 'a':
        produse = produse.order_by('pret')
    elif sort == 'd':
        produse = produse.order_by('-pret')
    else:
        produse = produse.order_by('id')

    paginator = Paginator(produse, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    params = request.GET.copy()
    params.pop('page', None)
    query_string = params.urlencode()

    servicii = ServiciuAditional.objects.all()

    context = {
        'produse': page_obj,
        'query_string': query_string,
        'servicii': servicii,
        'sort': sort,
        'doar_stoc': doar_stoc,
        'serviciu_selectat': serviciu_selectat,
    }

    messages.debug(request, f'Query produse: sort={sort or "implicit"}, stoc={doar_stoc or "toate"}, serviciu={serviciu_selectat or "toate"}, pagina={page_obj.number}.')
    
    if sort or doar_stoc == '1' or serviciu_selectat:
        messages.info(request, f'Sunt afișate {paginator.count} produse conform filtrelor și sortării active.')
    
    if paginator.count == 0:
        messages.warning(request, 'Nu a fost găsit niciun produs pentru filtrele selectate.')
    elif request.GET.get('page') and not request.GET.get('page').isdigit():
        messages.error(request, 'Numărul paginii din URL nu este valid; a fost încărcată prima pagină.')

    
    return render(request, 'magazinSnowboardStart/produse.html', context)



from .models import Categorie, Produs, ServiciuAditional


def lista_categorii(request):
    categorii = Categorie.objects.all().order_by('id')
    produse = Produs.objects.select_related('categorie', 'brand').all()

    grupate = {c.id: [] for c in categorii}
    for produs in produse:
        if produs.categorie_id in grupate:
            grupate[produs.categorie_id].append(produs)

    categorii_cu_produse = [
        {'categorie': c, 'produse': grupate[c.id]}
        for c in categorii
    ]

    messages.info(request, f'Catalogul conține {len(categorii_cu_produse)} categorii disponibile.')

    return render(
        request,
        'magazinSnowboardStart/categorii.html',
        {'categorii_cu_produse': categorii_cu_produse},
    )


def produse_categorie(request, id):
    categorie = get_object_or_404(Categorie, id=id)
    produse = Produs.objects.select_related('categorie', 'brand').filter(categorie=categorie)

    sort = request.GET.get('sort', '')
    doar_stoc = request.GET.get('stoc', '')
    serviciu_id = request.GET.get('serviciu', '')

    serviciu_selectat = None
    if serviciu_id.isdigit():
        serviciu_selectat = int(serviciu_id)
        produse = produse.filter(servicii__id=serviciu_selectat).distinct()

    if doar_stoc == '1':
        produse = produse.filter(stoc__gt=0)

    if sort == 'a':
        produse = produse.order_by('pret')
    elif sort == 'd':
        produse = produse.order_by('-pret')
    else:
        produse = produse.order_by('id')

    paginator = Paginator(produse, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    params = request.GET.copy()
    params.pop('page', None)
    query_string = params.urlencode()

    servicii = ServiciuAditional.objects.all()

    context = {
        'produse': page_obj,
        'query_string': query_string,
        'servicii': servicii,
        'sort': sort,
        'doar_stoc': doar_stoc,
        'serviciu_selectat': serviciu_selectat,
        'categorie_curenta': categorie,
    }

    messages.success(request, f'Au fost încărcate produsele din categoria „{categorie}”.')

    return render(request, 'magazinSnowboardStart/produse.html', context)








from django.db.models import Q
from .forms import ProdusFilterForm


def _proceseaza_lista_produse(request, categorie_fixa=None):
    produse = Produs.objects.select_related('categorie', 'brand', 'raion').all()
    if categorie_fixa is not None:
        produse = produse.filter(categorie=categorie_fixa)

    sort = request.GET.get('sort', '')
    per_page = 6
    coloane = 3

    if request.GET:
        data = request.GET.copy()
        if categorie_fixa is not None:
            categorie_param = request.GET.get('categorie')
            if categorie_param is not None and categorie_param != str(categorie_fixa.id):
                messages.error(
                    request,
                    'Atenție: Valoarea categoriei din formular a fost modificată neautorizat. '
                    'A fost păstrată filtrarea pe categoria curentă.',
                )
            data['categorie'] = str(categorie_fixa.id)
        data.setdefault('produse_pe_pagina', '6')
        data.setdefault('coloane', '3')
        form = ProdusFilterForm(data, categorie_fixa=categorie_fixa)

        if form.is_valid():
            cd = form.cleaned_data
            if cd.get('nume'):
                produse = produse.filter(nume__icontains=cd['nume'])
            if cd.get('descriere'):
                produse = produse.filter(descriere__icontains=cd['descriere'])
            if cd.get('brand'):
                produse = produse.filter(brand=cd['brand'])
            if cd.get('raion'):
                produse = produse.filter(raion=cd['raion'])
            if categorie_fixa is None and cd.get('categorie'):
                produse = produse.filter(categorie=cd['categorie'])
            if cd.get('servicii'):
                produse = produse.filter(servicii__in=cd['servicii']).distinct()
            if cd.get('pret_min') is not None:
                produse = produse.filter(pret__gte=cd['pret_min'])
            if cd.get('pret_max') is not None:
                produse = produse.filter(pret__lte=cd['pret_max'])
            if cd.get('stoc_min') is not None:
                produse = produse.filter(stoc__gte=cd['stoc_min'])
            if cd.get('stoc_max') is not None:
                produse = produse.filter(stoc__lte=cd['stoc_max'])
            if cd.get('este_activ') == '1':
                produse = produse.filter(este_activ=True)
            elif cd.get('este_activ') == '0':
                produse = produse.filter(este_activ=False)
            if cd.get('are_imagine') == '1':
                produse = produse.exclude(Q(imagine='') | Q(imagine__isnull=True))
            elif cd.get('are_imagine') == '0':
                produse = produse.filter(Q(imagine='') | Q(imagine__isnull=True))
            if cd.get('data_adaugare_min'):
                produse = produse.filter(data_adaugare__gte=cd['data_adaugare_min'])
            if cd.get('data_adaugare_max'):
                produse = produse.filter(data_adaugare__lte=cd['data_adaugare_max'])

            per_page = int(cd.get('produse_pe_pagina') or 6)
            coloane = int(cd.get('coloane') or 3)

            per_page_anterior = request.session.get('per_page')
            if 'produse_pe_pagina' in request.GET and per_page_anterior is not None and per_page_anterior != per_page:
                messages.warning(
                    request,
                    f'Ai schimbat numărul de produse pe pagină de la {per_page_anterior} la {per_page}. '
                    'Este posibil să fi sărit peste unele produse sau să revezi produse deja vizualizate.',
                )
            request.session['per_page'] = per_page
        else:
            messages.error(request, 'Există erori în formularul de filtrare. Verifică mesajele afișate sub câmpuri.')
    else:
        initial = {'produse_pe_pagina': '6', 'coloane': '3'}
        if categorie_fixa is not None:
            initial['categorie'] = categorie_fixa.id
        form = ProdusFilterForm(initial=initial, categorie_fixa=categorie_fixa)
        request.session.setdefault('per_page', 6)

    if sort == 'a':
        produse = produse.order_by('pret')
    elif sort == 'd':
        produse = produse.order_by('-pret')
    else:
        produse = produse.order_by('id')

    paginator = Paginator(produse, per_page)
    page_param = request.GET.get('page')
    page_obj = paginator.get_page(page_param)

    params = request.GET.copy()
    params.pop('page', None)
    query_string = params.urlencode()

    messages.debug(
        request,
        f'Query produse: sort={sort or "implicit"}, per_page={per_page}, coloane={coloane}, pagina={page_obj.number}.',
    )
    if request.GET:
        messages.info(request, f'Sunt afișate {paginator.count} produse conform criteriilor curente.')
    if paginator.count == 0:
        messages.warning(request, 'Nu a fost găsit niciun produs pentru filtrele selectate.')
    if page_param and not page_param.isdigit():
        messages.error(request, 'Numărul paginii din URL nu este valid; a fost încărcată prima pagină.')

    context = {
        'produse': page_obj,
        'form': form,
        'coloane': coloane,
        'query_string': query_string,
        'sort': sort,
        'categorie_curenta': categorie_fixa,
    }
    return render(request, 'magazinSnowboardStart/produse.html', context)


def lista_produse(request):
    return _proceseaza_lista_produse(request, categorie_fixa=None)


def produse_categorie(request, id):
    categorie = get_object_or_404(Categorie, id=id)
    messages.success(request, f'Au fost încărcate produsele din categoria „{categorie}”.')
    return _proceseaza_lista_produse(request, categorie_fixa=categorie)

















import json
import os
import time
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect
from django.utils import timezone
from .forms import (
    ContactForm,
    calculeaza_varsta_ani_luni,
    genereaza_cod_cerere,
    proceseaza_mesaj_html,
)
from .models import Departament, TipMesaj


def asigura_folder_departament(slug_departament):
    baza_mesaje = os.path.join(settings.BASE_DIR, 'magazinSnowboardStart', 'Mesaje_nerezolvate')
    try:
        os.stat(baza_mesaje)
    except FileNotFoundError:
        os.mkdir(baza_mesaje)

    for dep in Departament.objects.all():
        cale_dep = os.path.join(baza_mesaje, dep.slug)
        try:
            os.stat(cale_dep)
        except FileNotFoundError:
            os.mkdir(cale_dep)

    cale_tinta = os.path.join(baza_mesaje, slug_departament)
    try:
        os.stat(cale_tinta)
    except FileNotFoundError:
        os.mkdir(cale_tinta)
    return cale_tinta


def contact(request):
    tipuri = TipMesaj.objects.prefetch_related('departamente').all()
    mapare_departamente = {
        tip.cod: [{'slug': d.slug, 'nume': d.nume} for d in tip.departamente.all()]
        for tip in tipuri
    }

    if request.method == 'POST':
        form = ContactForm(request.POST, request.FILES)
        if form.is_valid():
            cd = form.cleaned_data
            tip_obj = TipMesaj.objects.get(cod=cd['tip_mesaj'])
            dep_obj = Departament.objects.get(slug=cd['departament'])

            # varsta
            ani, luni = calculeaza_varsta_ani_luni(cd['data_nasterii'])
            text_ani = '1 an' if ani == 1 else f'{ani} ani'
            text_luni = '1 lună' if luni == 1 else f'{luni} luni'
            varsta_text = f'{text_ani} și {text_luni}'

            # msj html majuscule terminatori
            mesaj_html = proceseaza_mesaj_html(cd['mesaj'])

            # urgenta zile
            este_urgent = cd['minim_zile_asteptare'] == tip_obj.minim_zile

            # fisier atasat salvare
            atasamente_dir = os.path.join(settings.MEDIA_ROOT, 'mesaje_atasamente')
            try:
                os.stat(atasamente_dir)
            except FileNotFoundError:
                os.makedirs(atasamente_dir)
            fs = FileSystemStorage(
                location=atasamente_dir,
                base_url=f'{settings.MEDIA_URL}mesaje_atasamente/',
            )

            date_json = {}
            for nume_camp, valoare in cd.items():
                if nume_camp in ('confirmare_email', 'data_nasterii', 'mesaj'):
                    continue
                if nume_camp.startswith('imagine_'):
                    if valoare:
                        nume_salvat = fs.save(valoare.name, valoare)
                        date_json[nume_camp] = fs.url(nume_salvat)
                    else:
                        date_json[nume_camp] = None
                else:
                    date_json[nume_camp] = valoare

            date_json['varsta'] = varsta_text
            date_json['mesaj'] = mesaj_html
            date_json['urgent'] = este_urgent

            x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
            date_json['ip'] = (
                x_forwarded.split(',')[0].strip()
                if x_forwarded
                else request.META.get('REMOTE_ADDR', '')
            )
            date_json['data_ora_sosire'] = timezone.localtime().strftime('%Y-%m-%d %H:%M:%S')

            folder_dep = asigura_folder_departament(dep_obj.slug)
            timestamp = int(time.time())
            sufix_urgent = '_urgent' if este_urgent else ''
            nume_fisier = f'mesaj_{timestamp}{sufix_urgent}.json'
            cale_fisier = os.path.join(folder_dep, nume_fisier)

            with open(cale_fisier, 'w', encoding='utf-8') as f:
                json.dump(date_json, f, ensure_ascii=False, indent=4)

            messages.success(
                request,
                f'Mesajul tău către „{dep_obj.nume}” a fost salvat cu succes ({nume_fisier}).',
            )
            if este_urgent:
                messages.warning(
                    request,
                    'Mesajul a fost marcat ca URGENT deoarece ai ales numărul minim de zile de așteptare.',
                )
            return redirect('contact')
        else:
            messages.error(request, 'Există erori în formularul de contact. Verifică mesajele roșii de sub câmpuri.')
    else:
        form = ContactForm(initial={'cod_cerere': genereaza_cod_cerere()})

    return render(
        request,
        'magazinSnowboardStart/contact.html',
        {
            'form': form,
            'mapare_departamente': mapare_departamente,
        },
    )







from datetime import datetime


def _parseaza_nr_optional(valoare):
    if valoare is None:
        return None, False
    text = str(valoare).strip()
    if text == '':
        return None, False
    if text.isdigit():
        return int(text), False
    return None, True


def mesaje(request, departament=None, an=None, luna=None, zi=None):
    departamente = Departament.objects.all()
    tipuri_map = {t.cod: t.nume for t in TipMesaj.objects.all()}

    dep_slug = (departament or request.GET.get('departament', '')).strip()
    an_raw = an if an is not None else request.GET.get('an', '')
    luna_raw = luna if luna is not None else request.GET.get('luna', '')
    zi_raw = zi if zi is not None else request.GET.get('zi', '')

    an_val, an_invalid = _parseaza_nr_optional(an_raw)
    luna_val, luna_invalid = _parseaza_nr_optional(luna_raw)
    zi_val, zi_invalid = _parseaza_nr_optional(zi_raw)

    dep_obj = None
    eroare_filtru = False

    if dep_slug:
        dep_obj = Departament.objects.filter(slug=dep_slug).first()
        if not dep_obj:
            messages.error(request, f'Departamentul „{dep_slug}” nu există.')
            eroare_filtru = True

    if an_invalid or luna_invalid or zi_invalid:
        messages.error(request, 'Parametrii de dată (an, lună, zi) trebuie să fie numere întregi.')
        eroare_filtru = True
    elif zi_val is not None and (luna_val is None or an_val is None):
        messages.error(request, 'Pentru filtrarea după zi trebuie să completezi și anul și luna.')
        eroare_filtru = True
    elif luna_val is not None and an_val is None:
        messages.error(request, 'Pentru filtrarea după lună trebuie să completezi și anul.')
        eroare_filtru = True
    elif luna_val is not None and not (1 <= luna_val <= 12):
        messages.error(request, 'Luna trebuie să fie între 1 și 12.')
        eroare_filtru = True
    elif zi_val is not None and not (1 <= zi_val <= 31):
        messages.error(request, 'Ziua trebuie să fie între 1 și 31.')
        eroare_filtru = True
    elif an_val is not None and luna_val is not None and zi_val is not None:
        try:
            datetime(an_val, luna_val, zi_val)
        except ValueError:
            messages.error(request, 'Data introdusă nu este o dată calendaristică validă.')
            eroare_filtru = True

    mesaje_lista = []
    if dep_obj and not eroare_filtru:
        folder_dep = asigura_folder_departament(dep_obj.slug)
        for nume_fisier in os.listdir(folder_dep):
            if not nume_fisier.endswith('.json'):
                continue
            cale_fisier = os.path.join(folder_dep, nume_fisier)
            try:
                with open(cale_fisier, 'r', encoding='utf-8') as f:
                    continut = json.load(f)
            except (json.JSONDecodeError, OSError):
                continue

            data_str = continut.get('data_ora_sosire', '')
            try:
                data_msg = datetime.strptime(data_str, '%Y-%m-%d %H:%M:%S')
            except (ValueError, TypeError):
                continue

            if an_val is not None and data_msg.year != an_val:
                continue
            if luna_val is not None and data_msg.month != luna_val:
                continue
            if zi_val is not None and data_msg.day != zi_val:
                continue

            campuri = []
            for cheie, valoare in continut.items():
                if cheie == 'mesaj':
                    campuri.append({'cheie': cheie, 'valoare': valoare, 'tip': 'html'})
                elif isinstance(valoare, bool):
                    campuri.append({'cheie': cheie, 'valoare': 'Da' if valoare else 'Nu', 'tip': 'text'})
                elif valoare is None or valoare == '':
                    campuri.append({'cheie': cheie, 'valoare': '—', 'tip': 'gol'})
                elif isinstance(valoare, str) and valoare.startswith(settings.MEDIA_URL):
                    campuri.append({'cheie': cheie, 'valoare': valoare, 'tip': 'imagine'})
                else:
                    campuri.append({'cheie': cheie, 'valoare': valoare, 'tip': 'text'})

            tip_cod = str(continut.get('tip_mesaj', '')).strip().lower()
            tip_clase_valide = {'reclamatie', 'intrebare', 'review', 'cerere', 'programare'}
            tip_clasa = tip_cod if tip_cod in tip_clase_valide else 'altele'

            mesaje_lista.append({
                'nume_fisier': nume_fisier,
                'data_sort': data_msg,
                'tip_clasa': tip_clasa,
                'tip_nume': tipuri_map.get(tip_cod, tip_cod.capitalize() or 'Necunoscut'),
                'urgent': bool(continut.get('urgent', False)),
                'campuri': campuri,
            })

        mesaje_lista.sort(key=lambda m: (m['data_sort'], m['nume_fisier']), reverse=True)

        if mesaje_lista:
            messages.info(request, f'Au fost găsite {len(mesaje_lista)} mesaje pentru departamentul „{dep_obj.nume}”.')
        else:
            messages.warning(request, 'Nu există mesaje care să corespundă filtrelor selectate.')
    elif not dep_slug and not eroare_filtru:
        messages.info(request, 'Selectează un departament (și opțional anul, luna sau ziua) pentru a vizualiza mesajele.')

    context = {
        'departamente': departamente,
        'departament_selectat': dep_obj.slug if dep_obj else dep_slug,
        'departament_obj': dep_obj,
        'an': '' if an_val is None else an_val,
        'luna': '' if luna_val is None else luna_val,
        'zi': '' if zi_val is None else zi_val,
        'mesaje_lista': mesaje_lista,
    }
    return render(request, 'magazinSnowboardStart/mesaje.html', context)







from decimal import Decimal, ROUND_HALF_UP
from .forms import ProdusModelForm

def adauga_produs(request):
    if request.method == 'POST':
        form = ProdusModelForm(request.POST, request.FILES)
        if form.is_valid():
            produs = form.save(commit=False)

            pret_achizitie = form.cleaned_data['pret_achizitie']
            adaos = form.cleaned_data['adaos_procentual']
            produs.pret = (
                pret_achizitie * (Decimal('1') + adaos / Decimal('100'))
            ).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

            produs.save()
            form.save_m2m()

            messages.debug(
                request,
                f'Preț calculat pentru „{produs.nume}”: {pret_achizitie} RON + {adaos}% = {produs.pret} RON.',
            )
            messages.success(
                request,
                f'Produsul „{produs.nume}” a fost adăugat cu prețul final de {produs.pret} RON.',
            )
            return redirect('detaliu_produs', id=produs.id)
        else:
            messages.error(request, 'Formularul conține erori. Verifică mesajele roșii de sub câmpuri.')
    else:
        form = ProdusModelForm()

    return render(request, 'magazinSnowboardStart/adauga_produs.html', {'form': form})
