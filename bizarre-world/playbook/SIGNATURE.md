> **Stand 18.12.2026 abends – Signature V2:** Standard ist **Variante „M“** (Schwarz-Weiß-Manga, aus A weiterentwickelt nach
> Nutzer-Wunsch: kürzerer weißer Übergang, größere BIZARRE-Schrift, Kameraimpuls, Lautwort „ドン!“, Sound mit Whip).
> Regeln: `REGELN.md` S7–S13. Einbau: `img = signature.apply(img, t - t0, "M", focus=(x, y) von Tikos Gesicht)` im `overlays()`
> des ersten Shots, `t0` = BIZARRE-Anfang − 0,06 s; Sound `audio2.signature_sting()` (V2) bei `t0`, Gain 0,42.
> Zeitplan M: 0,00 Blitz (1 Frame) + Punch-in · 0,03–0,25 Buchstaben schlagen ein · 0,06 „ドン!“ · bis 0,60 Manga-Bild ·
> 0,60–0,72 zurück zur Farbe mit Rück-Snap (Whip) · BIZARRE blendet bis ~0,84 aus. Erstes Beispiel: EP009 Hook `H3M`.
> Die Varianten A/B/C unten bleiben als Archiv.

# Signature „In this BIZARRE world…“ (seit 18.12.2026, Regeln S1–S6 in `REGELN.md`)

Ziel: Zuschauer erkennen BizarreWorld in der ersten Sekunde, ohne Intro, ohne Logo, ohne Unterbrechung.
Wiedererkennung entsteht durch **drei feste Bausteine**, die in jeder Folge gleich sind:

1. **Der Satz:** „In this BIZARRE world, <Regel>.“ – erster Satz, erstes Wort bei 0,0 s.
2. **Das Wortbild:** „BIZARRE“ in eigener Schockschrift (gelb→orange Verlauf, dicke Tusche-Kontur, 3D-Kante in Dunkelrot,
   jede Buchstabe leicht schief), oberes Bilddrittel (y ≈ 470), nie in der Untertitelzone. Das Untertitel-Wort „BIZARRE“
   wird dafür ausgeblendet (`SIGNATURE` in `episode.py`, `post.py`).
3. **Der Sound:** `signature_sting` (eigene Synthese, fester Seed): Ansaugen 0,12 s → Einschlag (Sub-Drop, Trommel, Metall-Klang)
   + schräger Bläser-Akkord (Tritonus) + fallendes „dun-DUN“ + heller Glanz. ~1 s, immer gleich.

Die **Bildbehandlung** wechselt je nach Stimmung der Folge (Variante A/B/C). Code: `engine/signature.py`
(`SIG.apply(img, t - t0, variant, focus)` in `overlays`), Sound: `audio2.sfx_v2("signature_sting")`.

## Timing (bei Adam ×1,20)

| Zeit | Ton | Bild |
|---|---|---|
| 0,00 s | „In this …“ | Frame 0: das absurde Ereignis läuft schon (Regel K3) |
| ≈ 0,30 s | „bi-“ | Signature-Start `t0` = Wortbeginn − 0,06 s; Sting-Ansaugen |
| ≈ 0,42 s | „-ZAAAR-“ (übertrieben gedehnt, lauter) | Einschlag: Sting + Bildeffekt auf Maximum, Buchstaben schlagen ein |
| ≈ 0,9 s | „-re“ | Buchstaben stehen, Bild verzerrt |
| ≈ 1,1–1,35 s | „… world, …“ | Effekt klingt aus, Welt kommt zurück, die Regel läuft weiter |
| bis 3,0 s | „… everyone has a price.“ | Regel im Bild sichtbar (Zahl/Objekt groß) |

Stimme: das Wort BIZARRE mit `[dramatic, over-the-top]` sprechen lassen, gedehnt (~0,6 s statt 0,4 s).
Bei Platzhalterstimmen wird das Wort per Wortzeiten um ×1,3 gedehnt und +3 dB angehoben (Vorschau-Werkzeug `episodes/ep009/sigvo.py`).

## Die drei Varianten

| | A „Panel-Slam“ | B „Realitätsriss“ | C „Schock-Aura“ |
|---|---|---|---|
| Idee | Die Welt friert kurz als Manga-Panel ein | Die Welt selbst verbiegt sich | Die Handlung läuft weiter, die Welt bebt |
| Bild | Tusche + Rasterpunkte auf Papier, radiale Speedlines, gekippter Panelrahmen, Weißblitz, Wackeln | Strudel um die Hauptfigur, RGB-Versatz, Glitch-Streifen, 1 invertierter Frame, Gummiband-Rücksprung | Punch-in-Zoom + 3° Kippen, warme Vignette, eigene Zackensterne mit Pfeil-Kerben pulsieren am Rand |
| Buchstaben | schlagen einzeln ein (B-I-Z-A-R-R-E, 32 ms versetzt), Überschwinger | wabbeln wie Gelee, RGB-Geister | steigen von unten mit brennender Kontur, vibrieren |
| Passt zu | Comedy, absurde Regel, Pointe | Mystery, „die Welt stimmt nicht“ | Action, Gefahr, große Wendung |
| Risiko | Schwarzweiß kann auf dunklen Sets matschig wirken (Auto-Level ist eingebaut) | stärkster Effekt, kann bei Wiederholung nerven | am wenigsten „Manga“, am ehesten generisch |

Gemeinsam: ≤ 1,05 s, kein Lila (Lila gehört Oma), nur eigene Zeichnungen, Schrift Inter Display (lizenziert, wie die Untertitel).
Inspiration Manga/Anime (Speedlines, Raster, Schockschrift), **keine Kopie** fremder Panels, Figuren, Schriftzeichen oder Sounds.

## Einbau in eine Folge

```python
# episode.py
SIGNATURE = dict(variant="A", shot="H01")          # blendet das Untertitel-Wort BIZARRE aus
SFX += [("H01", t0 + 0.0, "signature_sting")]      # Ansaugen ab t0, Einschlag 0,12 s später auf „ZAR“

# Shot H01
import signature as SIG
def overlays(self, img, t, info):
    return SIG.apply(img, t - T0_BIZARRE, "A", focus=self.focus_px(info))
```
