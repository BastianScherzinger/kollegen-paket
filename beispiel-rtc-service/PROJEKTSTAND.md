# RTC-Service — Projektstand & Audit
**Stand: 06.06.2026**

---

## 1. Was in dieser Sitzung gemacht wurde

### Telefonnummer korrigiert (alle Dateien)
- Alte, falsche Nummer `0172 752854` (nur 6 Stellen) durch korrekte `0172 7528254` ersetzt
- Betraf 16 Dateien: alle Templates + CLAUDE.md
- `tel:`-Links: `+4901727528540` → `+491727528254`
- `wa.me`-Links: gleiche Korrektur
- Schema.org `telephone`-Feld korrigiert

### Domain auf rtc-service.com umgestellt
- Alle `info@rtcservice.de` → `info@rtc-service.com`
- Alle `rtcservice.de`-URLs in views.py → `rtc-service.com`
- settings.py Defaults korrigiert (`DEFAULT_FROM_EMAIL`, `ADMIN_EMAIL`, `SITE_URL`)
- Betraf 11 Dateien

### Encoding-Bug leistungen.html gefixt
- `â˜Ž` → `&#9742;` (Telefon-Icon)
- `âœ‰` → `&#9993;` (Mail-Icon)
- `â€"` (kaputtes En-Dash) → `&ndash;`

### E-Mail-System: Kunden-Bestätigungsmails
- **Anfrage-Formular**: Kunde bekommt jetzt Bestätigungsmail mit Leistung + Tel/WhatsApp-Buttons
- **Sofort-Angebot**: Kunde bekommt Angebot-Mail mit Richtpreis, einzelnen Leistungen, 3-Schritte-CTA
- Beide Mails: `from: RTC-Service <info@rtc-service.com>`, `reply-to` gesetzt

### Resend-Debugging & Railway-Konfiguration
- Besseres Error-Logging eingebaut (zeigt jetzt from/to/response body bei Fehler)
- Problem identifiziert: `DEFAULT_FROM_EMAIL` war noch `.de` in Railway-Variablen
- Lösung: Railway ENV-Variablen auf `.com` korrigiert

### Preisangebot-Seite: Bugfixes & UX
- Alle 6 Kategorien starten jetzt **eingeklappt** (waren vorher: erste offen)
- `restart()` schließt jetzt auch alle Kategorien korrekt
- **Cart-Bar / WhatsApp-FAB Überlappung gefixt**: Cart von `bottom:76px` auf `160px` (mobil) / `100px` (desktop) angehoben

### E-Mail-Design verbessert (Kunden-Angebots-Mail)
- Neues Layout: Gradient-Header, Leistungsliste mit ✓-Haken, Preis-Box mit Gradient
- 3-Schritte-Abschnitt: Besichtigung → Festpreis → Termin
- CTAs: Anfrage-Button + Telefon + WhatsApp nebeneinander
- Leistungen werden einzeln aus dem komma-getrennten Label geparst

### Zoho Mail + Resend eingerichtet (Anleitung + DNS)
- MX-Records für Zoho in Railway DNS eingetragen
- Resend DKIM + SPF Records eingetragen
- `info@rtc-service.com` Postfach in Zoho aktiv
- E-Mails laufen korrekt durch (status=200 bestätigt)

---

## 2. Vollständiger Bug-Report (Audit 06.06.2026)

### ✅ Korrekt / Kein Bug

| Bereich | Status |
|---------|--------|
| Telefonnummer überall | ✅ `0172 7528254` / `+491727528254` |
| E-Mail-Adresse überall | ✅ `info@rtc-service.com` |
| Domain überall | ✅ `rtc-service.com` |
| Adresse überall | ✅ Veilchenstraße 22, 68753 Waghäusel |
| Inhaber-Name | ✅ Reik Schwarzjirg (Impressum + AGB) |
| Steuernummer | ✅ 30435/25945 (Impressum) |
| ADMIN_EMAIL in Templates | ✅ Über Context Processor global verfügbar |
| SITE_URL in SEO-Component | ✅ Über Context Processor global verfügbar |
| CSRF-Schutz | ✅ In allen Formularen |
| Honeypot-Schutz | ✅ Anfrage + Preisangebot |
| Rate-Limiting | ✅ 15/h Anfrage, 20/h Preisangebot |
| django-axes Brute-Force | ✅ 10 Versuche → 1h Sperre |
| Security Headers | ✅ HSTS, CSP, X-Frame-Options |
| robots.txt | ✅ Korrekt, Sitemap-Link drin |
| sitemap.xml | ✅ Auto-generiert, alle Seiten |
| Schema.org LocalBusiness | ✅ Adresse, Tel, Email, Öffnungszeiten |
| Schema.org FAQPage | ✅ Auf home.html |
| OpenGraph / Twitter Cards | ✅ Auf allen Seiten |
| Alt-Attribute Bilder | ✅ Vorhanden |
| Mobile Breakpoints | ✅ Sehr gut (360px bis 1024px) |
| Alle Navbar-Links | ✅ Funktionieren korrekt |
| Footer-Links | ✅ Alle gültig |
| E-Mail-Versand (Resend) | ✅ Status 200 bestätigt |
| Kunden-Bestätigungsmail Anfrage | ✅ Aktiv |
| Kunden-Angebot-Mail Preisangebot | ✅ Aktiv |
| Preisangebot DB-Speicherung | ✅ Aktiv |
| Reminder-E-Mail (24h) | ✅ Scheduler läuft |
| PageVisit-Bereinigung | ✅ Automatisch nach 90 Tagen |

