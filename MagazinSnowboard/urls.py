"""
URL configuration for MagazinSnowboard project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, re_path
from magazinSnowboardStart import views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('info/', views.info, name='info'),
    path('despre/', views.despre, name='despre'),
    path('istoric/', views.istoric, name='istoric'),
    path('contact/', views.contact, name='contact'),
    path('cos_virtual/', views.in_lucru, name='cos_virtual'),
    path('log/', views.log_view, name='log'),
    re_path(r'^accesare(?P<id_accesare>\d+)/?$', views.detalii_accesare, name='detalii_accesare'),
    path('test-email/', views.trimite_email_test, name='test_email'),
    path('verificare-permisiuni/', views.verificare_permisiuni, name='verificare_permisiuni'),
    path('pdf_generare/', views.pdf_generare, name='pdf_generare'),
    path('produse/', views.lista_produse, name='produse'),
    path('produse/<int:id>/', views.detaliu_produs, name='detaliu_produs'),
    path('categorii/', views.lista_categorii, name='categorii'),
    path('categorii/<int:id>/', views.produse_categorie, name='produse_categorie'),
    path('mesaje/', views.mesaje, name='mesaje'),
    path('mesaje/<slug:departament>/<int:an>/', views.mesaje, name='mesaje_an'),
    path('mesaje/<slug:departament>/<int:an>/<int:luna>/', views.mesaje, name='mesaje_luna'),
    path('mesaje/<slug:departament>/<int:an>/<int:luna>/<int:zi>/', views.mesaje, name='mesaje_zi'),
    path('produse/adauga/', views.adauga_produs, name='adauga_produs'),





]



























from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
