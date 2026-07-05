# Anforderungs- & Strukturdokument — „Nekogotchi" (Tamagotchi-Katze)

Ein kleines, komplett **offline** laufendes Gimmick für das Pala-Note-Gerät: eine
virtuelle Katze, die man füttert, mit ihr spielt und sie streichelt. Sie „lebt"
über den Deep-Sleep hinweg weiter, weil das Gerät eine echte Uhr (RTC) besitzt.

Dieses Dokument beschreibt **Verhalten, Datenmodell, Steuerung und Software-
Struktur**. Die Grafik-Vorlagen sind separat in `cat_sprite_requirements.md`
spezifiziert.

---

## 1. Gesetzte Entscheidungen (Rahmen)

Diese Punkte sind entschieden und bilden die Leitplanken:

- **Kein Tod.** Der schlechteste Zustand ist „maximal traurig". Die Katze stirbt,
  verhungert oder verschwindet nie. Aus jedem Zustand ist Erholung möglich.
- **Sichtbarer Menüpunkt** „Cat" im Hauptmenü (kein verstecktes Easter-Egg).
- **Stats nur auf Tastendruck.** Der Hauptbildschirm zeigt die Katze groß; die
  Zahlen/Balken werden nur auf Anforderung als Overlay eingeblendet.
- **Rein offline.** Kein WLAN, kein Server, keine Cloud. Berührt den bestehenden
  Notiz-/Aufnahme-Code nicht.
- **Batterie-respektierend.** Kein Dauer-Betrieb, keine Animationsschleife. Nutzt
  denselben Deep-Sleep-Mechanismus wie der Rest des Geräts.
- **Sprite-basiert** (1-bit-Bitmaps über `drawBitmap1BPP`), nicht ASCII.

---

## 2. Zustandsmodell der Katze

Drei Kernwerte, jeweils Ganzzahl **0–100**:

| Wert          | Bedeutung                        | steigt durch      | sinkt/ändert durch          |
|---------------|----------------------------------|-------------------|------------------------------|
| `hunger`      | Sättigung (100 = satt, 0 = hungrig) | Füttern         | Zeitverlauf                  |
| `happiness`   | Laune                            | Spielen, Streicheln | Zeitverlauf                |
| `energy`      | Energie/Wachheit                 | Zeitverlauf (Ruhe) | Spielen                    |

Zusätzlich (nicht als Balken angezeigt):

- `bornEpoch` — Zeitpunkt der „Geburt" (erste Initialisierung), für das Alter.
- `lastSeenEpoch` — Zeitpunkt der letzten Berechnung, Basis für den Zeitverlauf.
- Alter (abgeleitet) = `(now - bornEpoch) / 86400` in Tagen.

### 2.1 Zeitverlauf (Decay) — Beispielwerte, alle in `config.h` einstellbar

Profil: **genügsam** — einmal am Tag Aufmerksamkeit reicht, die Katze verlangt
nicht mehrfach täglich Zuwendung.

Bei jedem Betreten des Katzen-Screens wird die verstrichene Realzeit seit
`lastSeenEpoch` bestimmt und einmalig verrechnet:

| Größe        | Rate (pro Stunde) | Effekt                                      |
|--------------|-------------------|----------------------------------------------|
| `hunger`     | −3 / h            | von voll bis „hungrig" (<30) erst nach ~20 h |
| `happiness`  | −2 / h            | fällt langsam, „traurig" erst nach ~35 h     |
| `energy`     | +8 / h            | erholt sich im „Nichtstun" (Ruhe)            |

Startwerte (Erststart): `hunger=85, happiness=85, energy=90`.
Alle Werte werden hart auf **0–100** geklemmt.

**Wichtige Schranke:** Der verrechnete Zeitraum wird auf **max. 48 h** gedeckelt.
Wer das Gerät wochenlang liegen lässt, findet die Katze „maximal traurig" vor —
nicht in einem undefinierten Zustand.

### 2.2 Aktionen — Beispielwerte, in `config.h` einstellbar

| Aktion        | Effekt                                   |
|---------------|-------------------------------------------|
| Füttern       | `hunger += 50`  (eine Fütterung hält ~1 Tag) |
| Spielen       | `happiness += 20`, `energy −= 15`         |
| Streicheln    | `happiness += 10`                         |

### 2.3 Stimmung (Mood) — abgeleitet, bestimmt das angezeigte Sprite

Priorität von oben nach unten (erste zutreffende Regel gewinnt):