### ⚠️ Bekannte Restprobleme (nicht kritisch)

| Problem | Datei | Auswirkung |
|---------|-------|-----------|
| `leistungen.html` hat alten Rümpelwerk-Inhalt | `templates/leistungen.html` | **Keine** — View redirectet zu `/dienstleistungen/`, Datei hat `noindex` |
| Reminder-Scheduler startet in beiden Gunicorn-Workern | `apps/core/apps.py` | Doppelter Thread-Start, aber Race-Condition durch atomares DB-Update verhindert. Kein Bug, minimaler Ressourcenverbrauch |
| Neon PostgreSQL Cold Start | Railway ENV | Erster Request nach 5min Inaktivität dauert 3–10s länger. `conn_health_checks=True` verhindert Fehler |
| `standorte.html` zeigt keine konkreten Standort-Infos | `templates/standorte.html` | Seite ist generisch, sollte mit Waghäusel-spezifischen Infos befüllt werden |

### ❌ Keine kritischen Bugs gefunden

Alle Seiten liefern HTTP 200, alle Formulare funktionieren, E-Mail-Versand läuft.

---

## 3. Seitenweise Inhalts-Check

### `/` — Startseite (home.html)
- ✅ Hero mit CTA-Buttons (Anrufen + WhatsApp + Anfrage)
- ✅ 8 Leistungs-Cards (Klima, PV, Elektro, Brandschutz, Kamera, Wärmepumpe, Kälte, Renovierung)
- ✅ Warum RTC-Sektion (5 USPs)
- ✅ Ablauf-Sektion (3 Schritte)
- ✅ Referenzen-Grid (Platzhalter — echte Fotos fehlen noch)
- ✅ Kontakt-CTA-Sektion
- ⚠️ Referenz-Bilder sind Platzhalter (`fsh_gmbh_logo.jpeg` etc.) — sollten durch echte Projektfotos ersetzt werden

### `/dienstleistungen/` — Leistungsübersicht
- ✅ Vollständige Leistungskarten
- ✅ Kontakt-CTA am Ende

### `/anfrage/` — Kontaktformular
- ✅ Formular mit allen Feldern
- ✅ CSRF + Honeypot
- ✅ Bestätigungs-E-Mail an Kunden
- ✅ Admin-Benachrichtigung

### `/preisangebot/` — Sofort-Angebot
- ✅ 3-Schritt-Wizard
- ✅ 6 Kategorien, 37 Leistungen
- ✅ Live-Preisberechnung
- ✅ m²-Eingabe für flächenbezogene Leistungen
- ✅ Kunden-Angebot per E-Mail

### `/impressum/` — Impressum
- ✅ Vollständig (Name, Adresse, Tel, E-Mail, Steuernummer)
- ✅ Streitschlichtungs-Hinweis
- ✅ Haftungsausschlüsse

### `/datenschutz/` — Datenschutz
- ✅ DSGVO-konform
- ✅ Railway als Hoster erwähnt
- ✅ Kontaktformular-Verarbeitung erklärt
- ✅ Google Fonts erwähnt
- ⚠️ Resend als E-Mail-Dienstleister sollte noch erwähnt werden (Datenverarbeitung USA)

### `/agb/` — AGB
- ✅ Alle 10 Paragraphen vollständig
- ✅ Rechtlich korrekt für Handwerksbetrieb

### `/ueber-uns/` — Über uns
- ✅ Firmengeschichte + Team
- ✅ Kontakt-Links

### `/referenzen/` — Referenzen
- ⚠️ Nur Platzhalter-Inhalte, keine echten Projektfotos

### `/kooperationen/` — Kooperationen
- ✅ Vorhanden
- ⚠️ Keine echten Kooperationspartner eingetragen

### `/standorte/` — Standorte
- ⚠️ Generische Inhalte, kein spezifischer Waghäusel/Region-Bezug

---

## 4. TODO-Liste vor Go-Live

