# Vintage Clothing Store — Website

Statische Website für den Berliner Concept-Store **Vintage Clothing Store**,
Weinbergsweg 22, 10119 Berlin-Mitte.

Kein Build-Schritt, kein Framework, keine Laufzeit-Abhängigkeiten: reines
HTML, CSS und Vanilla-JavaScript. Der Ordner kann so, wie er ist, auf jeden
Webspace oder statischen Host gelegt werden.

---

## Inhalt

| Pfad | Zweck |
| --- | --- |
| `index.html` | One-Pager: Hero, Philosophie, Sortiment, Stimmen, Besuch, Kontakt |
| `impressum.html` · `datenschutz.html` | Rechtstexte (Vorlagen, siehe Checkliste) |
| `404.html` | Fehlerseite |
| `assets/css/style.css` | Vollständiges Stylesheet inkl. Design-Tokens |
| `assets/js/main.js` | Navigation, Scroll-Effekte, Öffnungszeiten-Status, Karte, Formular |
| `assets/fonts/` | Fraunces + Inter als variable WOFF2, lokal gehostet |
| `assets/img/` | Bildmaterial in AVIF / WebP / JPEG, jeweils mehrere Breiten |
| `tools/generate_images.py` | Generator, der das Bildmaterial erzeugt |
| `robots.txt` · `sitemap.xml` · `site.webmanifest` | Technisches Beiwerk |

### Lokal ansehen

```bash
python3 -m http.server 8000
# http://localhost:8000
```

Die Seite nutzt absolute Pfade (`/assets/...`). Sie muss deshalb aus dem
Wurzelverzeichnis einer Domain ausgeliefert werden, nicht aus einem Unterordner.

---

## ✅ Vor dem Livegang

Diese Punkte enthalten **Platzhalter** und müssen ersetzt werden. Alle
Platzhalter im Fließtext sind mit eckigen Klammern `[…]` markiert.

### 1. Rechtstexte — zwingend

- **`impressum.html`**: Firmierung, vertretungsberechtigte Person, Telefonnummer,
  Registereintrag, USt-IdNr. bzw. Hinweis auf § 19 UStG, redaktionell
  verantwortliche Person.
- **`datenschutz.html`**: verantwortliche Stelle, Telefonnummer, Hosting-Anbieter
  samt Anschrift, Speicherdauer der Logfiles, Stand der Erklärung.

> Beide Texte sind Vorlagen und **ersetzen keine Rechtsberatung.** Sie
> beschreiben den technischen Stand der Seite zutreffend, sollten vor der
> Veröffentlichung aber anwaltlich geprüft werden.

### 2. Kontaktdaten

| Platzhalter | Wo |
| --- | --- |
| `hallo@vintage-clothing-store-berlin.de` | `index.html`, `impressum.html`, `datenschutz.html` |
| `@vintageclothingstore.berlin` und `https://www.instagram.com/` | `index.html` (Sortiment, Kontakt, Footer) |
| Telefonnummer | `impressum.html`, `datenschutz.html` |

### 3. Domain

Aktuell überall `https://www.vintage-clothing-store-berlin.de/`. Zu ersetzen in:
`index.html` (`<link rel="canonical">`, alle `og:`-Angaben, JSON-LD `url`),
`sitemap.xml`, `robots.txt`.

### 4. Kundenzitate — bitte besonders beachten

Die drei Zitate im Abschnitt **Stimmen** sind **Platzhalter**. Sie fassen die
im Briefing genannten Feedback-Themen zusammen, sind aber **keine echten
Rezensionen**. Vor dem Livegang durch wörtliche Google-Bewertungen ersetzen.
Im Quelltext ist die Stelle mit einem Kommentar markiert.

