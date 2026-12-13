# EP006 Teil 2 – Skript V6 „wie einem Freund erzählt“ (13.12.2026)

Quelle für alle Werkzeuge: `4_skript.txt`. Vorgänger: `4_skript_v5_tempo.txt` (V5, Tempo-Fassung).
Noch nicht vertont (kein ElevenLabs), nicht gerendert.

## Als zusammenhängende Erzählung

In this town, hit level zero and you vanish. Nobody comes back to say where. Turns out they all end up here, and it's packed. I wasn't zero, but everyone around me was. So I ran. I tripped, and my cap went flying. One of them brought it back, and I actually thanked it. Then the ground tore open. I woke up next to my controller, and that blue window was back. Last time I ignored it, I fell. Not this time. At midnight, I went up to level two. Nobody's level goes up here, but mine just did. That first week was brutal. By day five, my sister was spoon-feeding me. "A dollar a bite," she said. But by day seven, I'd passed the dog, and my sister stopped making faces. Even the mailman waved, and Axel's shoves turned into pats. On day thirty, my badge said sixty-five. Kids who laughed at me saved me a seat. Axel ate alone. Then I noticed the mayor wasn't clapping. Later I found out a room under town hall tracks every level, and mine was the red one. And the mayor only had to change one number.

## Zahlen
- 195 Wörter (wc), Satzlänge im Median 8 Wörter, Sätze von 3 bis 13 Wörtern.
- Probe mit der lokalen Platzhalterstimme (nur gemessen, nicht eingebaut): 57,4 s bei Tempo 0,92. Für etwa 3 Wörter pro Sekunde
  würde ich Tempo 0,85 nehmen, dann rund 62 s Sprache. Bei 91–93 % Abdeckung ergibt das etwa 67–68 s Laufzeit.
  Mit deiner Aufnahme messe ich neu, die Zahl ist eine Rechnung aus der Probe.
- check_script: 0 FAIL, 1 WARN („keine Trouble-Zeile“). Bewusst: Die Störung ist das Ende von Teil 1, Teil 2 setzt danach ein.

## Was sich gegenüber V5 geändert hat
- **Weniger Staccato:** Gedanken sind verbunden („I wasn't zero, but everyone around me was. So I ran.“, „I woke up next to my
  controller, and that blue window was back.“). Kurze Sätze nur noch als Akzent („So I ran.“, „Not this time.“, „Axel ate alone.“).
- **Konstruierte Witze raus:** „Face, meet carpet“, „My sister's tongue went back in“, „Finally beat the dog“ und der Nies-Witz sind gestrichen.
- **Humor aus der Situation:** Tiko bedankt sich aus Reflex bei einem Monster („and I actually thanked it“). Die Schwester füttert ihn
  und verlangt Geld („A dollar a bite,“ she said). Dazu kommt der Hund als Messlatte.
- **Montage als Geschichte:** „That first week was brutal“, dann „By day five … But by day seven … Even the mailman … and Axel's
  shoves …“, und am Ende „On day thirty, my badge said sixty-five.“ Ausgesprochen werden nur Tag 5, 7 und 30. Die anderen Tage und Level
  zeigt nur der Kalender im Bild.
- **Ich-Perspektive stimmig:** Tiko war nicht im Kontrollraum, deshalb „Later I found out a room under town hall tracks every level,
  and mine was the red one.“ Er erzählt im Rückblick.
- **„Then I noticed …“** bleibt die Entdeckung (83 %). Gleich danach geht es in den Kontrollraum, es gibt keinen Gag mehr dazwischen.
- **Ende unverändert im Inhalt:** „And the mayor only had to change one number.“ „He“ ist durch „the mayor“ ersetzt, weil der Satz
  davor von Tikos Level handelt und „He“ dort unklar wäre.

## Folgen für das Bild (später, beim nächsten Entwurf)
- B02 (Niesen): Das Niesen muss raus. Stattdessen schaut der Bürgermeister weg und geht durch die Tür, oder B02 fällt weg.
- M01–M02 laufen unter „That first week was brutal.“ und werden kürzer. M03 Schwester mit „A dollar a bite“ (Pop „$1“ bleibt).
- M05 (Schwester streckt die Zunge raus) passt zu „my sister stopped making faces“: Die Zunge geht rein, ohne Gag-Text.
- K01–K03: Der Text erzählt im Rückblick; das Bild bleibt.

## Zeilen (eine Zeile = ein VO-Stück)

| ID | Regie-Tag | Text |
|---|---|---|
| V01 | `[confident, matter-of-fact]` | In this town, hit level zero and you vanish. |
| V02 | `[casual, a bit dark]` | Nobody comes back to say where. |
| V03 | `[dry]` | Turns out they all end up here, and it's packed. |
| V04 | `[nervous, quick]` | I wasn't zero, but everyone around me was. |
| V05 | `[quick]` | So I ran. |
| V06 | `[out of breath]` | I tripped, and my cap went flying. |
| V07 | `[a little embarrassed]` | One of them brought it back, and I actually thanked it. |
| V08 | `[urgent]` | Then the ground tore open. |
| V09a | `[relieved, quick]` | I woke up next to my controller, |
| V09b | `[uneasy]` | and that blue window was back. |
| V09c | `[determined]` | Last time I ignored it, I fell. Not this time. |
| V10a | `[amazed]` | At midnight, I went up to level two. |
| V10b | `[amazed, quiet pride]` | Nobody's level goes up here, but mine just did. |
| V11a | `[honest, tired]` | That first week was brutal. |
| V11c | `[amused]` | By day five, my sister was spoon-feeding me. "A dollar a bite," she said. |
| V12a | `[growing confidence]` | But by day seven, I'd passed the dog, |
| V12b | `[amused]` | and my sister stopped making faces. |
| V12c | `[warm]` | Even the mailman waved, |
| V13a | `[proud]` | and Axel's shoves turned into pats. |
| V13b | `[proud, big]` | On day thirty, my badge said sixty-five. |
| V14a | `[warm, a little dry]` | Kids who laughed at me saved me a seat. Axel ate alone. |
| V15a | `[uneasy, low]` | Then I noticed the mayor wasn't clapping. |
| V16a | `[low, serious]` | Later I found out a room under town hall tracks every level, |
| V16b | `[tense]` | and mine was the red one. |
| V17 | `[cold, flat]` | And the mayor only had to change one number. |
