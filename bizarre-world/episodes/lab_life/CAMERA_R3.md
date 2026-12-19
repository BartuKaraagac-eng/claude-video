# CAMERA R3 - Kamera/Bildaufbau der Labor-Szenen (18.12.2026)

Plan mit fertigem Code. `lab.py` wurde NICHT geaendert. Der Block unten ersetzt die Klassen `L1C`..`L5C` in `lab.py`
(gleiche Namen/Imports: `CC`, `cc`, `WY`, `DUR`, `SI3`, `tiko3_pos`, `L*A`). Eingefuegt per `exec` in den `lab`-Namespace getestet,
Frames mit den neuen Kameras gerendert (`BW_DRAFT=0.35`) und gegen die Projektion geprueft.

Messwerte der Figuren (aus Projektion + Rendern kalibriert, NICHT 12,5): Tiko Muetze 10,0 / Augen 8,2 / Mund 7,4; Schwester Scheitel 7,8;
Bill 10,0; Passant 9,3 (alle ueber WY). `figure_items(height=12.5)` ueberschaetzt das: Hoehen bitte so setzen.
Prozentwerte: Mund-Position (x%, y% von oben), Scheitel y%, Fuss y%. Untertitelzone = y > 66 %.

## Grundidee (warum die R2-Kamera nur "naeher" war)
`compose()` zaehlt jede Seitenbreite in x-Richtung. Eine Figurenreihe in 9:16 zwingt dann zu weitem Bild. Loesung je Szene: Blickwinkel
so waehlen, dass die Handlung in der Tiefe liegt und beide Gesichter 3/4 zur Kamera stehen; Schnitt statt Drehung, wenn der Beat die
Figur wechselt; Fussboden nur, wo er die Geschichte traegt (L1 warten, L3 gehen).

## L1 Tiko wartet
Bildidee: Tiko steht links im Bild (43 %), der Raum rechts ist sein Blickraum zur Strasse; die Hupe links loest den Blick aus, dann Ausatmen.
Fuesse drin (warten = stehen), Figur ca. 61 % statt 80 % (R2 "etwas zu nah"). Langsamer Push-in (8 %) baut Erwartung auf, ruhig.
Projektion: t=0 Mund (43,31) Scheitel 15 Fuss 76; t=1.4 (42,31) 14 / 76; t=2.9 (42,30) 12 / 78. Gesicht nie unter 31 %.
cinecam.qc: EMOTIONAL_PUSH_IN orbit 0.3 pan 0.3 lens 0 rev 0 jerk 3.2 ok.

## L2 Dialog
Bildidee: Zweier, Kamera 14 Grad auf der Seite der Schwester (Tiko links, sie rechts, leicht naeher), beide Gesichter 3/4, Blickachse
Tiko -> Schwester diagonal durch das Bild. Groessere Winkel (26/44 Grad) drehen sie weg (Gesicht verloren, im Test gesehen); `compose()`
mit +44 Grad gab ein Bild mit ihrem Hinterkopf. Push-in 12 % landet auf ihrem Lachen (1.5 s) und Tikos Stolz (1.9 s).
Projektion: t=0 Tiko Mund (25,38) Scheitel 21 / Schwester (78,49) Scheitel 35; t=1.5 (23,37) / (80,49); t=2.9 (22,36) / (82,49). Fuesse 85-93 %.
cinecam.qc: PUSH_IN orbit 0.4 pan 0.4 rev 0 jerk 4.3 ok.