Die Angabe **5,0 bei 133 Bewertungen** bitte beim Livegang auf den aktuellen
Stand bringen — sie steht an drei Stellen in `index.html` (Hero, Abschnitt
„Stimmen", `og:description` entfällt) sowie im OG-Bild.

### 5. Angaben, die noch verifiziert werden sollten

- **Geokoordinaten** `52.5303, 13.4022` (JSON-LD, Kartenlink, OSM-Einbettung) —
  näherungsweise bestimmt, bitte gegen die exakte Position prüfen.
- **ÖPNV-Linien** im Abschnitt „Anfahrt" (U8, Tram M1/M8, Bus 142) — gegen den
  aktuellen BVG-Fahrplan abgleichen.

### 6. Bilder

Siehe nächster Abschnitt — das mitgelieferte Bildmaterial ist gestalteter
Platzhalter, kein Ladenfoto.

---

## Bilder austauschen

Das gesamte Bildmaterial wurde mit `tools/generate_images.py` erzeugt:
prozedural gerenderte **Material-Nahaufnahmen** (Seide, Tweed, Denim,
Pailletten, Schildpatt-Acetat, Leder, Cord, Strick) mit Beleuchtungsmodell,
Duotone-Grading und Filmkorn. Sie sind bewusst als kuratierte Stoffdetails
gestaltet und funktionieren als Zwischenlösung — **ersetzen aber keine echte
Ladenfotografie.** Sobald eigene Fotos vorliegen, sollten sie getauscht werden.

### Vorgehen

Jedes Bild liegt in drei Formaten und mehreren Breiten vor, benannt nach dem
Schema `<name>-<breite>.<avif|webp|jpg>`. Für einen Austausch genügt es, die
Dateien mit denselben Namen, Seitenverhältnissen und Breiten zu ersetzen —
das Markup muss dann nicht angefasst werden.

| Name | Seitenverhältnis | Breiten | Motivvorschlag |
| --- | --- | --- | --- |
| `hero` | 3:2 | 1200 / 1600 / 2000 / 2560 | Ladeninnenraum, weit, atmosphärisch |
| `hero-portrait` | 4:5 | 640 / 900 / 1200 | dasselbe Motiv hochkant (Mobile) |
| `about` | 4:5 | 560 / 840 / 1120 | Detail: Stange, Stoffe, Hände |
| `cat-kleider`, `cat-jacken`, `cat-streetwear`, `cat-partywear`, `cat-brillen`, `cat-accessoires` | 4:5 | 420 / 640 / 900 | je ein charakteristisches Stück |
| `detail-strick`, `detail-cord`, `detail-seide` | 1:1 | 360 / 540 / 720 | Materialdetails |
| `og-image.jpg` | 1200×630 | — | Vorschaubild für Social Media |

Die **Alt-Texte in `index.html` beschreiben die aktuellen Platzhalter** und
müssen beim Austausch mit angepasst werden.

Falls die Platzhalter neu erzeugt oder variiert werden sollen:

```bash
python3 -m pip install Pillow numpy fonttools
python3 tools/generate_images.py
```

Farbrampen (`GRADES`) und Bilddefinitionen (`ASSETS`) stehen oben in der Datei.

---

## Design-System

Alle Werte als CSS-Custom-Properties in `assets/css/style.css` (`:root`).

**Farben**

| Token | Wert | Einsatz |
| --- | --- | --- |
| `--papier` | `#F7F1E7` | Grundfläche, warmes Cremeweiß |
| `--papier-2` | `#EFE6D8` | abgesetzte Abschnitte |
| `--tinte` | `#221D1A` | Text, Footer (tiefes Warmbraun statt Schwarz) |
| `--tinte-weich` | `#6A5C52` | Sekundärtext |
| `--terracotta` | `#AE5334` | Akzent 1 |
| `--bordeaux` / `--bordeaux-tief` | `#5E2130` / `#38111C` | Akzent 2, dunkle Abschnitte |
| `--gold` | `#C08A2E` | ausschließlich Bewertungssterne |

**Typografie**

- Headlines: **Fraunces Variable** — Serife mit Charakter; die Achse `WONK`
  ist fest auf 1, `SOFT` auf 18 instanziiert. `opsz` bleibt variabel, sodass
  große Headlines automatisch feinere Haarlinien bekommen
  (`font-optical-sizing: auto`).
- Fließtext: **Inter Variable**.
- Beide Schriften sind auf den Latin-Subset reduziert und werden **lokal
  ausgeliefert** (zusammen ~115 KB).

---

## Datenschutz: bewusste Entscheidungen

Die Seite ist absichtlich datensparsam gebaut — das ist bei einer deutschen
Ladenseite kein Extra, sondern erspart Abmahnrisiko und Cookie-Banner:

- **Keine Google Fonts, kein CDN.** Schriften liegen lokal. (Das Einbinden von
  Google Fonts per CDN gilt seit LG München I, 3 O 17493/20 als Risiko.)
- **Keine Cookies, kein Tracking, keine Analyse** — deshalb auch kein
  Consent-Banner nötig.
- **Karte erst auf Klick.** Standardmäßig wird eine selbst gezeichnete,
  schematische SVG-Karte angezeigt. Erst nach ausdrücklichem Klick wird
  OpenStreetMap (nicht Google Maps) nachgeladen.
- **Kontaktformular ohne Backend.** Die Eingaben verlassen den Browser nicht;
  der Button öffnet das lokale E-Mail-Programm mit vorbereiteter Nachricht.

Nachgemessen: **vor der Einwilligung stellt die Seite null externe Requests.**

### Wenn ein echtes Formular gewünscht ist

Der `mailto:`-Weg ist robust und datenschutzfreundlich, aber unbequem — er
setzt ein eingerichtetes Mailprogramm voraus. Für ein serverseitiges Formular
(Formspree, Netlify Forms, eigenes PHP-Skript) genügt es, in `index.html` das
`action`/`method`-Attribut des `<form data-formular>` zu ändern und in
`assets/js/main.js` den `mailto:`-Block durch ein `fetch()` zu ersetzen. Die
Datenschutzerklärung muss dann um die Auftragsverarbeitung ergänzt werden.

---

## SEO

- Semantisches HTML, genau eine `<h1>`, klare Überschriftenhierarchie.
- `ClothingStore`-JSON-LD mit Adresse, Geokoordinaten, Öffnungszeiten und
  Sortiment.
- Meta-Description, Canonical, Open Graph, Twitter Card, `sitemap.xml`,
  `robots.txt`.

**Bewusst weggelassen: `aggregateRating` im JSON-LD.** Die 5,0 Sterne stehen
gut sichtbar im Seiteninhalt, werden aber nicht als strukturierte Daten
ausgezeichnet. Google untersagt es, Bewertungen von Drittplattformen als
eigenes Review-Snippet zu markieren; ein Verstoß kann eine manuelle Maßnahme
auslösen. Sollten künftig eigene Bewertungen auf der Seite erhoben werden,
kann `aggregateRating` ergänzt werden.

---

## Geprüft

| Prüfung | Werkzeug | Ergebnis |
| --- | --- | --- |
| Barrierefreiheit | axe-core 4.10 (WCAG 2.1 A/AA + Best Practice), 4 Seiten × Desktop/Mobil | keine Verstöße |
| Markup | html-validate 9.5 | fehlerfrei |
| Kontrast über dem Hero-Bild | Pixelmessung an den tatsächlichen Glyphen | alles ≥ 5,65:1 (Grenzwert 4,5:1 bzw. 3:1 für große Schrift) |
| Externe Requests vor Einwilligung | Playwright | keine |
| Gewicht erster Bildschirm | Playwright, unkomprimiert | ~318 KB mobil / ~398 KB Desktop, 9 Requests |

Zusätzlich berücksichtigt: `prefers-reduced-motion` (Animationen aus,
Laufband still), Tastaturbedienung inkl. Sprunglink und Fokusverwaltung im
mobilen Menü, sinnvolle Darstellung ohne JavaScript, Druck-Stylesheet.

---

## Browser-Unterstützung

Aktuelle Versionen von Chrome, Edge, Firefox und Safari. Ältere Browser
bekommen über `<picture>` automatisch WebP oder JPEG statt AVIF.

**Ohne JavaScript** bleiben alle Inhalte sichtbar und die Seite vollständig
bedienbar: Die Kopfzeile wird statisch und zeigt die Navigation als
umbrechende Linkreihe (statt als Menü-Overlay), Einblendeffekte und Laufband
stehen still, der Live-Öffnungsstatus entfällt zugunsten der ohnehin
sichtbaren Öffnungszeiten-Tabelle, und der Karten-Ladeknopf wird ausgeblendet —
die Karte bleibt über den daneben stehenden Textlink erreichbar.