| Reihenfolge | Bedingung                                   | Sprite / Stimmung |
|-------------|---------------------------------------------|--------------------|
| 1           | direkt nach einer Aktion (kurzes Fenster)   | Aktions-Pose (fressen / spielen / schnurren) |
| 2           | `energy < 20` **oder** Nachtstunde (opt.)   | `cat_sleep`        |
| 3           | `happiness < 15` **und** `hunger < 15`      | `cat_sad` (Boden)  |
| 4           | `hunger < 30`                               | `cat_hungry`       |
| 5           | `hunger > 70` **und** `happiness > 70`      | `cat_happy`        |
| 6           | sonst                                       | `cat_content`      |

„Maximal traurig" (`cat_sad`) ist der tiefste Zustand — nie schlimmer.

---

## 3. Zeit & Persistenz

### 3.1 Zeitquelle

Die reale Uhr läuft im Deep-Sleep weiter (PCF85063-RTC-Chip). Genutzt werden die
**bereits vorhandenen** Funktionen aus `src/app/rtc.*`:

- `bool rtcReadUtcTm(struct tm* out)` — aktuelle UTC-Zeit vom Chip lesen.
- `time_t utcTmToEpoch(struct tm utc)` — in Epoch-Sekunden wandeln.

Damit: `now = utcTmToEpoch(t)` nach erfolgreichem `rtcReadUtcTm(&t)`.

### 3.2 Speicherformat

Analog zum bestehenden Stil (`index.csv`, `tags.txt`) **eine einzige Textzeile**,
kein JSON-Parser nötig. Datei: **`/pet.dat`** im SD-Wurzelverzeichnis.

```
v1,<bornEpoch>,<lastSeenEpoch>,<hunger>,<happiness>,<energy>
```

- `v1` = Formatversion (für spätere Migration).
- Schreiben nach jeder Aktion und beim Verlassen des Screens.

### 3.3 Erststart / Sonderfälle

| Fall                                   | Verhalten                                                       |
|----------------------------------------|-----------------------------------------------------------------|
| `/pet.dat` fehlt                       | neu anlegen: `hunger=80, happiness=80, energy=90`, `born=now`   |
| Uhr noch nie gestellt (Zeit ungültig)  | **kein** Decay; `born`/`lastSeen` erst setzen, wenn Zeit gültig |
| `now < lastSeenEpoch` (Uhr rückwärts)  | verstrichene Zeit auf 0 klemmen                                 |
| verstrichene Zeit sehr groß            | auf 48 h deckeln (siehe 2.1)                                    |
| SD nicht verfügbar / Schreibfehler     | Feature läuft nur im RAM weiter, keine Persistenz, kein Absturz |

„Zeit ungültig" heißt praktisch: Jahr < 2021 aus `rtcReadUtcTm`. In diesem Fall
lebt die Katze normal (Stimmung `content`), altert aber nicht, bis einmal via
**Sync** (bestehender Menüpunkt, NTP) die Uhr gestellt wurde.

---

## 4. Steuerung & Interaktion

Es gibt genau zwei Tasten. Die Belegung folgt **exakt der bestehenden Konvention**
des Geräts (`readButtonEvent`, Events `EV_SINGLE/EV_LONG/EV_DOUBLE`):

- **PWR (single)** = weiterschalten / Auswahl bewegen
- **REC (single)** = auswählen / ausführen
- **REC (lang oder doppelt)** = zurück

### 4.1 Bedienmodell (wie beim Original-Tamagotchi)

Am unteren Rand liegt eine schmale **Aktionsleiste** mit vier Einträgen; der
aktuell gewählte ist hervorgehoben:

```
[ Füttern ] [ Spielen ] [ Streicheln ] [ Stats ]
```

| Eingabe            | Wirkung                                                         |
|--------------------|-----------------------------------------------------------------|
| **PWR single**     | Auswahl in der Aktionsleiste eins weiter (umlaufend)            |
| **REC single**     | gewählte Aktion ausführen:                                      |
|                    | • Füttern → `hunger +=`, kurze Fress-Pose                       |
|                    | • Spielen → `happiness +=`, `energy −=`, Spiel-Pose             |
|                    | • Streicheln → `happiness +=`, Schnurr-Pose                     |
|                    | • Stats → Stats-Overlay einblenden                              |
| **REC lang/doppelt** | zurück ins Hauptmenü (`STATE_MENU`)                          |

Das ist deckungsgleich mit der Menü-/Settings-Bedienung (PWR blättert, REC wählt,
REC lang/doppelt zurück) — vertraute Haptik, kein neues Bedienkonzept.

### 4.2 Warum „Stats" als Aktionseintrag

So bleibt die Vorgabe „Stats nur auf Tastendruck" erfüllt, ohne eine dritte Geste
zu erfinden, die es auf zwei Tasten nicht gibt. Standardbild = Katze groß, keine
Zahlen. Stats erscheinen nur, wenn man den Eintrag „Stats" ausführt.

---

## 5. Bildschirm-Layout (200 × 200) & Rendering

### 5.1 Zonen

