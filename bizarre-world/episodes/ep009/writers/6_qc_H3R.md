# EP009 Hook H3R – unabhängige QC (bw-qc, 18.12.2026)

Geprüft: `out/preview/EP009_hook_H3R_LQ.mp4` (6,9 s, 1080×1920, Entwurf 0,35) und `out/preview/EP009_AB_H3N_H3R_LQ.mp4`
(links H3N, rechts H3R, ohne Untertitel). Übersicht mit 3 Bildern/s, kritische Stellen mit 10–30 Bildern/s:
0,0–1,2 · 2,3–3,6 (Bill) · 4,66–5,06 · 5,2–5,6 (30 fps) · 5,6–6,9 · 6,05–6,65 (20 fps) · A/B 4,6–5,9 und 6,25–6,55 (30 fps).
Ton: nur gemessen. Die Tonspur von H3R ist bitgleich mit H3N (PCM-md5 identisch).

## 1. Gesamturteil
H3R ist im Acting-Teil D (4,7–5,6 s) klar besser als H3N: Sterne-Augen bleiben bis zum Reflex, keine Spiral- und X-Augen
mehr, Hände reagieren auf $0, kein 38°-Kopfsprung. Dafür hat H3R im Trauer-Beat eine neue Regression (Blinzeln mit Zähnen
und ein „wütender“ Zwischenframe bei 6,37–6,45 s), und zwei alte sichtbare Fehler bleiben offen (Glanzstreifen durchs
Auge in der Nahaufnahme, Bläser-Griff über Bills Gesicht). Als Fortschritt anerkannt, für das Final noch nicht freigegeben.

## 2. Noten (H3R)
| Bereich | Note |
|---|---|
| Hook und Originalität | 6 (unverändert zu H3N) |
| Story-Logik | 7 |
| Character Acting | 6,5 (H3N: 5) |
| Animationsqualität | 6 |
| Gesichter | 5 |
| Kamera | 7 (identisch zu H3N) |
| Bildaufbau | 6 |
| Tempo und Bindungsrisiko | 7 |
| Ton-Sync | nicht prüfbar (Lautheit gemessen: −19,5 LUFS, True Peak −5,0 dBFS, identisch mit H3N) |
| Technische Fehler | 5 |
| generischer KI-Look | 6 |

**Vergleich H3N und H3R:** Acting H3N 5, H3R 6,5. Gesamtwirkung H3N 5,5, H3R 6.

## 3. Mängelliste

### KRITISCH
keine

### MUSS
1. **Blinzeln mit Zähnen und „wütender“ Zwischenframe im Trauer-Beat (Regression).** `EP009_hook_H3R_LQ.mp4` 6,37–6,45 s.
   Nach dem Schock geht das Gesicht über einen flachen Neutral-Mund (6,25–6,33) in ein Blinzeln mit sichtbarer Zahnreihe
   (6,37–6,42), danach für etwa einen Frame zugekniffene, schräg nach innen fallende Brauen mit geradem Mund (≈ 6,45). Das
   liest sich als Grimasse oder Ärger, nicht als Trauer. H3N zeigt an derselben Stelle durchgehend ein trauriges Gesicht mit
   einem sauberen Blinzeln (A/B 6,28–6,55). Fix: Das Blinzeln im Übergang `shock` → sad 45 % → sad mit geschlossenem Mund
   fahren (Mundform während des Blinzelns auf die Zielform sperren, keine `_wide`- oder `shock`-Zähne mischen). Brauen
   direkt zur Trauerform (innen hoch) überblenden, ohne Zwischenstand. Trauer etwa 0,15 s früher erreichen (H3N ist bei
   6,3 s schon traurig, H3R erst ≈ 6,55). Zuständig: **bw-animation**.
2. **Senkrechter Glanzstreifen durchs Auge in der Nahaufnahme.** `EP009_hook_H3R_LQ.mp4` 5,0–5,35 (Punch-in, mittig über
   das Gesicht) und deutlich 5,60–6,15 (Einstellung E: weißer Streifen von der Mütze durch Tikos linkes Auge bis zum Mund).
   Er sieht aus wie eine Träne oder eine Narbe, und das im wichtigsten Gefühlsmoment. Er ist auch in H3N vorhanden, also
   keine Regression, aber ein sichtbarer Fehler. Fix: Kopf-Specular in Nahaufnahmen schwächer oder breiter streuen,
   alternativ Glanzlicht seitlich, nicht über die Gesichtsmitte, legen (Licht oder Material, je Einstellung prüfen).
   Zuständig: **bw-engine** (Shader), Lichtsetzung mit **bw-director**.
