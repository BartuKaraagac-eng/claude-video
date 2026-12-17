# EP008 „The Tree That Talks Too Much“ – Produktionsplan

Stand: 14.12.2026. Auftrag des Nutzers vom 13.12., Punkt 5: neue Geschichte mit Tiko, ohne Level-System, nach mindestens 10 Ideen.
**Stopp vor dem vollen Render:** Vorschaubogen und Entwurf an den Nutzer schicken, dann auf sein OK warten (HANDOFF 2, Skill Schritt 5).
**Kein Commit und kein Push ohne OK.** Keine ElevenLabs-Generierung (nur noch ca. 85 Zeichen frei, Reset am 27.12.).

## Stand
| Schritt | Stand |
|---|---|
| Ideen (12), Wahl Nr. 9 | ✔ `writers/1_idee.md`, `1_wahl.md` (Nr. 1 verworfen, zu nah an R15) |
| Beats, Hook C, Skript, Prüfung A–D | ✔ `writers/2_story.md`, `3_hook.md`, `4_skript.txt`, `4_vo_zeilen.md`, `5_pruefung.md`. Der G1-Mangel ist behoben, check_script: 0 FAIL |
| Platzhalter-Stimme | ✔ Kokoro `am_fenrir`, Tempo 1,134 (= Adam ×1,20), 37 Stücke, 345 Wörter, 92,7 s. Dazu `vo/gen.py`, `align.py`, `install.py` (scratchpad `vo8/`) |
| Zeitmodul `t8.py` | ✔ |
| Welt `w8.py` | ✔ |
| Shots | ✔ 47 Shots |
| Ton (`episode.py`) | ✔ |
| Entwurf, bw-qc, Regel H | ✔ Runde 1 NEIN, Runde 2 JA |
| Vorschaubogen an den Nutzer | ✔ OK des Nutzers am 14.12. |
| Voller Render, post, check, Lieferung | ✔ 14.12., CHECK OK, `out/delivery/` |

## Welt-Logik (verbindlich, aus 2_story.md)
- Die Regel liest nur die **Urkunde im Archiv** des Rathauses. Sie greift um Mitternacht zu Beginn des 80. Geburtstags laut Papier.
- Jeder neue Baum behält **einen starren Gegenstand** im Geäst und bekommt das Messingschild „NAME · 80“.
  - Walter: Hut. Otto: (ohne). Der Mann am Ortsschild: Koffer. Henry (Opa): Hut. Der Reiche: Goldstock. Rose (Oma): Brille.
- **Lila gehört nur Oma:** Strickjacke, Tinte, Zuckerschrift, Blüten. Keine andere Schrift im Film ist lila.
- Oma ist echt Jahrgang 1942, auf dem Papier 1946 (lila „6“ über schwarzer „2“). Gegenwart 2026, Tiko ist 10.
- Keine Schals und keine Stoffe im Geäst. Kein Rauch-POOF wie in der Trilogie, sondern Blätterwirbel und wachsender Baum.

