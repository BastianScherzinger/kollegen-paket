---
name: shop-bauen
description: Baue für einen Lead/Kunden vollautomatisch eine moderne, Railway-ready Landing-Page oder Django-Seite. Use whenever the user wants to build, generate, redesign or deploy a website, landing page, shop or customer site — copies a proven template into a NEW folder, builds in found photos + real content, redesigns it (design-pro), creates a GitHub repo and deploys to Railway with a public domain and generated Django key. Im JARVIS-Dashboard ist dies als build_website-Tool + "Webseite bauen"-Button verfügbar.
---

# Skill: shop-bauen — Lead/Kunden-Webseite bauen & live stellen

Baue aus einem Lead (oder einer kurzen Beschreibung) eine fertige, **sofort online**
gehende Seite. Grundlage ist eine **bewährte, lauffähige Vorlage** — du **kopierst**
sie in einen NEUEN Ordner und **passt** sie an, statt alles neu zu schreiben.

Zwei Vorlagen stehen bereit (im JARVIS-Projekt unter `jarvis2/`):
- **`vorlage_landing/`** — schlanke, **datenbankfreie** Django-Landing-Page (eine Seite,
  kein Login). Inhalt steckt komplett in **`content.json`**. Deployt ohne DB-Plugin sofort
  auf Railway. **Standard für Lead-Landingpages.**
- **`shop_vorlage/`** — vollständige Django-Seite (Login, Dashboard, mehrere Seiten) für
  größere Aufträge.

## Wann diesen Skill anwenden
Immer wenn jemand eine **Website / Landing-Page / Shop / Kundenseite** bauen, neu
gestalten oder deployen will — besonders „bau dem Lead/Kunden X eine Webseite".

## Vollautomatischer Weg (JARVIS-Dashboard)
Im Dashboard ist der gesamte Ablauf als **`build_website`**-Tool und als
**„🌐 Webseite bauen"-Button** im Lead-Modal verdrahtet:
1. Vorlage `vorlage_landing/` → neuer Ordner `web_<slug>` auf dem Desktop.
2. Die **gefundenen Lead-Fotos** werden nach `static/img/lead/` heruntergeladen + eingebaut.
3. Claude textet + gestaltet (`content.json`: Headline, Leistungen, Akzentfarbe …).
4. GitHub-Repo via API erstellt + gepusht (`GITHUB_TOKEN` in `.env`).
5. Railway-Deploy via API: Projekt, Service, **öffentliche Domain**, `SECRET_KEY` +
   alle Variablen (`RAILWAY_TOKEN` in `.env`). Ergebnis: Live-URL im Modal.

## Manueller Weg (Claude Code / parallele Agenten)
1. **Kontext klären** (kurz, wenn nicht genannt): Name, Branche, Stadt, Akzentfarbe.
2. **Kopieren** statt neu bauen: `vorlage_landing/` → neuer Ordner.
3. **Anpassen / neu designen** (design-pro — modern, eigenständig, kein 0815):
   - `content.json` → alle Texte, Telefon, E-Mail, Fotos, `akzent` (Akzentfarbe).
   - `templates/index.html` → Layout/Sektionen.
   - `static/css/style.css` → Design-Tokens (`--accent`, Spacing, Schatten).
4. **Fotos einbauen**: echte Bilder nach `static/img/lead/` legen, in `content.json`
   als `"/static/img/lead/<datei>"` referenzieren.
5. **Prüfen**: `python manage.py check` → 0 issues; lokal `runserver` testen.
6. **Live stellen**: GitHub-Repo anlegen + pushen, dann Railway „Deploy from GitHub".

## Railway-Env-Variablen
```
SECRET_KEY            = <python -c "from django.core.management.utils import get_random_secret_key as g; print(g())">
DEBUG                 = False
ALLOWED_HOSTS         = <domain>.up.railway.app
CSRF_TRUSTED_ORIGINS  = https://<domain>.up.railway.app
```
`vorlage_landing/` braucht **kein** Datenbank-Plugin (nutzt das ORM nicht).

## Prinzipien
- **Funktion vor Design**, aber Design auf Agentur-Niveau (design-pro): ein Akzent,
  rhythmischer Weißraum, weiche Schatten, Mobile-first, `prefers-reduced-motion` achten.
- **Echte Inhalte**, kein Fülltext. Vertrauenssignale (Bewertung, Region, Kontakt).
- **Nie Tokens loggen.** GitHub/Railway-Tokens kommen ausschließlich aus `.env`.
- Eine klare primäre Aktion pro View (CTA „Jetzt anfragen", Telefon).