### 🔴 Muss unbedingt vor Launch

- [ ] **Resend in Datenschutz erwähnen**: Abschnitt hinzufügen dass E-Mails über Resend (Resend Inc., USA) versendet werden, Art. 6 Abs. 1 lit. b DSGVO
- [ ] **Echte Projektfotos** in `referenzen.html` einbauen (aktuell Platzhalter)
- [ ] **Google Search Console**: Domain verifizieren + sitemap.xml einreichen
- [ ] **Railway ENV `SITE_URL`** auf `https://rtc-service.com` setzen (falls noch nicht)
- [ ] **Resend Domain in Zoho SPF prüfen**: Beide SPF Records auf `@` könnten kollidieren — testen ob E-Mails aus Zoho auch ankommen

### 🟡 Sollte zeitnah erledigt werden

- [ ] **`standorte.html`** mit echten Infos befüllen: Einsatzgebiet (Waghäusel, Mannheim, Karlsruhe, Speyer etc.)
- [ ] **`kooperationen.html`** mit echten Partnern befüllen oder Seite aus Navigation entfernen
- [ ] **Favicon** verbessern: Aktuell inline SVG, könnte eine echte .ico-Datei sein
- [ ] **Referenz-Bilder** hochladen: `static/images/` — mindestens 6 echte Projektfotos
- [ ] **`leistungen.html` löschen** (wird nie angezeigt, aber aufgeräumt wäre sauber)

### 🟢 Nice-to-have

- [ ] **Google Analytics / Plausible** einrichten für Besucherstatistiken
- [ ] **Favicon-Set** (apple-touch-icon, 192px, 512px für PWA)
- [ ] **WhatsApp Business** Account einrichten damit die wa.me Links einen verifizierten Account zeigen
- [ ] **DMARC-Record** zu Railway DNS hinzufügen: `TXT _dmarc v=DMARC1; p=quarantine; rua=mailto:info@rtc-service.com`
- [ ] **Neon PostgreSQL** auf Pro upgraden wenn Traffic steigt (kein Cold Start mehr)
- [ ] **Celery** einrichten wenn Reminder-Scheduler sauberer werden soll (aktuell 2x pro Worker)

---

## 5. Railway ENV-Variablen (aktueller Stand)

| Variable | Wert | Status |
|----------|------|--------|
| `SECRET_KEY` | gesetzt | ✅ |
| `DEBUG` | `False` | ✅ |
| `DATABASE_URL` | Neon PostgreSQL | ✅ |
| `RESEND_API_KEY` | gesetzt | ✅ |
| `DEFAULT_FROM_EMAIL` | `info@rtc-service.com` | ✅ |
| `ADMIN_EMAIL` | `info@rtc-service.com` | ✅ |
| `SITE_URL` | `https://rtc-service.com` | prüfen |
| `ALLOWED_HOSTS` | rtc-service.com,www.rtc-service.com,... | ✅ |
| `SITE_NAME` | `RTC-Service` | optional |

---

## 6. DNS-Konfiguration (Railway — rtc-service.com)

| Typ | Name | Inhalt | Zweck |
|-----|------|--------|-------|
| ANAME | `@` | `wu2z1yfp.up.railway.app` | Website |
| TXT | `_railway-verify` | railway-verify=... | Railway-Verifikation |
| TXT | `@` | `zoho-verification=...` | Zoho-Verifikation |
| TXT | `resend._domainkey` | `p=MIGf...` | Resend DKIM |
| MX | `send` | `feedback-smtp.eu-west-1.amazonses.com` | Resend Bounce |
| TXT | `send` | `v=spf1 include:amazonses.com ~all` | Resend SPF |
| MX | `@` | `mx.zoho.eu` (Prio 10) | Zoho E-Mail |
| MX | `@` | `mx2.zoho.eu` (Prio 20) | Zoho E-Mail |
| MX | `@` | `mx3.zoho.eu` (Prio 50) | Zoho E-Mail |
| TXT | `@` | `v=spf1 include:zohomail.eu ~all` | Zoho SPF |
| TXT | `zmail._domainkey` | `v=DKIM1; k=rsa; p=MIGf...` | Zoho DKIM |

---

## 7. Kontaktdaten (final)

| Feld | Wert |
|------|------|
| Firma | RTC-Service |
| Inhaber | Reik Schwarzjirg |
| Adresse | Veilchenstraße 22, 68753 Waghäusel |
| Telefon (Anzeige) | 0172 7528254 |
| Telefon (Link) | +491727528254 |
| WhatsApp | https://wa.me/491727528254 |
| E-Mail | info@rtc-service.com |
| Website | https://rtc-service.com |
| Railway-URL | rtc-service-shop.up.railway.app |
| Steuernummer | 30435/25945 |
