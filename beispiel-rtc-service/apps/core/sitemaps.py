from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class RTCServiceSitemap(Sitemap):
    protocol = 'https'

    pages = [
        ('core:home',            1.0,  'weekly'),
        ('core:dienstleistungen', 0.9, 'weekly'),
        ('core:anfrage',          0.9, 'monthly'),
        ('core:standorte',        0.8, 'monthly'),
        ('core:ueber_uns',        0.7, 'monthly'),
        ('core:kooperationen',    0.7, 'monthly'),
        ('core:referenzen',       0.8, 'monthly'),
        ('core:preisangebot',     0.8, 'monthly'),
        ('core:impressum',        0.3, 'yearly'),
        ('core:datenschutz',      0.3, 'yearly'),
        ('core:agb',              0.3, 'yearly'),
    ]

    def items(self):
        return self.pages

    def location(self, item):
        return reverse(item[0])

    def priority(self, item):
        return item[1]

    def changefreq(self, item):
        return item[2]
