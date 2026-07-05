# Anforderungsdokument — Sprite-Set „Pala-Katze"

Zweck: Vorlagen für eine kleine, süße Tamagotchi-Katze auf dem Pala-Note-Gerät.
Adressat dieses Dokuments: die zeichnende KI (ChatGPT / Bildgenerator).
Die finale 1-bit-Konvertierung passiert **nicht** in ChatGPT, sondern in einem
nachgelagerten Skript. ChatGPT liefert nur die **Bildvorlage** — dieses Dokument
sorgt dafür, dass diese Vorlage verlustfrei in ein 1-bit-E-Paper-Sprite wandelt.

---

## 1. Zielgerät & harte Rahmenbedingungen (nicht verhandelbar)

| Eigenschaft            | Wert                                                        |
|------------------------|-------------------------------------------------------------|
| Display                | 200 × 200 px E-Paper, **rein monochrom (1-bit)**            |
| Darstellbare „Farben"  | nur **Schwarz** (#000000) und **Weiß** (#FFFFFF)            |
| Graustufen             | **nicht existent** — jeder Grauton wird hart auf S/W gerundet |
| Hintergrund            | Papierweiß (das Display „ist" der weiße Hintergrund)        |
| Zeichnung              | schwarze Formen auf weißem Grund                            |
| Refresh                | langsam, flackert; **keine flüssige Animation** möglich     |

**Konsequenz für den Stil:** Alles, was mit Antialiasing, Weichzeichnung,
Verläufen oder feinen Grautönen arbeitet, geht bei der Konvertierung kaputt.
Die Vorlage muss so gebaut sein, dass sie auch als **reines Schwarz/Weiß ohne
Zwischentöne** noch als niedliche Katze lesbar ist.

---

## 2. Stilvorgaben für die Vorlage

- **Flach und hochkontrastig.** Solide schwarze Flächen und Linien auf weißem
  Grund. Denk an klassisches Game-Boy- / Playdate- / Retro-Mac-Artwork.
- **Kräftige Silhouette.** Die Katze muss allein an ihrem Umriss erkennbar sein.
- **Keine Verläufe, keine Schlagschatten, keine Weichzeichnung.**
- **Linienstärke großzügig.** Keine 1-px-Härchen — Linien so dick, dass sie eine
  harte S/W-Rundung überleben (Richtwert: mind. so dick wie ein Katzenauge breit).
- **Schattierung nur über Muster, nicht über Grau.** Wenn Fell/Volumen angedeutet
  werden soll, dann durch **Punkt-/Schraffurmuster aus reinem Schwarz** (Dithering-
  Optik), nicht durch graue Flächen. Sparsam einsetzen — große ruhige Weißflächen
  wirken auf E-Paper besser als vollgekritzelte.
- **Wenig Feindetail.** Details, die kleiner als ~3 px im Zielbild wären, gehen
  verloren. Lieber wenige, klare Merkmale (Augen, Nase, Ohren, Schwanz, Schnurrhaare).
- **Ein durchgängiger Charakter.** In allen Posen dieselbe Katze: gleiche
  Proportionen, gleiche Ohrenform, gleiche Größe, gleiche Blickrichtung (frontal,
  leicht zur Kamera). Nur Mimik/Haltung ändert sich zwischen den Posen.
- **Niedlich, nicht realistisch.** Rundlich, große Augen, kleiner Körper, freundlich.

---

## 3. Bildformat & Komposition (pro Pose)

- **Ausgabe:** ein quadratisches PNG, **weißer (nicht transparenter) Hintergrund**.
- **Auflösung:** groß liefern (z. B. 1024 × 1024). Herunterskaliert und auf 1-bit
  geschwellt wird später im Konvertierskript. Groß + sauber = besserer Umriss.
- **Motiv-Sicherheitszone:** Die Katze liegt **vollständig in einem zentrierten
  Quadrat, das 75 % der Bildbreite einnimmt.** Rundherum mind. 12 % Rand freilassen.
  Nichts darf den Bildrand berühren.
- **Kopf/Gesicht** gehört in die **obere Bildhälfte-Mitte** (vertikal etwa auf
  35–45 % Höhe). Grund: Am Gerät wird unten bei Tastendruck kurz eine Statusleiste
  eingeblendet — das Gesicht muss darüber frei bleiben.
- **Konsistente Registrierung:** In allen Posen sitzt die Katze an derselben Stelle
  und in derselben Größe, damit das Umschalten zwischen Posen nicht „springt".

---

## 4. Geforderte Posen (Deliverables)

Eine Datei pro Pose, Namensschema exakt wie in der Spalte „Dateiname".
Gleicher Charakter, gleiche Größe/Position in allen.

### Stufe A — Pflicht (5 statische Stimmungen)

| Dateiname          | Stimmung        | Bildbeschreibung                                                                 |
|--------------------|-----------------|-----------------------------------------------------------------------------------|
| `cat_content.png`  | zufrieden (Default) | ruhig sitzend, entspannte Augen, leichtes Lächeln, Schwanz ordentlich anliegend |
| `cat_happy.png`    | glücklich       | strahlende Augen (z. B. `^ ^`-artig), breites Lächeln, Schwanz aufgestellt, evtl. kleines Herz-Symbol über dem Kopf |
| `cat_hungry.png`   | hungrig         | sehnsüchtiger Blick, Blick leicht nach unten, ein leeres Fressnäpfchen oder ein kleines „!" daneben |
| `cat_sleep.png`    | schläft         | zusammengerollt, Augen geschlossen (`-` `-`), ein bis drei „z" über dem Kopf     |
| `cat_sad.png`      | maximal traurig | hängende Ohren, große traurige Augen, ein Tränen-Tropfen, Schwanz eingezogen. **Wichtig: traurig, aber immer noch süß — die Katze stirbt nie, das ist der tiefste Zustand.** |

### Stufe A (Teil 2) — Pflicht (3 Aktions-Posen)

Ebenfalls Pflicht fürs MVP. Jeweils **ein einzelnes Standbild** (keine Animation) —
es wird nach einem Tastendruck ~1–1,5 s gezeigt. Gleicher Charakter, gleiche Größe
und Position wie die Stimmungs-Posen.

| Dateiname       | Aktion      | Bildbeschreibung                                                                                   |
|-----------------|-------------|-----------------------------------------------------------------------------------------------------|
| `cat_eat.png`   | fressen     | Kopf leicht gesenkt zu einem **klar erkennbaren, fetten** Fisch oder Fressnapf davor, Maul leicht geöffnet (am Bissen), zufriedener Ausdruck. |
| `cat_play.png`  | spielen     | aufgerichtet/verspielt, **eine Pfote erhoben** zum Prankenschlag, ein **großes, fettes Wollknäuel** in Reichweite, fröhlicher, wacher Ausdruck. |
| `cat_purr.png`  | schnurren   | Kopf leicht geneigt, Augen zufrieden **geschlossen** (Bögen), ein bis zwei **große, fette Herzen** über dem Kopf. Reaktion aufs Streicheln. |

**Wichtig für alle drei:** Das Requisit (Fisch/Napf, Wollknäuel, Herz) muss groß
und fett sein (≥ ~18 px im Zielbild). Keine feinen Zierdetails — sie überleben die
1-bit-Wandlung nicht (siehe Abschnitt 1).

### Stufe B — optional, später (2. Frame je Aktion für Mikroanimation)

Nur falls später doch eine kurze Animation gewünscht ist (mit sichtbarem E-Paper-
Flackern). Jeweils ein zweites Frame, das sich nur in **einem** Detail vom
Standbild unterscheidet:

| Dateiname          | Basis          | Frame-Unterschied                                          |
|--------------------|----------------|-------------------------------------------------------------|
| `cat_eat_2.png`    | `cat_eat.png`  | Maul geschlossen (Kaubewegung)                              |
| `cat_play_2.png`   | `cat_play.png` | Pfote in der anderen Position (Prankenschlag)              |

---

## 5. Explizite Verbote (Guardrails)

- ❌ **Keine Farbe.** Nichts außer Schwarz und Weiß.
- ❌ **Kein Antialiasing / keine weichen Kanten / keine Unschärfe.**
- ❌ **Keine Grauflächen, keine Farbverläufe, keine Schlagschatten, kein Glow.**
- ❌ **Kein fotorealistischer Stil, keine 3D-Optik, kein gerendertes Licht.**
- ❌ **Kein eingebauter Text/UI** (kein Name, keine Balken, keine Zahlen im Bild) —
  Titel und Statusanzeige zeichnet die Firmware selbst. Erlaubt sind nur die kleinen
  Stimmungs-Symbole (Herz, „z", „!", Tränentropfen, „~").
- ❌ **Nichts berührt den Bildrand**, kein Rahmen ums Bild.
- ❌ **Keine zu feinen Details** (< ~3 px im Zielbild), sie verschwinden bei 1-bit.
- ❌ **Charakter nicht zwischen Posen verändern** (gleiche Katze, gleiche Größe/Position).

---

## 6. Definition of Done (Checkliste vor Übergabe)

- [ ] Alle **8 Pflicht-Posen** geliefert: 5 Stimmungen + 3 Aktions-Posen (Stufe A).
- [ ] Jede Datei quadratisch, weißer Hintergrund, korrektes Namensschema.
- [ ] Nur Schwarz/Weiß-Wirkung — Bild bliebe auch ohne Grautöne erkennbar.
- [ ] Katze in allen Posen gleich groß, gleich positioniert, gleicher Charakter.
- [ ] Gesicht in der oberen Bildhälfte-Mitte, ringsum Rand frei.
- [ ] Kein eingebauter Text außer den erlaubten Stimmungs-Symbolen.
- [ ] Silhouette allein erkennbar; kräftige Linien; keine Feinstdetails.

---

## 7. Fertiger Kurz-Prompt (zum direkten Einfügen in ChatGPT)

> Zeichne eine niedliche, kleine Katze im Stil von hochkontrastigem Schwarz-Weiß-
> Retro-Pixelart (Game-Boy-/Playdate-Optik). Nur reines Schwarz auf reinem Weiß,
> **kein** Grau, **kein** Antialiasing, keine Verläufe, keine Schatten, flache
> solide Flächen mit kräftigen Linien. Weißer Hintergrund, quadratisches Bild, die
> Katze zentriert und vollständig innerhalb der mittleren 75 % (rundum Rand frei),
> Gesicht in der oberen Bildhälfte. Frontale, freundliche, rundliche Katze mit
> großen Augen. Kein Text, keine UI, kein Rahmen. Liefere dieselbe Katze in diesen
> Posen als separate Bilder — 5 Stimmungen: (1) zufrieden, (2) glücklich mit
> kleinem Herz, (3) hungrig mit leerem Napf, (4) schlafend eingerollt mit „z z z",
> (5) sehr traurig mit Tränentropfen und hängenden Ohren (aber weiterhin süß) —
> und 3 Aktions-Posen: (6) fressend an einem fetten Fisch/Napf, (7) spielend mit
> erhobener Pfote an einem großen Wollknäuel, (8) schnurrend mit geschlossenen
> Augen und großen Herzen. Alle Requisiten groß und fett, keine feinen Details.

---

*Nach Lieferung wandelt ein separates Skript die PNGs in das geräteeigene
1-bit-Format (row-major, MSB-first, 1 = schwarz) und erzeugt die C-Header
(`cat_content.h` …) für `drawBitmap1BPP`.*