```
┌───────────────────────────┐  y=0
│  Titelzeile: "CAT"  ·Alter │  ~24 px  (Firmware zeichnet, drawHeader)
├───────────────────────────┤  y=26
│                           │
│        KATZEN-SPRITE       │  Sprite-Box 150×150,
│      (mittig, Stimmung)    │  zentriert bei x=25, y≈30
│                           │
├───────────────────────────┤  y≈176
│  Aktionsleiste (Auswahl)   │  ~24 px  (drawTinyHint-Stil)
└───────────────────────────┘  y=200
```

- Sprite gezeichnet mit `drawBitmap1BPP(x0, y0, bits, bw, bh, BLACK)`.
  Origin horizontal zentriert: `x0 = (200 - bw) / 2`.
- Sprite-Format = wie `logo_bitmap.h`: row-major, MSB-first, 1 = schwarz.

### 5.2 Stats-Overlay (nur auf „Stats")

Optik: **funktional-verspielt mit Maß** (siehe kritische Bewertung in 5.4). Drei
kräftige, beschriftete Balken (Hunger / Laune / Energie, 0–100) plus Alter in
Tagen. Je Balken **ein** großes, fettes Icon als Label (Fisch / Herz / Blitz),
mindestens ~18 px, keine feinen Verzierungen. Verlassen durch einen beliebigen
weiteren Tastendruck → zurück zum Hauptbild.

### 5.3 Refresh-Strategie

- Pro Zustandswechsel **ein** Partial-Refresh (`refresh()` → `EPD_DisplayPart`).
- Gegen Ghosting alle N Redraws (z. B. beim Betreten des Features) ein voller
  Refresh (`clearWhite()` → `EPD_Clear` + Vollbild).
- **Keine** freilaufende Animationsschleife. Eine Aktions-Pose ist **ein einzelnes
  Standbild**, das nach dem Tastendruck ~1–1,5 s gehalten wird, dann zurück zu
  `CAT_MAIN`. Bewusst **kein** Mehr-Frame-Loop — Begründung in 5.4.

### 5.4 Kritische Bewertung: was das 1-bit-E-Paper wirklich hergibt

200 × 200 ist für **eine** Figur gar nicht so wenig (der Game Boy kam mit
160 × 144 aus). Die echten Grenzen sind nicht die Pixelzahl, sondern:

- **Kein Grau, nur Dithering.** „Verspielte" Feindetails (kleine Fischchen,
  filigrane Herzchen, dünne Glanzlichter) werden auf 1-bit matschig. Was
  funktioniert: **große, fette, flächige Icons** ohne Innendetail.
- **Mindestgröße.** Alles unter ~16–18 px liest sich schlecht. Ein verspieltes
  Dashboard aus vielen kleinen Symbolen ist damit raus; wenige große schon drin.
- **Langsamer Refresh + Ghosting.** Jeder Frame flackert sichtbar (~0,3–0,6 s).
  Ein Mehr-Frame-Loop wirkt darum eher nervös/blinkend als „lebendig". Ein
  **einzelnes klares Standbild** pro Aktion liest sich ruhiger und besser.

**Konsequenz (bewusst gewählt):**
- Stats-Overlay = **funktional mit wenigen großen Icons**, nicht als illustriertes
  Cockpit. „Verspielt" ja, aber reduziert und fett.
- Aktions-Feedback = **ein** aussagekräftiges Standbild statt Animation. Die
  2-Frame-Variante bleibt eine optionale Spielerei für Stufe 2, falls das Flackern
  akzeptiert wird.

---

## 6. Software-Struktur

### 6.1 Neues Modul

Ein in sich geschlossenes Modul, analog zu `notes`/`record`:

```
src/app/pet.h
src/app/pet.cpp        (Modell + Rendering + Button-Dispatch)
src/app/cat_sprites/   (cat_content.h, cat_happy.h, … via drawBitmap1BPP)
```

Der Katzen-Zustand lebt als `static` in `pet.cpp` (nicht global), damit `globals.h`
unberührt bleibt.

Vorgeschlagene öffentliche API (`pet.h`):

```c
void petEnter();     // Screen betreten: laden, Decay verrechnen, zeichnen
void petLoop();      // im Main-Loop bei STATE_CAT: Tasten auswerten, reagieren
```

Interne Bausteine (in `pet.cpp`): `petLoad()`, `petSave()`, `petApplyDecay(now)`,
`petMood()`, `petDrawMain()`, `petDrawStats()`, `petDoAction(sel)`.

### 6.2 Integrationspunkte im Bestand (exakte Stellen)

