# EP007 – VO-Zeilen (zu `4_skript.txt` V1)

Dieselben 40 Stücke wie in `4_skript.txt`, nach Beats zu 10 Zeilen gruppiert. Die Zeilen dienen als Aufnahmeblöcke. Der Produzent spricht selbst ein (Adam, 1,20×), deshalb gibt es keine ElevenLabs-Generierung.
Für den Schnitt gelten weiter die 40 Einzelstücke (V01–V40). Die Zeichen sind ohne Tags gezählt.

| Zeile | Stücke | Tags | Zeichen | Text |
|---|---|---|---|---|
| Z01 | V01–V04 | `[confident, dry]` | 209 | In this town, level zero means you disappear. Last night, the mayor tried to set me to zero. Turns out his computer said no. Not even he knew why. That same second, my quest window popped up, purple this time. |
| Z02 | V05–V07 | `[playful, curious]` | 190 | Usually it orders push-ups, but this one had an arrow. I followed it to a secret staircase behind the mayor's statue. Down there, screens tracked everyone in town, beside huge glowing tanks. |
| Z03 | V08–V11 | `[tense, sincere]` | 177 | One file showed a baker, thirty down to zero. Then his photo turned into a shadow. So the shadows I'd met weren't monsters. They were people from my town nobody even remembered. |
| Z04 | V12–V15 | `[curious, surprised]` | 197 | An old stone showed shadows bowing to a tiny level one. That was me until last month. Under it: "The weakest will rule the forgotten." My quests had the same symbol, so they were never the mayor's. |
| Z05 | V16–V21 | `[tense, low]` | 262 | He was on the stairs right behind me. He said it was a fairy tale, until the day I leveled up. He nodded at the stolen levels. "Take them. You'd never be the weakest again." For a second, I wanted to. But I kept seeing Axel laughing, and that shadow with my cap. |
| Z06 | V22–V24 | `[determined, big]` | 112 | I said no and touched the old console. My quest switched to freeing the forgotten. Crack, every tank split open. |
| Z07 | V25–V29 | `[fast, awed]` | 216 | The screens died, and the streetlights turned purple. Then a giant portal ripped open over town hall. My sister, my dog, even Axel looked up. And out came hundreds of shadows. That's when I spotted my little cap guy. |
| Z08 | V30–V35 | `[rising, excited]` | 276 | Quest completed, and my badge started climbing. Seventy, eighty, ninety, ninety-nine, one hundred. And I didn't steal a single one. I'd unlocked a hidden class: Shadow Monarch. Every shadow in town bowed to me. For once, somebody outranked the mayor, and he couldn't touch me. |
| Z09 | V36–V37 | `[warm, happy]` | 105 | I raised my hand, and the shadows became people again. The baker got his thirty back and hugged his kids. |
| Z10 | V38–V40 | `[sincere, quiet]` | 158 | People think I'm Shadow Monarch because I hit a hundred. Pretty sure it's because I gave the stolen levels back. Nobody gets being forgotten like a level one. |

**Gesamt: 346 Wörter, 1.902 Zeichen** (ohne Tags), 40 Stücke in 10 Zeilen. Geschätzt rund 89 s Sprechzeit bei 3,9 W/s, mit Abständen und Pausen rund 95 s.

Bewusste Pausen gibt es nur an zwei Stellen. Die erste liegt mit etwa 0,8 s zwischen Z07 und Z08, vor FINAL QUEST COMPLETED. Die zweite ist das Schlussbild nach Z10 mit etwa 1,2 s. Sonst laufen die Sätze ohne Lücke aneinander.

## Check

`python3 playbook/check_script.py episodes/ep007/writers/4_skript.txt --seconds 94` meldet **0 FAIL, 0 WARN, 8 PASS**.
Es gibt keine WARN, die begründet werden müsste. Die Einzelwerte:
- Regelsatz mit 7 Wörtern
- Einsatz in den ersten 15 %
- 221 Wörter pro Minute
- Satzlänge im Median 8 Wörter
- Störung („until the day“) bei 44 %
- Entdeckung („That's when“) bei 70 %
- 2 Zitate
- erlaubter Schluss

Abweichungen von den Standardvorgaben, wie vom Auftrag verlangt:
- D1 (110–140 s) gilt hier nicht, weil das Ziel 92–96 s Bild ist.
- Die Wortzahl liegt mit 346 im Auftragsrahmen von 330–370.
- Die Stücke sind einzeln getaggt, so wie in EP006.

## Logik-Checks aus `2_story.md`

| Check | Stelle |
|---|---|
| Level 100 ist die Belohnung des alten Quest-Systems und wurde niemandem genommen | V30 „Quest completed …“ und V32 „And I didn't steal a single one.“, im Bild V32 (die Tank-Energie fließt zu den Schatten) |
| Die gespeicherten Level gehen an ihre Besitzer zurück | V36 und V37: Der Bäcker aus V08 bekommt seine 30 zurück |
| Motiv des Bürgermeisters: Er kennt die Prophezeiung, hielt sie für eine Legende und bekam Angst, als Tiko stieg | V17 „He said it was a fairy tale, until the day I leveled up.“, dazu der Versuch im Hook (V02) |
| Das Mützen-Wesen aus Teil 2 wird wiedererkannt und ist der emotionale Anker der Entscheidung | V21 (Rückblende, direkt vor dem Nein) und V29 „my little cap guy“ |
| Späteres Wissen ist markiert | V03 „Turns out“ und V17 „He said“ |
| Das Quest-System gehört nicht dem Bürgermeister | V15. Das beantwortet das ACCESS DENIED aus dem Hook, ohne es auszusprechen |
| Kein Cliffhanger | Der Schluss ist eine Reflexion (V38–V40), der letzte Satz hat 8 Wörter |
