from django.shortcuts import render
from django.http import HttpResponse, HttpResponseBadRequest
import datetime
from collections import Counter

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
    return render(request, 'index.html', {'descriere': DESCRIERE_PROIECT})

def despre(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'despre.html')

def in_lucru(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'in_lucru.html')

def istoric(request):
    accesare = Accesare(request)
    print(accesare)
    return render(request, 'in_lucru.html')

def info(request):
    accesare = Accesare(request)
    print(accesare)
    
    param_data = request.GET.get('data', '')
    data_formatata = accesare.calculeaza_data(param_data)
    
    return render(request, 'info.html', {'data_formatata': data_formatata})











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

    return render(request, 'log.html', context)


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
    return render(request, 'verificare_permisiuni.html', context)



import os
import logging
from django.http import HttpResponse
from django.template.loader import render_to_string

os.add_dll_directory(r"C:\Program Files\GTK3-Runtime Win64\bin")
from weasyprint import HTML

logger = logging.getLogger(__name__)


def pdf_generare(request):
    try:
        cod_html = render_to_string("template.html", {"mesaj": "Buna ziua"})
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