| Datei              | Änderung                                                                 |
|--------------------|--------------------------------------------------------------------------|
| `types.h`          | `AppState` um `STATE_CAT` erweitern                                       |
| `types.h`          | `MENU_COUNT` von `4` auf `5` erhöhen                                      |
| `pala_note.ino`    | `MENU_ITEMS[]` um `"Cat"` ergänzen (am Ende, Index 4)                     |
| `pala_note.ino`    | im `STATE_MENU`-Handler: bei `menuCursor == 4` → `petEnter()`, `state = STATE_CAT` |
| `pala_note.ino`    | im `loop()`: `else if (state == STATE_CAT) petLoop();`                    |
| `pala_note.ino`    | `#include "src/app/pet.h"` im Include-Block                              |
| `config.h`         | neue einstellbare Konstanten (Decay-Raten, Aktions-Werte, Startwerte, Pfad `/pet.dat`, 48-h-Cap) |

Wiederverwendete vorhandene Bausteine: `drawBitmap1BPP`, `clearWhite`, `refresh`,
Zeichen-Primitive aus `draw.h`, `drawHeader`/`drawTinyHint` aus `ui.h`,
`rtcReadUtcTm`/`utcTmToEpoch` aus `rtc.h`, `readButtonEvent` aus `buttons.h`,
Sounds aus `sounds.h` (z. B. `soundSelect`/`soundNext`/`soundBack`).

### 6.3 Interner Sub-Zustandsautomat (innerhalb `STATE_CAT`)

```
CAT_MAIN  ──REC(Füttern/Spielen/Streicheln)──▶ CAT_ACTION ──(nach <1,5 s)──▶ CAT_MAIN
CAT_MAIN  ──REC(Stats)────────────────────────▶ CAT_STATS  ──(beliebige Taste)─▶ CAT_MAIN
CAT_MAIN  ──PWR────────────────────────────────▶ CAT_MAIN  (Auswahl weiter)
CAT_MAIN  ──REC lang/doppelt───────────────────▶ zurück zu STATE_MENU
```

### 6.4 Deep-Sleep-Verhalten

`STATE_CAT` ist von der bestehenden Inaktivitäts-Logik erfasst: nach
`ULTRA_SLEEP_MS` (120 s) ohne Tastendruck geht das Gerät wie überall in den
Deep-Sleep. Jeder Tastendruck ruft (über `readButtonEvent`) `resetActivity()` auf.
Beim nächsten Betreten des Screens wird die verstrichene Realzeit verrechnet — die
Katze ist entsprechend gealtert. Kein Sonderfall nötig.

---

## 7. Umfang

### Stufe 1 — MVP (Ziel)
- `STATE_CAT` + Menüpunkt „Cat".
- Datenmodell `hunger/happiness/energy` (genügsames Profil), Decay über Realzeit,
  Persistenz `/pet.dat`.
- **8 Sprites:** 5 Stimmungen (`content/happy/hungry/sleep/sad`) + **3 Aktions-Posen**
  (`eat/play/purr`), jeweils als Einzel-Standbild (siehe 5.3/5.4).
- Aktionen Füttern / Spielen / Streicheln + Stats-Overlay (funktional-verspielt).
- Steuerung nach bestehender Konvention.

### Stufe 2 — Extras (optional, später)
- Aktions-**Mikroanimation** (2. Frame je Aktion — nur falls das E-Paper-Flackern
  akzeptiert wird, siehe 5.4).
- **SHTC3**-Temperatur: unter Schwellwert Zitter-Pose (`brr`).
- **Nacht** (RTC-Stunde 22–7): Default-Schlafpose.
- **Alters-Stufen** (Kitten < 3 Tage → Katze): kosmetisch anderes Sprite-Set.
- Eigene niedliche Sounds für die Aktionen.

---

## 8. Entscheidungen (geklärt)

1. **Decay-Tempo:** genügsam — einmal täglich reicht (Raten in 2.1).
2. **Aktions-Posen:** im MVP enthalten, als Einzel-Standbilder `eat/play/purr` (5.3).
3. **Stats-Overlay:** funktional-verspielt mit wenigen großen Icons — bewusst
   reduziert wegen der 1-bit-Grenzen (5.2 / 5.4).

Offen bleibt nur die Feinjustage der genauen Zahlenwerte nach dem ersten realen
Test am Gerät.

---

## 9. Datei-Referenzen

- Grafik-Anforderungen: `docs/cat_sprite_requirements.md`
- Sprite-Format-Vorbild: `logo_bitmap.h`
- Zeichen-Primitive & Sprites: `src/app/draw.{h,cpp}` (`drawBitmap1BPP`, `refresh`, `clearWhite`)
- UI-Bausteine: `src/app/ui.{h,cpp}` (`drawHeader`, `drawTinyHint`)
- Zeit/RTC: `src/app/rtc.{h,cpp}` (`rtcReadUtcTm`, `utcTmToEpoch`)
- Tasten: `src/app/buttons.{h,cpp}` (`readButtonEvent`)
- Konstanten: `config.h`