3. **Bläser-Griff verdeckt Bills Gesicht.** `EP009_hook_H3R_LQ.mp4` 2,3–3,5 s (Einstellung B), auch 3,6–4,4 klein.
   Ein schwarzer Block (hinterer Griff des Geld-Laubbläsers) sitzt über Bills linkem Auge und der Wange, wirkt wie eine
   Augenklappe. Sein neues `proud`/`belly_laugh` bleibt dadurch fast unsichtbar, nur ein Auge und der Mundwinkel lesen sich.
   Auch in H3N vorhanden. Fix: Griff auf Brust- oder Hüfthöhe halten (Bläser tiefer und nach vorn gekippt) oder Bills Kopf
   zur Kamera cheaten, damit das Gesicht frei ist. Zuständig: **bw-director** (Blocking), Umsetzung **bw-animation**.

### SOLLTE
4. **Sterne-Augen-Wechsel 5,32 s.** Bei 5,333 verschwinden die Sterne, ein Frame zeigt normale Punktaugen mit breitem
   Grinsen. Danach folgen das Blinzeln mit Grinsen (5,37–5,40, wirkt kurz „zufrieden“) und die Schockaugen mit kleinem rosa
   Oval-Mund (5,43). Bewegt fällt das weniger auf als die Spiral- und X-Augen von H3N, aber die Sterne verschwinden nicht
   unter dem Lid. Fix: Lid 1 Frame früher schließen (Sterne nur bei geschlossenem Auge tauschen) und das Grinsen schon im
   Lidschluss zum Schockmund öffnen. Zuständig: **bw-animation**.
5. **Profil nach dem Punch-in-Schnitt.** 4,73–4,87 s: Tiko dreht den Kopf hoch zum Schild, das Gesicht steht fast im Profil,
   die Sterne sind nur halb lesbar. Danach dreht er zur Kamera. Fix: Blickziel stärker zur Kamera cheaten (≤ 55°, LESSONS
   Kamera) oder erst nach dem Blick schneiden. Zuständig: **bw-animation**.
6. **Startle der Nebenfiguren unsichtbar.** Passant-Startle 4,50 (sehr klein, nur angeschnitten bei 4,7–4,9) und Bills
   Startle 5,62 (im Off). Fix: entweder streichen oder in eine sichtbare Einstellung legen. Zuständig: **bw-director**.
7. **Frame 0 ohne den Bläser.** 0,0–0,4 s: Tiko in Abwehrhaltung im Geldregen, $0-Schild. Der Milliardär und der Bläser,
   also die Ursache des Ereignisses, kommen erst bei 2,3 s ins Bild. Die Haltung mit den Fäusten vor der Brust liest sich
   eher wie eine Boxdeckung als wie Schutz vor Geld. Gleich wie H3N. Fix: Bläser-Mündung oder Geldstrahl erkennbar von links
   ins erste Bild, Hände offen und abwehrend statt Fäuste. Zuständig: **bw-director** / **bw-animation**.

Geprüft und ohne Befund: Hände nicht in Kopf oder Mütze, nicht vor Tikos Gesicht (0,0–0,4 Hände unter dem Kinn). Arme in
allen gesichteten Frames außerhalb des Torsos. Die Reflex-Hände 5,4–6,1 sind begründet, die Ellbogen dabei leicht abgespreizt,
aber nicht steif. Gesichter liegen bei 35–55 % Bildhöhe, die Untertitel bei ≈ 77 %, keine Überdeckung. Signature M lesbar
ab 0,7 s („BIZARRE“ voll bei 0,8). „BIZARRE“ steht nicht in den Untertiteln. Kopfsprung 38° (H3N 4,70) ist weg.

## 4. A/B H3N gegen H3R (gleiche Kamera)
- **D, Gier-Beat (4,8–5,3):** Unterschied sichtbar, **B besser**. H3R hält die Sterne-Augen mit Grinsen und hebt die Hände
  offen. H3N zeigt bei 4,8 geschlossene Augen mit „o“-Mund und lässt die Arme hängen (A/B-Bild 4,8 / 5,0).
- **Reflex auf $0 (5,3–5,5):** Unterschied sichtbar, **B besser**. H3N springt über Spiralaugen (5,33) zu X-Augen (5,4),
  H3R über ein Blinzeln zu Schockaugen, und die Hände zucken hoch (A/B 5,4 / 5,5).
- **Erstarren (5,6–6,0):** Unterschied sichtbar, **B leicht besser**. H3R hält die Hände vor der Brust, H3N lässt die Arme
  hängen. Der Glanzstreifen ist in beiden gleich (A/B 5,6–5,9).
- **Trauer (6,25–6,55):** Unterschied sichtbar, **B schlechter**. H3N ist durchgehend traurig, H3R zeigt neutral, dann
  Zähne beim Blinzeln, dann wütende Brauen, erst ab ≈ 6,55 traurig (A/B 30 fps).
- **A–C (0–4,5):** praktisch gleich. Kleine Unterschiede in Tikos Abwehrhaltung, Bills Gesicht in beiden verdeckt (A/B 2,67 / 3,0).

URTEIL: REJECT
