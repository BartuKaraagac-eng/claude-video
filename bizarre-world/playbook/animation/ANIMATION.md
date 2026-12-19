# Animation & Character Acting (Wissen für bw-animation und bw-qc)

Systeme: `engine/life2.py` (Lebendigkeit: Atem, Lider, Blick), `engine/acting.py` (Schauspiel: Absicht, Bausteine,
Gesicht, Zuhörer, Gewicht, Arme). Regeln: REGELN.md L1–L10. Labor und A/B: `episodes/lab_life/` (`compare2.sh`).

## Grundsätze
1. **Absicht vor Bewegung.** Pro Figur und Beat ein Satz: Was will sie, was fühlt sie? Daraus folgt die Bewegung.
2. **Anticipation → Aktion → Overshoot → Settle.** Reflexe (Schreck) haben keine Anticipation, alles Gewollte schon.
3. **Overlap:** Hüfte, dann Torso, Schulter, Kopf, Ellbogen, Hand. Bei Aufmerksamkeit führen Augen und Kopf.
4. **Slow-in/Slow-out:** Die Keys laufen über eine monotone Hermite-Kurve. Ein Overshoot entsteht nur, wo er als Key gesetzt ist.
5. **Asymmetrie:** Standbein, ungleiche Arme, Kopfneigung (Profile in `acting.PROFILE`).
6. **Gesichter:** Erst Brauen, dann Augen, dann Mund, über 0,3–0,8 s. Teilausdrücke wie `("sad", 0.2)`. Bei großen
   Wechseln ein Blinzeln.
7. **Zuhörer** reagieren unregelmäßig (`listen_to`), mehrere Figuren zeitversetzt (Reaktionszeit im Profil).
8. **Gewicht:** Füße bleiben stehen, die Hüfte wandert. Nur Sprünge heben ab, bei der Landung federn die Knie.
9. **Intensität:** leise Emotion 0,6–0,9, normal 1, Comedy 1,4–1,8. Armwinkel bleiben in den Gelenkgrenzen.
10. **Ruhe ist erlaubt.** Gehaltene Posen leben von Atem und Augen. Keine erzwungene Dauerbewegung.

## Rig-Fakten (gemessen)
- `body_lean` und `lean` > 0 kippen **nach hinten** (`core.FWD(deg)` für nach vorn). `hpitch` > 0 heißt Kopf nach unten.
- `ra`/`la` > 0 hebt den Arm nach vorn, `*bend` > 0 beugt den Unterarm nach vorn, `*splay` > 0 spreizt nach außen.
- `hy` > 0 dreht das Gesicht nach +x, also zur linken Seite der Figur.
- Hängende Arme: 28° Abspreizung sieht natürlich aus. 20° wirkt eingedrückt, 35° zu breit. Darunter stecken die Arme im
  Oberkörper (`acting.arm_clearance` verhindert das).
- Nach oben gerissene Arme gehen von vorn gesehen durch Gesicht und Mütze. Bei Comedy-Takes die Arme als Y nach außen
  (ra ≈ 95, splay ≈ 45), nicht nach vorn-oben.
- Kurze Figuren (Schwester) haben keine Knie-IK: Ihr Gewicht verlagert sich über `roll` und die Beinwinkel.

## Bausteine (`acting.MOVES`)
weight, startle, exhale, slump, nod, interest, laugh (Hand zum Mund), belly_laugh, take (Sprung), hop_back,
double_take, talk_open (Gesten auf betonte Wörter), proud, wave, shake, shrug.

## Prüfen
`acting.clearance_report` (kein Wert unter −0,10) und `acting.hold_report` (nur zur Info). Kontrollbilder an den
Schlüsselzeiten. A/B nur mit gleicher Kamera, gleichem Licht und gleichem Set.
