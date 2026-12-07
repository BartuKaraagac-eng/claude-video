# CINEMATIC LEGO HYBRID – MASTER

Verbindlicher Qualitätsmaßstab für jeden Clip. Ergänzt `TIKO_DESIGN.md` (Design Lock), ersetzt ihn nicht.

## Vorgaben (Brief)

**Visuelles Design:** authentische Minifiguren-Proportionen, hochwertige Kunststoffmaterialien, filmische
Beleuchtung und realistische Schatten, vollständig konsistente LEGO-Umgebung, einheitliche Charaktermodelle
und Farben. Keine eigenmächtigen Designveränderungen.

**Animationsstil:** flüssige, hochwertige 3D-Bewegungen, ausdrucksstarke Posen und Gesten, natürliches
Zusammenspiel aller Körperbewegungen, glaubwürdige Gewichtsverlagerung, präzise Übergänge. Dezente
Stop-Motion-Anmutung durch Timing und Posing, niemals zufälliges Ruckeln.

**Charakteranimation:** jede Figur hat eine erkennbare Persönlichkeit; Gesten, Kopfbewegungen und Reaktionen
passen zur Situation.

**Kamera:** filmische Perspektiven, durchdachte Bildkompositionen, gezielte Kamerabewegungen.

**Sound:** passende Umgebungsgeräusche, Bewegungsgeräusche, Musik und gezielte Comedy-Soundeffekte.

**Qualitätskontrolle:** Charakterkonsistenz, LEGO-Proportionen, Bewegungsqualität, Übergänge, Kamera,
Beleuchtung, Materialien und Sound prüfen. Freigegebene Charakterdesigns nie eigenmächtig verändern.

## Umsetzung im Code

| Vorgabe | Wo / wie |
|---|---|
| Design Lock | `mfig.py`: Figuren, Proportionen, Farben, Gelenke unverändert. Nur echte Minifiguren-Gelenke (Hüfte, Schulter-Pitch, Handgelenk, Nacken-Yaw) + Ganzkörper-Bewegung. Neue Gesichtsausdrücke sind Animation, kein Design. |
| Filmisches Licht | `r3d2.render`: Key/Fill/Rim, Schatten, ACES, Bloom, Schärfentiefe, Vignette. `cine.grade`: sehr leichte Split-Tönung (kühle Schatten, warme Lichter), für alle Clips gleich. |
| Flüssig, kein Ruckeln | Posen auf Einsen (30 fps). Keyframes mit monotoner kubischer Interpolation (`key`), Feder-Nachschwinger (`spring`), Handgelenk-Overlap (`overlap`). Prozeduraler Gang zeitlich geglättet (`walk_smooth`), Gewichtsverlagerung mit Vorlauf. Kein Zufall pro Frame: Effekte (Staub, Schriftzittern) sind deterministisch. |
| Stop-Motion-Anmutung | über Timing und Posing: klare Halte-Posen, schnelle Akzente, Überschwinger – nicht über ausgelassene Frames. |
| Sound | `sounddesign.py`: Atmo (Vögel, Wind), Musik (Marimba, Zupfbass, Percussion, im Looktest auf Tikos Schritte getaktet), Foley (Plastik-Schritte, Wuschs, Klicks), Comedy-SFX (Tape-Stop, Slide-Whistle, Record-Scratch, Sparkle, Ta-da). Alles synthetisiert, keine fremden Samples. |

## Konventionen (verbindlich)

- `lean` in `pose()`: **positiv = nach hinten, negativ = nach vorn** (gemessen: lean +20 setzt den Kopf 2,66 hinter die Füße).
  Oberkörper nach vorn neigen und die Beine im Hüftgelenk gegendrehen (`LEG_COMP` in `sprint.py`), damit sie unter dem Körper bleiben.
- Vor jeder Abgabe prüfen, ob die Neigung zur Absicht passt (Kopf vor/hinter den Füßen in Laufrichtung).

## QC-Werkzeuge

```bash
python3 qc_motion.py lookclip3 3.6,5.4,6.6   # Ruck-Detektor: plötzliche Geschwindigkeitswechsel außerhalb von Schnitten
python3 qc_feet.py lookclip3 tiko_pose 0 3.6  # Bodenkontakt: Standfuß rutscht <= 0,06 / Frame
python3 qc_feet.py sprint tiko_pose 0.75 3.75 0.4   # mit Flugphase: echte Bodenhöhe als 5. Argument
python3 sounddesign.py look out.wav           # Mix neu erzeugen (Pegel: Musik unter Foley, Peak -1 dBFS)
```

Vor jeder Abgabe zusätzlich: Kontaktabzug aus dem fertigen Video (Komposition, Licht, Materialien, Konsistenz).