## L3 Laufen
Bildidee: zwei Einstellungen. (1) 0-1.2 s: Tracking auf Tiko, er laeuft von links ins Bild (Blickraum rechts), Schwester kommt von rechts ins
Bild. (2) Schnitt auf 1.2 s: Tracking auf den Mittelpunkt Tiko-Schwester, beide Gesichter lesbar (R2-MUSS: Winkhand 1.23-1.60 s verdeckt
den Mund der Schwester nicht, Tiko nicht mehr von hinten); ab 2.0 s gleitet der Blickpunkt zurueck auf Tiko (er geht weiter zum Passanten).
Projektion: t=1.0 Tiko Mund (36,34) | t=1.4 Tiko (24,36) Schwester (83,45) | t=1.6 (32,36) / (74,45) | t=2.2 Tiko (55,36) Schwester (50,44)
(sie wird kurz von ihm ueberdeckt, nach der Winkgeste) | t=2.9 Tiko (58,36), Passant (99,39) am rechten Rand. Alle Gesichter 34-45 %.
cinecam.qc: Seg1 orbit 7.8 (Band 12) ok; Seg2 orbit 3.1 ok; rev 0, jerk_p95 62-94 (Tracking-Start, wie L3N).
Hinweis: der rote Hydrant (-9, 5.6) kreuzt ca. 0.9-1.2 s Tikos Beine im Vordergrund (Tiefe, verdeckt weder Gesicht noch Hand).
Passant (nickt 1.75 s) ist erst ab ca. 2.6 s am rechten Rand sichtbar: bewusst, sonst muessten alle drei in ein 9:16-Bild.

## L4 Schlechte Nachricht
Bildidee: Brust-Nahaufnahme, Tiko bei 44 %, Blickraum rechts (Sprecher / Boden rechts vorne), Mund bei 45 % (R2: war 85 % in der
Untertitelzone), auch nach der Sinkbewegung nicht unter ca. 55 %. LOCK waehrend er zuhoert, ab 1.0 s sehr langsamer Push-in auf die Trauer.
Leicht von oben (elev 3 statt 2.5), Kopf = 28 % statt 50 % der Bildhoehe, damit das Gesicht Platz zum Atmen hat.
Projektion: t=0 Mund (44,45) Scheitel 17; t=1.0 (44,45) 17; t=2.9 (43,45) 13. Brust bis ca. 72 % (Untertitelzone nur Jacke).
cinecam.qc: LOCK orbit 0 ok; PUSH_IN orbit 0.3 pan 0.3 rev 0 jerk 7.9 ok.

## L5 Comedy (drei Schnitte auf den Beats)
Bildidee: A (0-1.55) Tiko + Schwester frontal von rechts (22 Grad), 28 % Kopfraum: das Geld faellt bei 1.0 s von oben ins Bild, landet rechts,
Take und Hop-back (1.3-1.4 s). B (1.55-2.35) Bill (lacht) + Passant (Double-take) fast frontal, Bill 74 % der Hoehe, Bill schaut nach links
zu Tiko. C (2.35-3.0) Comedic punch-in auf Tikos Schock, Blickachse passt zu B (Tiko schaut zu Bill nach rechts). Strasse und Bankfassade sind
weg (vorher 40 % Flaeche), die Reaktionen fuellen das Bild.
Projektion A: Tiko Mund (51,43) Scheitel 28 Fuss 81; Schwester (26,50) Scheitel 40; Geld bei ca. (89,80).
B (1.8): Bill Mund (36,38) Scheitel 16; Passant (75,41) Scheitel 25. C (2.5/2.9): Tiko Mund (44,44)/(43,44), Scheitel 15/11 (Sprung +0.85 bleibt im Bild).
cinecam.qc: A LOCK orbit 0 ok; B LOCK orbit 0.2 ok; C PUNCH_IN orbit 0 lens (Snap ausgenommen) ok; alle rev 0.
Schwaeche: A zeigt die Figuren nur 53 % gross (Geld rechts am Bildrand kostet Breite); wer Geld und Figuren groesser will, muss es naeher an
Tiko fallen lassen (DROP in lab.py, x 3.0 -> 1.0).

## Hinweis zu compose()
`gaze` hat das Vorzeichen umgekehrt zur Doku: `gaze=-0.6` schiebt die Figur nach LINKS (Blickraum rechts). Ich habe den Wert so verwendet, dass
das Bild stimmt (nicht die Doku). `figure_items(height)` nutzt 12.5 als Standard, tatsaechlich sind es 10 (Tiko).

