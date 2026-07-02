# taste — Next-Level Section- & Layout-Design

Referenz für `design-pro`. Ziel: Abschnitte, die wie von einer Top-Agentur wirken — organisiert, mit erkennbarem Rhythmus, weg von „Standard-KI-Blöcken".

## Section-Rhythmus (das Wichtigste)
- **Surface-System mit 3–4 Tönen** statt nur weiß/grau. Definiere: `surface` (weiß), `surface-tint` (leicht getönter Neutral, klar erkennbar aber dezent), `surface-band` (kräftige Marken-/Dunkelfläche für Höhepunkte).
- **Rhythmus statt Alternanz:** nicht stumpf weiß/grau/weiß. Setze 2–3 dunkle Marken-„Bänder" als Anker (oben Hero, Mitte ein Conversion-Block, unten der finale CTA) — sie gliedern die Seite wie Kapitel.
- **Erkennbare, aber ruhige Tönung:** getönte Flächen 4–8 % vom Akzent oder ein echter Neutral mit Hauch Farbe (z. B. kühles Grün-Grau), nicht #fafafa-Unsichtbar.
- **Übergänge gestalten:** weicher Verlauf am Bandrand, feine Hairline (1px, sehr hell), oder ein dezenter Innen-Schatten oben — nie harte Kante zwischen zwei Volltonflächen.

## Weg von „Standard-Blöcken"
- **Asymmetrie & Hierarchie:** nicht alles zentriert, nicht alle Karten gleich groß. Eine Karte/Spalte darf dominieren (Bento-Logik: unterschiedliche Größen, ein Hero-Element).
- **Eyebrow + Titel + Sub** als feste Kopf-Einheit, mit kleinem Akzent-Detail (kurze Linie, Nummer, Icon-Chip).
- **Tiefe sparsam:** ein klarer Schattenlayer + 1px Border, kein Glow-Stapel. Hover hebt 1–2 px, nicht springen.
- **Akzent-Kanten statt Vollfläche:** linke Akzentleiste, oberer Gradient-Strich beim Hover, Eck-Detail — statt komplett eingefärbter Karten.
- **Echte Inhalte vor Deko:** Zahlen, Mini-Stats, Vorher/Nachher, konkrete Vertrauenssignale schlagen abstrakte Icons.

## Dunkle Marken-Bänder (Höhepunkte)
- Tiefes Markengrün + optional sehr subtiles Textur/Grid/Radial-Glow (Opazität < 0.06).
- Innen: weißer Text, eine helle/weiße primäre Aktion (auf dunklem Grund kein dunkles Akzent-CTA → zu wenig Kontrast).
- Weißе „Insel"-Karten auf dunklem Band wirken premium (z. B. Rechner-/Angebotskarte).

## Animation (zurückhaltend, nicht Standard)
- Eintritt: nur `opacity`+`translateY(12–16px)`, 0.4–0.5 s `cubic-bezier(0.16,1,0.3,1)`, gestaffelt 60–80 ms.
- Kein Dauer-Loop, kein Bounce, kein paralleles Bewegen vieler Elemente. `prefers-reduced-motion` respektieren.
- Mikro-Interaktion an EINER Stelle (z. B. CTA) reicht.

## Checkliste „organisiert & besonders"
1. Erkenne ich beim Scrollen klar getrennte Kapitel? (Surface-Rhythmus)
2. Gibt es 2–3 visuelle Anker (dunkle Bänder)?
3. Ist die Hierarchie pro Abschnitt eindeutig (ein dominantes Element)?
4. Wirken Karten gestaltet (Akzentkante/Tiefe), nicht generisch?
5. Sind Abstände eine Skala, keine Zufallswerte?
6. Animation dezent und einheitlich?
