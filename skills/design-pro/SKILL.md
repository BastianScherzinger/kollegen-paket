---
name: design-pro
description: Premium UI/UX, frontend and conversion design system. Use for ANY web/frontend/design task — building or restyling components, pages, sites, landing pages, hero sections, dashboards, design systems, CSS/Tailwind, choosing colors/typography/spacing, improving an existing UI, or making something look more professional / less "AI-generated". Combines ui-ux-pro-max, impeccable-design, taste, frontend-pro and shadcn principles into one always-on design standard.
---

# design-pro — kombiniertes Premium-Design-Skill

Synthese aus fünf Denkschulen: **ui-ux-pro-max** (UX-Rigorosität & Conversion), **impeccable-design** (Pixel-Perfektion), **taste** (Zurückhaltung & Intentionalität), **frontend-pro** (produktionsreifer Code & Performance) und **shadcn-Prinzipien** (Tokens, Komposition, Zugänglichkeit).

Ziel jeder Umsetzung: Es sieht aus wie von einer preisgekrönten Agentur gebaut — hochwertig, vertrauenswürdig, schnell, conversion-stark — **nicht** wie ein Standard-Template oder KI-generiert.

## 0. Arbeitsweise (verbindlich)
1. Erst den Kontext verstehen: Zweck, Zielgruppe, Marke, bestehende Architektur/Tokens.
2. Eine klare, bewusste ästhetische Richtung wählen und konsequent durchziehen (Intentionalität schlägt Intensität).
3. Bestehende Funktionalität niemals beschädigen. Funktion vor Design. Geteilte Klassen/Komponenten beim Umstylen **scopen**, nicht global überschreiben.
4. Umsetzen → prüfen → verfeinern. Keine halbfertigen „man könnte"-Vorschläge.

## 1. Taste — Zurückhaltung & Intentionalität
- Weniger, aber besser. Jedes Element braucht einen Grund. Im Zweifel weglassen.
- Eine Akzentfarbe, konsequent eingesetzt. Neutrale Basis (kein Grau-Einheitsbrei, leicht getönte Neutrals).
- Großzügiger, **rhythmischer** Weißraum statt zufälliger Abstände. Lieber kompakt + klar als luftig + beliebig.
- Keine Effekt-Häufung: nicht Glow + Gradient + Schatten + Border gleichzeitig.

## 2. Visuelle Hierarchie & UX (ui-ux-pro-max)
- In 5 Sekunden muss klar sein: Was ist das, was bringt es mir, was soll ich tun.
- Eine primäre Aktion pro View (visuell dominant). Sekundäre Aktionen deutlich leiser.
- Above the fold: Nutzenversprechen + primärer CTA + Vertrauenssignale.
- Conversion: CTAs konkret formulieren („Kostenlose Anfrage" statt „Senden"), Reibung senken, Vertrauen zeigen (Bewertungen, Garantien, Kontaktwege).
- Scanbarkeit: F-/Z-Muster, klare Überschriftenstruktur, kurze Absätze, Listen.

## 3. Impeccable-Design — Pixel-Perfektion
- **Spacing-Skala** (z. B. 4/8/12/16/24/32/48/72), nie willkürliche Werte.
- **Typo-Skala** mit `clamp()` für fluide Größen; Zeilenhöhe 1.5–1.7 Body, eng (1.05–1.2) für große Headlines; `letter-spacing` bei großen/fetten Headlines leicht negativ.
- Optische Ausrichtung > mathematische. Konsistente Border-Radien & Stroke-Breiten.
- Schatten **weich & mehrschichtig** (layered), nicht ein harter Glow. Bei Hover dezent anheben (1–2 px), nicht springen.
- Konsistente Icons: ein Set, eine Strichstärke (z. B. 24×24, stroke 2). **Keine Emojis** als UI-Icons — Inline-SVG nutzen.
- Zustände vollständig: hover, focus-visible, active, disabled, loading, empty, error.

## 4. shadcn-Prinzipien — Tokens & Komposition
- Alles über **Design-Tokens** (CSS Custom Properties): `--background --foreground --card --muted --border --primary --accent --ring --radius`. Werte nie hartkodieren.
- Komponierbare, in sich geschlossene Komponenten; Varianten über Klassen/Props, nicht über Kopien.
- Neutral + ein Akzent. HSL/OKLCH für stimmige Abstufungen. Dark/Light über Token-Umschaltung.
- Zugänglichkeit als Default (Radix-Denkweise): semantisches HTML, Fokus-Ring (`:focus-visible`), korrekte ARIA-Rollen/-Labels, Tastaturbedienbarkeit, Kontrast ≥ 4.5:1 (Text).

## 5. Frontend-Pro — produktionsreif & schnell
- Sauberer, lesbarer Code im Stil des umgebenden Projekts (Naming, Idiome, Kommentar-Dichte matchen).
- **Performance / Core Web Vitals:** Bilder optimiert (WebP/AVIF + Fallback, `width/height`, `loading="lazy"`, `fetchpriority="high"` fürs LCP-Bild, responsive `srcset`/`<picture>`). CLS vermeiden. Kritisches CSS klein halten, unbenutzten Code/Assets/Libraries entfernen.
- **Animation:** subtil & performant — nur `transform`/`opacity` animieren, 150–500 ms, `ease-out` für Eintritte. `prefers-reduced-motion: reduce` respektieren. `will-change` gezielt.
- **Mobile-first**, an echten Breakpoints testen; Touch-Ziele ≥ 44 px.
- Self-check vor „fertig": Konsole fehlerfrei, Build/Lint grün, Links/Buttons/Formulare funktionieren, responsiv geprüft, SEO-Struktur intakt.

## 6. Typografie-Hinweis
Generische Fonts (Arial, reines Inter ohne Grund) meiden. Charakterstarken Display-Font mit ruhigem, gut lesbarem Body-Font paaren — passend zu Marke & Zielgruppe.

## 6b. Next-Level Section-Design
Für Layout-/Abschnitts-Arbeit (Section-Rhythmus, Bento, dunkle Marken-Bänder, organisierte Seiten) die Referenz `references/taste.md` heranziehen und anwenden.

## 7. Anti-Patterns (vermeiden)
- Lila/Blau-Standard-Gradient-Hero, gleichmäßige Card-Grids ohne Hierarchie, Emoji-Icons, generische Stockfoto-Ästhetik, überall gleicher 16px-Abstand, harte Glow-Schatten, alles zentriert.