## Code (in lab.py die Klassen L1C-L5C ersetzen)
```python
# ---------------------------------------------------------------- CAMERA R3 (compose-based, situation-specific)
# L1: waiting, lead room to the right (he looks down the street), slow push-in, feet in (waiting = standing on the pavement)
class L1C(L1A):
    name = "L1_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_PUSH_IN", 0, DUR, (5.68, WY + 4.34, 1.49), dist=25.55, fov=36, azim=8.0, elev=5.0,
                             rate=0.3, push=0.08)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L2: two-shot, camera 14 deg on the sister's side: both faces 3/4 (a bigger angle turns her away), eyeline Tiko -> sister, slow push on her laugh
class L2C(L2A):
    name = "L2_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_PUSH_IN", 0, DUR, (4.46, WY + 5.60, 1.10), dist=23.00, fov=36, azim=14.0, elev=5.0,
                             rate=0.4, push=0.12)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L3: cut 1 = Tiko walks in (tracking, lead room right, sister enters from the right); cut 2 (1.2 s) = both faces, tracking
# on the midpoint Tiko-sister, afterwards the aim slides back onto Tiko (he walks on towards the passer)
def _l3_tiko(t):
    x, _, z = tiko3_pos(t)
    return (x, WY + 5.0, z)


def _l3_mid(t, wm=0.45, t1=2.0, t2=3.0):
    x, _, z = tiko3_pos(t)
    w = wm * (1.0 - CC.ss((t - t1) / (t2 - t1)))
    return (x + (SI3[0] - x) * w, WY + 5.0, z + (SI3[1] - z) * w)


class L3C(L3A):
    name = "L3_actcam"
    CAM = CC.CineCam([CC.Seg("DYNAMIC_TRACKING", 0, 1.2, _l3_tiko, dist=21.8, fov=38, azim=10.0, elev=6.0, side=0.8,
                             lag=0.30, lead=0.40),
                      CC.Seg("DYNAMIC_TRACKING", 1.2, DUR, _l3_mid, dist=25.4, fov=38, azim=14.0, elev=6.0,
                             lag=0.20, lead=0.10)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L4: close-up, mouth ~45-55 % of the height (above the subtitle zone), lead room right (he looks at the speaker / ground)
class L4C(L4A):
    name = "L4_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_LOCK", 0, 1.0, (5.31, WY + 6.95, 1.48), dist=17.17, fov=30, azim=12.0, elev=3.0),
                      CC.Seg("EMOTIONAL_PUSH_IN", 1.0, DUR, (5.31, WY + 6.95, 1.48), dist=17.17, fov=30, azim=12.0,
                             elev=3.0, rate=0.3, push=0.10)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L5: three cuts on the beats. A (0-1.55): Tiko + sister + the cash landing, from the right (az +22: both nearly frontal, off the hydrant at x=-9, headroom for the cash and the jump), the cash falls into the frame at
# 1.0 s. B (1.55-2.35): Bill laughs + passer double take, almost frontal, Bill looks screen-left (to Tiko). C (2.35-3.0):
# punch-in on Tiko's shocked face (eyeline match to B).
class L5C(L5A):
    name = "L5_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_LOCK", 0, 1.55, (-1.71, WY + 5.86, 1.10), dist=27.34, fov=40, azim=22.0, elev=5.0),
                      CC.Seg("EMOTIONAL_LOCK", 1.55, 2.35, (8.35, WY + 5.71, -1.33), dist=18.73, fov=40, azim=-14.0,
                             elev=5.0, rate=-0.2),
                      CC.Seg("COMEDIC_PUNCH_IN", 2.35, DUR, (-0.74, WY + 6.87, 2.66), dist=14.06, fov=36, azim=-28.0,
                             elev=4.0, snap_at=0.12, snap=0.16, zoom=0.9)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)
```
