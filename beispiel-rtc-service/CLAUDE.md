# RTC-Service — CLAUDE.md
# Vollständige Systemdokumentation für Claude Code

## Was dieses Projekt ist

Django-Firmenwebseite für **RTC-Service** (Technik, Installation, Modernisierung).
Geklont aus `firma_website` (Rümpelwerk Deutschland) und vollständig umgebaut.
Hosting: **Railway (PaaS)** via GitHub Auto-Deploy.

---

## Kontaktdaten der Firma

| Feld | Wert |
|------|------|
| Firma | RTC-Service |
| Adresse | Veilchenstraße 22, 68753 Waghäusel |
| Telefon | 0172 7528254 |
| E-Mail | info@rtcservice.de |
| Domain | rtcservice.de |
| Railway-URL | rtc-service-shop.up.railway.app |

---

## Tech-Stack

| Komponente | Details |
|---|---|
| Backend | Python 3.13 · Django 5.x |
| Datenbank | Neon PostgreSQL (Prod) · SQLite (lokal) |
| Static Files | WhiteNoise + CompressedManifestStaticFilesStorage |
| E-Mail | Resend HTTP API (kein SMTP — Railway blockiert Port 25/465/587) |
| Security | django-axes (10 Versuche → 1h Sperre) |
| Deploy | GitHub → Railway Auto-Deploy bei Push auf main |
| Worker | Gunicorn sync, 2 Worker, Timeout 120s |

---

## Projektstruktur

```
RTC-Service/
├── apps/
│   ├── core/           ← Haupt-App: Views, Models, Forms, Middleware
│   │   ├── views.py    ← Home, Anfrage, Impressum, robots.txt, Preisrechner
│   │   ├── models.py   ← Anfrage, PreisAngebot, PageVisit
│   │   ├── middleware.py ← SecurityHeadersMiddleware, RequestLoggingMiddleware
│   │   ├── apps.py     ← Reminder-Scheduler (Hintergrundthread)
│   │   └── sitemaps.py ← RTCServiceSitemap
│   ├── accounts/       ← Login/Logout (von firma_website übernommen)
│   └── dashboard/      ← Admin-Dashboard (von firma_website übernommen)
├── config/
│   ├── settings.py     ← Alle Einstellungen (eine Datei, keine Splits)
│   ├── urls.py         ← URL-Routing
│   └── wsgi.py         ← WSGI-Einstiegspunkt
├── templates/
│   ├── home.html       ← One-Page Landingpage (neu geschrieben)
│   ├── anfrage.html    ← Kontaktformular
│   ├── components/
│   │   ├── rw_nav.html   ← Navbar (Logo: rtc_logo.jpg)
│   │   ├── rw_footer.html ← Footer
│   │   ├── rw_seo.html   ← SEO Meta-Tags, Schema.org
│   │   └── rw_js.html    ← Shared JavaScript
│   └── errors/         ← 404, 500, lockout
├── static/
│   ├── css/ruempelwerk.css ← Haupt-CSS (RTC-Design: Rot #C00000, Weiß)
│   ├── images/
│   │   ├── rtc_logo.jpg    ← Firmenlogo
│   │   └── rtc_flyer.jpg   ← Flyer (als OG-Image)
│   └── js/main.js
├── start.sh            ← Railway Startskript (migrate → collectstatic → gunicorn)
├── railway.json        ← Railway-Konfiguration
├── Procfile            ← Fallback: "web: sh start.sh"
├── requirements.txt    ← Python-Abhängigkeiten
└── .env                ← Lokale ENV-Variablen (nicht in Git!)
```

---

## URLs / Seiten

| URL | View | Beschreibung |
|-----|------|-------------|
| `/` | `home` | One-Page Landingpage |
| `/dienstleistungen/` | `dienstleistungen` | Leistungsübersicht |
| `/ueber-uns/` | `ueber_uns` | Über uns |
| `/anfrage/` | `anfrage` | Kontaktformular (speichert in DB + E-Mail via Resend) |
| `/impressum/` | `impressum` | Impressum (Platzhalter, muss ausgefüllt werden!) |
| `/datenschutz/` | `datenschutz` | Datenschutzerklärung |
| `/agb/` | `agb` | AGB |
| `/preisangebot/` | `preisangebot` | Preisrechner (von Rümpelwerk, noch nicht RTC-angepasst!) |
| `/standorte/` | `standorte` | Standorte (von Rümpelwerk, noch nicht RTC-angepasst!) |
| `/sitemap.xml` | sitemap | Auto-generiert |
| `/robots.txt` | robots_txt | Auto-generiert |