## Shotliste (47 Shots, Entwurf, Schnitt folgt der Stimme über t8.py)
| Shot | VO | Bild |
|---|---|---|
| B01 | V01 | Mitternachtsfest im Park: Torte „8“ „0“, Blätterwirbel um Walter, Tiko still, Schwester klatscht. Kranfahrt in die Totale, der Baum wächst auf „tree“ |
| B02 | V02 „At midnight. It doesn't hurt.“ | Parkuhr auf 12, Neigung hinab zum neuen Baum, Walters Frau mit der Hand am Stamm |
| B03 | V02 „You keep one thing,“ | Hut fällt auf den Ast, Schild „WALTER · 80“ wird angeschraubt |
| B04 | V02 „but you never come home.“ | Die Familie geht, Tiko dreht sich um zum Baum |
| B05 | V03 | Nacht-Allee: eine Krone schimmert, Oma klein auf der Bank |
| G01 | V04 | Hund liest ein Schild, weicht zurück, wählt die Laterne |
| G02 | V05 | Ortsschild „TOWN LIMIT“, daneben ein Baum mit Koffer |
| G03 | V06 | Kind schaukelt am Ast von „OTTO · 80“ |
| R01 | V07 | Villa, uralter Mann mit Goldstock auf dem Balkon |
| R02 | V08 | Torte „79“, er pustet |
| R03 | V09a | Rathaus nachts, Uhr 23:5x |
| R04 | V09b | Tresen: Koffer „$10,000“, Stempel auf eine neue Urkunde |
| I01 | V10a | Nachbarn klatschen an einem neuen Baum (Tag) |
| I02 | V10b „Except me.“ | Großaufnahme Tiko, Arme am Körper |
| I03 | V11 | Veranda: Tiko und Oma lachen, Oma zwinkert |
| S01 | V12 | Brotdosen-Zettel „EAT THE APPLE TOO ♥“ in Lila |
| S02 | V13 | Rückblende: Torte, die Schwester zählt, Oma pustet sofort |
| S03 | V14 | Kinderbild am Kühlschrank „DON'T BE A TREE TILL I'M 10 – TIKO, 6“ |
| S04 | V15 | Nacht: Oma mit Thermoskanne unter „HENRY · 80“ (Hut im Ast), Tiko am Fenster |
| K01 | V16 | Bote an der Tür, Schachtel mit Schild „ROSE · 80“ |
| K02 | V17a | Karte „SUNDAY · MIDNIGHT · NEXT TO HENRY“, Kalender „7“ |
| K03 | V17b | Großaufnahme Tiko, Papa poliert im Hintergrund die Bank |
| E01 | V18 „Six days left,“ | Kalender „6“ |
| E02 | V18 „I offered the richest man in town“ | Villentor, Tiko blickt hoch zum Balkon |
| E03 | V18 ab „fourteen“ | Insert: Tikos Hand mit Münzen, Zettel „$14.60“ |
| E04 | V19 | Der Reiche lacht vom Balkon, das Tor fällt zu |
| E05 | V20 | Kalender „2“, schwarze Limousine am Rathaus, Tiko huscht hinterher |
| E06 | V21 | Archiv: Taschenlampe, Bleistift |
| D01 | V22 | Wanduhr 23:52, Schublade „ROSE“ |
| D02 | V23 | Insert Urkunde „BORN 1946“, lila „6“ über schwarzer „2“ |
| W01 | V24 | Großaufnahme Tiko, das Licht kippt kalt |
| W02 | Pause + V25 | Insert Kinderbild „TILL I'M 10“, dann Tiko |
| W03 | V26 | Taschenlampe trifft Tiko, der Reiche nimmt die Urkunde, der Beamte steht daneben |
| W04 | V27 | Der Reiche grinst und hält die Urkunde hoch |
| W05 | V28 | Tiko zeigt auf die Uhr 23:59, der Reiche winkt ab |
| W06 | V29 | Uhr 00:00, seine neue Urkunde liegt noch im Koffer |
| W07 | V30 | Grüner Wirbel, knorriger Baum im Gang, Goldstock im Ast, der Beamte lässt den Stempel fallen |
| W08 | V31a | Tiko legt Omas Urkunde zurück in die Schublade „ROSE“ |
| W09 | V31b | Rathaus nachts in der Totale, Tiko rennt hinaus |
| Z01 | V32a | Nachtküche, Oma wartet, Bild am Kühlschrank |
| Z02 | V32b | Tiko hält den lila Stift hin |
| Z03 | V33 | Omas Hand über Tikos Hand (mit Abstand), Träne |
| Z04 | V34 | Sonntag, Park wie B01: Torte mit 84 Kerzen und „84“ in Lila, Tiko zählt |
| Z05 | Pause | Oma pustet, lila-goldener Wirbel, Baum wächst |
| Z06 | V35 | Baum mit lila Blüten neben Opas Baum, Brille im Ast, warmes Licht |
| Z07 | V36 | Nacht: Tiko auf Papas Bank, die Krone schimmert |
| Z08 | V37 | Totale Park bei Nacht, Tiko auf der Bank. Ende |

## Nächster Schritt
1. `t8.py` (wie `ep007/t7.py`: Schnitt an VO-Ankern, `PAUSE` V25 0,8 s und V35 1,0 s).
2. `w8.py`: Park (Nacht/Fest, Tag, Allee), Personen-Baum (`veg.round_tree` als Basis, Schild, Gegenstand, Wachstum),
   Villa (Tor, Balkon), Rathaus nachts (EP007-Platz ohne Violett), Archiv, Küche/Veranda (EP005), Inserts.
3. Shots in `e8a.py` (B, G, R, I, S), `e8b.py` (K, E, D, W), `e8c.py` (Z), dann `episode.py`, timeline, Sheet, motion-qc,
   Entwurf, qc-sheet, bw-qc, Regel H, Vorschaubogen. **STOPP.**
