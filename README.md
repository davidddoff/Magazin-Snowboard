# MagazinSnowboard 🏂

Aplicație web dezvoltată în **Django** și **PostgreSQL** pentru gestionarea unui magazin de echipamente și servicii de snowboard. Proiectul acoperă proiectarea unei baze de date relaționale în Forma Normală 3 (FN3), personalizarea panoului de administrare și implementarea unor mecanisme avansate de backend (middleware, semnale, generare PDF și task-uri programate).

## 🛠️ Tehnologii utilizate

* **Backend:** Python 3, Django
* **Bază de date:** PostgreSQL (`psycopg`)
* **Generare documente:** WeasyPrint (GTK3)
* **Procesare imagini:** Pillow (`ImageField`)
* **Task-uri programate:** `schedule` (Django Management Commands)
* **Frontend:** HTML5, CSS3, Django Templates

## 🗄️ Arhitectura bazei de date (FN3)

Schema bazei de date este proiectată conform regulilor **Formei Normale 3** (fără dependențe parțiale, tranzitive sau atribute derivate) și include 6 entități interconectate:

* **`Produs`** — entitatea centrală (plăci de snowboard, specificații, preț, stoc, imagini).
* **`Categorie`** — clasificarea produselor după stil și nivel recomandat (relație `1:N`).
* **`Brand`** — producătorii echipamentelor și datele acestora (relație `1:N`).
* **`SediuCompanie`** — punctele fizice ale magazinului.
* **`Raion`** — entitate slabă identificată prin sediu și număr de raion (relație identificatoare `1:N`).
* **`ServiciuAditional`** — servicii extra (ex: ceruire, ascuțire canturi, montaj legături) asociate produselor printr-o relație `M:N`.

La nivel de modele sunt implementate constrângeri de integritate direct în PostgreSQL (`CheckConstraint`), indecși pentru optimizarea interogărilor (`db_index=True`), validări prin `choices` și mesaje de eroare personalizate.

## ⚙️ Funcționalități implementate

* **Panou Django Admin personalizat:** Administrare completă pentru toate cele 6 modele, cu afișare lizibilă (`__str__`), denumiri corecte la plural (`verbose_name_plural`), filtrare și căutare.
* **Middleware de detectare IP (`IPMiddleware`):** Interceptează fiecare cerere HTTP, extrage adresa IP a clientului (`HTTP_X_FORWARDED_FOR` / `REMOTE_ADDR`), o atașează obiectului `request` și o înregistrează în istoricul de accesări (`/log`).
* **Generare dinamică PDF (`/pdf_generare/`):** Randează șabloane HTML în documente PDF direct în browser folosind `WeasyPrint`.
* **Semnale Django (`signals.py`):** Utilizează semnalul `post_save` (activat prin `apps.py`) pentru a monitoriza și afișa în timp real adăugarea sau modificarea produselor în baza de date.
* **Scheduler de task-uri:** Comandă custom Django (`python manage.py ruleaza_taskuri`) pentru execuția periodică a sarcinilor în fundal.

## 🚀 Instalare și rulare locală

1. **Clonează repository-ul și activează mediul virtual:**
   ```bash
   git clone [https://github.com/](https://github.com/)<utilizator>/MagazinSnowboard.git
   cd MagazinSnowboard
   python -m venv venv
   .\venv\Scripts\Activate.ps1