---

## Railway ENV-Variablen (im Dashboard setzen)

```
SECRET_KEY          = [langer zufälliger Key]
DEBUG               = False
ALLOWED_HOSTS       = rtcservice.de,www.rtcservice.de,rtc-service-shop.up.railway.app
DATABASE_URL        = postgresql://... (Neon PostgreSQL)
RESEND_API_KEY      = re_... (für E-Mail-Versand)
DEFAULT_FROM_EMAIL  = info@rtcservice.de
ADMIN_EMAIL         = info@rtcservice.de
SITE_NAME           = RTC-Service
SITE_URL            = https://rtc-service-shop.up.railway.app (später: https://rtcservice.de)
```

---

## Railway Deploy-Prozess

```
git push → GitHub → Railway erkennt Push → Nixpacks baut Container
→ start.sh läuft:
  1. python manage.py migrate --no-input
  2. python manage.py collectstatic --no-input
  3. gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2
```

**WICHTIG:** `staticfiles/` ist in `.gitignore`. Railway baut das Verzeichnis
bei jedem Deploy neu via collectstatic. Lokal nach CSS-Änderungen:
`python manage.py collectstatic` ausführen.

---

## Design-System

| Token | Wert | Bedeutung |
|-------|------|-----------|
| `--rw-orange` | `#C00000` | Primärfarbe Rot |
| `--rw-orange-2` | `#8B0000` | Dunkelrot (Hover) |
| `--rw-bg` | `#ffffff` | Hintergrund Weiß |
| `--rw-bg-2` | `#f5f5f5` | Hintergrund Hellgrau |
| `--rw-text` | `#1A1A1A` | Textfarbe Anthrazit |
| `--rw-font-head` | Montserrat | Überschriften |
| `--rw-font-body` | Open Sans | Fließtext |

CSS-Variablen-Namen beginnen alle mit `--rw-` (aus Rümpelwerk-Basis).
Das ist verwirrend aber funktioniert — NICHT umbenennen ohne collectstatic neu.

---

## Was funktioniert ✅

- Railway-Deployment (Nixpacks + Gunicorn)
- Kontaktformular → speichert in PostgreSQL → E-Mail via Resend
- Alle SEO-Tags (OpenGraph, Schema.org LocalBusiness, FAQPage)
- Navbar mit Logo, Footer mit Kontaktdaten
- 8 Leistungs-Cards auf der Startseite
- Warum RTC, Ablauf, Referenzen-Grid, Kontakt-Sektion
- django-axes Brute-Force-Schutz am Admin-Login
- Honeypot-Schutz gegen Spam-Bots im Kontaktformular
- Rate-Limiting (15 Anfragen/Stunde pro IP)
- Sitemap + robots.txt
- HSTS, CSP, Security-Header-Middleware

---

## Was NOCH NICHT angepasst ist ⚠️

| Seite | Problem |
|-------|---------|
| `/preisangebot/` | ✅ Deaktiviert — redirectet zu `/anfrage/`. View+Template im Code erhalten. |
| `/standorte/` | Noch Rümpelwerk-Standorte (Leipzig, Magdeburg etc.) — muss auf Waghäusel |
| `/impressum/` | Inhabername fehlt noch — MUSS vor Go-Live ausgefüllt werden |
| `/datenschutz/` | Muss geprüft werden ob alle Pflichtangaben vorhanden sind |
| Referenz-Grid | Nur Platzhalter — echte Projektfotos einfügen |
| Logo-Alt-Text | Noch generisch — Firmenname eintragen |

---

## ⚠️ BEKANNTE SCHWACHSTELLEN & SICHERHEITSLÜCKEN

### 1. KRITISCH — Impressum unvollständig
- `/impressum/` hat keinen Inhabernamen
- **Rechtspflicht** nach § 5 TMG: Name des Verantwortlichen fehlt
- **Bußgeldrisiko** bis 50.000 €
- **Fix:** Inhabername + evtl. USt-ID in `templates/impressum.html` eintragen

