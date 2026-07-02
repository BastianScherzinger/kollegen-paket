# Claude-Code Paket — Skills + Beispielseite

Dieses Repo enthält zwei Claude-Code-Skills und eine vollständige Beispiel-Website
(Django), damit du direkt loslegen kannst.

```
kollegen-paket/
├── skills/
│   ├── design-pro/        ← Premium UI/UX-Design-Skill
│   └── shop-bauen/        ← Skill zum Bauen/Deployen von Django-Seiten & Shops
└── beispiel-rtc-service/  ← Fertige Django-Firmenwebseite als Vorlage
```

---

## 1. Skills installieren

Claude Code lädt Skills aus deinem persönlichen Skills-Ordner. Kopiere die beiden
Ordner aus `skills/` dorthin:

**Windows (PowerShell):**
```powershell
Copy-Item .\skills\design-pro  "$env:USERPROFILE\.claude\skills\design-pro"  -Recurse -Force
Copy-Item .\skills\shop-bauen  "$env:USERPROFILE\.claude\skills\shop-bauen"  -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.claude/skills
cp -R skills/design-pro  ~/.claude/skills/design-pro
cp -R skills/shop-bauen  ~/.claude/skills/shop-bauen
```

Danach Claude Code neu starten. Prüfen mit `/` — die Skills `design-pro` und
`shop-bauen` sollten in der Liste auftauchen.

---

## 2. Beispielseite lokal starten

Die Seite ist eine Django-App (Python 3.13). Sie enthält **keine** `.env` mit echten
Zugangsdaten — die musst du selbst aus der Vorlage anlegen.

```powershell
cd beispiel-rtc-service

# virtuelle Umgebung
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate

# Abhängigkeiten
pip install -r requirements.txt

# Umgebungsvariablen aus Vorlage anlegen und anpassen
Copy-Item .env.example .env       # macOS/Linux: cp .env.example .env
#  -> in .env einen SECRET_KEY eintragen (z. B. beliebiger langer Zufallsstring)

# Datenbank + Start
python manage.py migrate
python manage.py runserver
```

Dann im Browser: http://127.0.0.1:8000

Ohne `DATABASE_URL` läuft die Seite lokal automatisch auf SQLite. E-Mail-Versand
(Resend) ist ohne API-Key deaktiviert (Anfragen werden nur geloggt) — für lokales
Testen völlig ausreichend.

---

## 3. Was NICHT enthalten ist (bewusst)

- `.env` (echte Secrets)  → nutze `.env.example`
- `.venv/`, `db.sqlite3`, `staticfiles/`  → werden lokal neu erzeugt

Details zur Seite (Struktur, Deployment auf Railway, offene To-dos) stehen in
`beispiel-rtc-service/CLAUDE.md`.
