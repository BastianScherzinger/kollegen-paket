from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('dienstleistungen/', views.dienstleistungen, name='dienstleistungen'),
    path('ueber-uns/', views.ueber_uns, name='ueber_uns'),
    path('kontakt/', views.kontakt, name='kontakt'),  # redirects to /anfrage/
    path('anfrage/', views.anfrage, name='anfrage'),
    path('leistungen/', views.leistungen, name='leistungen'),
    path('impressum/', views.impressum, name='impressum'),
    path('datenschutz/', views.datenschutz, name='datenschutz'),
    path('agb/', views.agb, name='agb'),
    path('standorte/', views.standorte, name='standorte'),
    path('kooperationen/', views.kooperationen, name='kooperationen'),
    path('referenzen/', views.referenzen, name='referenzen'),
    # Preisrechner deaktiviert (Rümpelwerk-Logik, nicht angepasst für RTC-Service).
    # View + Template bleiben erhalten in apps/core/views.py + templates/preisangebot.html
    path('preisangebot/', views.preisangebot, name='preisangebot'),  # Preisrechner (wird bearbeitet)
]