### 2. KRITISCH — Preisrechner noch Rümpelwerk-Logik
- `/preisangebot/` berechnet Entrümpelungs-Preise (falsche Branche)
- Models `PreisAngebot` und der komplexe View sind noch Rümpelwerk-spezifisch
- Reminder-E-Mails an Kunden verweisen noch auf Rümpelwerk-Inhalte
- **Fix:** View komplett neu schreiben oder die Seite deaktivieren (`noindex`)

### 3. MITTEL — Reminder-E-Mails haben alten Branding-Text
- `apps/core/views.py` sendet E-Mails mit noch teils Rümpelwerk-spezifischen Texten
  (Entrümpelung, Richtangebot etc.)
- Nur relevant wenn RESEND_API_KEY gesetzt ist
- **Fix:** E-Mail-Templates in views.py auf RTC-Leistungen anpassen

### 4. MITTEL — SQLite im Lokalbetrieb ohne DATABASE_URL
- Ohne `DATABASE_URL` fällt Django auf SQLite zurück
- SQLite ist nicht thread-safe mit mehreren Gunicorn-Workern
- **Regel:** Lokal immer mit `DATABASE_URL` oder `--workers 1` testen

### 5. MITTEL — Keine RESEND_API_KEY → stille Fehler
- Ohne `RESEND_API_KEY` werden E-Mails nur geloggt, nicht gesendet
- Kunden erhalten keine Bestätigung, Admin keine Benachrichtigung
- Es gibt keine sichtbare Fehlermeldung für den Admin
- **Fix:** RESEND_API_KEY in Railway setzen und mit echtem Test prüfen

### 6. ✅ ERLEDIGT — PageVisit-Limit eingebaut
- Automatische Bereinigung: Einträge älter als 90 Tage werden gelöscht
- Läuft bei 2% der Requests (kein Cron nötig)
- Datenschutzrechtlich OK (IP anonymisiert)

### 7. NIEDRIG — Reminder-Scheduler startet in JEDEM Gunicorn-Worker
- Mit `--workers 2` laufen 2 Scheduler-Threads parallel
- Doppelte Reminder-E-Mails werden durch atomares DB-Update verhindert
  (`erinnerung_gesendet=True` wird mit `filter().update()` gesetzt)
- **Kein Bug** aber unnötiger Ressourcenverbrauch
- **Fix:** Nur in Worker-1 starten oder Celery verwenden

### 8. ✅ ERLEDIGT — CSS-Variablen umbenannt
- `ruempelwerk.css` → `rtc.css`
- Alle `--rw-*` → `--rtc-*` in CSS und allen Templates

### 9. ✅ ERLEDIGT — HSTS Preload deaktiviert
- `SECURE_HSTS_PRELOAD = False` gesetzt
- HSTS selbst (31536000s) ist weiterhin aktiv, nur Preload-Registrierung deaktiviert

### 10. INFO — Neon PostgreSQL Free Tier Limits
- Neon geht nach 5 Minuten Inaktivität in Sleep-Modus
- Erster Request nach Sleep dauert 3–10 Sekunden länger (Cold Start)
- `conn_health_checks=True` verhindert Fehler durch gecachte Verbindungen
- **Fix für Prod:** Neon Pro oder Railway eigene PostgreSQL verwenden

---

## Deployment-Checkliste vor Go-Live

- [ ] `impressum.html`: Inhabername + USt-ID eintragen
- [ ] `datenschutz.html`: Vollständige DSGVO-konforme Datenschutzerklärung
- [ ] `RESEND_API_KEY` in Railway setzen + E-Mail-Versand testen
- [ ] `SITE_URL=https://rtcservice.de` (nicht mehr Railway-URL)
- [ ] `ALLOWED_HOSTS` um `rtcservice.de,www.rtcservice.de` ergänzen
- [ ] Custom Domain in Railway konfigurieren (rtcservice.de)
- [ ] DNS-Einträge beim Domain-Registrar auf Railway zeigen
- [ ] Logo-Datei prüfen: `static/images/rtc_logo.jpg`
- [ ] Referenz-Bilder hochladen (ersetzt Platzhalter im Grid)
- [ ] `/preisangebot/` entweder anpassen oder per `noindex` verstecken
- [ ] Google Search Console einrichten (sitemap.xml einreichen)
- [ ] `/robots.txt` prüfen: enthält `Sitemap: https://rtcservice.de/sitemap.xml`

---

## Wie man lokal entwickelt

```bash
cd C:\Users\basti\Desktop\RTC-Service
.venv\Scripts\activate

# Mit DEBUG=True (Standard-Entwicklung)
python manage.py runserver

# Mit DEBUG=False (Railway simulieren)
$env:DEBUG="False"
$env:SECRET_KEY="test-key-local"
$env:ALLOWED_HOSTS="localhost,127.0.0.1"
python manage.py runserver --insecure  # --insecure = serviert static ohne WhiteNoise-Manifest

# Nach CSS/Bild-Änderungen
python manage.py collectstatic
```

---

## Was in dieser Sitzung gebaut/geändert wurde

1. **django-team** von 5 auf 10 Agenten erweitert (Railway, SEO, Conversion, UX/UI, Security)
2. `firma_website` → `RTC-Service` geklont und vollständig umgebaut:
   - Alle Rümpelwerk-Referenzen entfernt
   - Neuen SECRET_KEY generiert
   - CSS: Dark/Orange → Light/Rot (#C00000)
   - home.html: Komplette neue One-Page Landingpage
   - 8 RTC-Service Leistungen (Klima, Elektro, Brandmelde, etc.)
   - Logo (rtc_logo.jpg) + Flyer (rtc_flyer.jpg) eingebunden
   - SEO: LocalBusiness Schema, FAQ-Schema, OpenGraph komplett
   - Migration 0004 für neue LEISTUNG_CHOICES
   - GitHub: BastianScherzinger/rtc-service
3. Railway-Debugging:
   - Problem: `CompressedManifestStaticFilesStorage` + fehlende Manifest-Einträge
   - Problem: `rtcservice_logo.jpeg` (nicht existierende Datei) in 3 Templates
   - Problem: Encoding-Korruption in Templates durch PowerShell-Bulk-Replace
   - Finale Konfiguration: identisch mit `firma_website` (workers=2, SECURE_SSL_REDIRECT=True)

---

## Wichtige Befehle

```bash
# Neue Migration erstellen (nach Model-Änderung)
python manage.py makemigrations

# Django-System-Check
python manage.py check --deploy

# Static Files neu bauen
python manage.py collectstatic

# Superuser erstellen
python manage.py createsuperuser

# Reminder-E-Mails manuell auslösen
python manage.py send_rechner_reminders
```
---

## UPDATE 30.05.2026 - Sofort-Angebot / Preisrechner NEU

/preisangebot/ ist aktiv (kein Redirect). Komplett neu fuer RTC-Service gebaut.

Frontend templates/preisangebot.html - 4-Schritt-Wizard (reines JS, mobile-first):
1. Bereich (7 Kategorien)  2. Leistung (Basispreis)  3. Details (Mengen-Stepper m2,
   Privat/Gewerbe, Standard/Express +20%, Zusatzoptionen)  4. Angebot + E-Mail-Formular.
- Preisdaten stehen NUR im JS-Array SERVICES (pn=min, px=max). Preise dort pflegen.
- Sticky Progress-Bar oben, Live-Preis in-flow (KEINE fixed Bottom-Bar -> kein Overlap).
- Weiter/Zurueck-Buttons, kein Auto-Advance.

Backend apps/core/views.py -> preisangebot:
- POST(JSON): name, email, leistung_label, groesse_label, pmin, pmax + Honeypot website.
- Speichert in PreisAngebot, Admin-Mail via Resend (Daemon-Thread). Rate-Limit 20/h.
- Frontend berechnet Preis, Backend speichert nur.

Getestet: GET 200, POST 200 {ok:true}, DB-Save ok, alle Seiten 200. Gepusht origin/main.

Preis-Eckdaten (BaWue 2026, Richtwerte):
- Klima Split 900-2100, Multi-Split 2200-6200 | Wallbox 750-1400
- Wohnung Elektro komplett 3200-13000 | Einbruchmeldeanlage 1600-4800
- Video 2-3 Kameras 750-1900, 7-12 Kameras 4500-11000
- Waermepumpe 9500-24000 | Badsanierung 5000-18000
- Maler 150-350/10m2 | Komplettrenovierung 200-420/m2 | Kuehlzelle 5500-28000
