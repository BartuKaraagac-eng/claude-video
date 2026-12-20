# Figuren – wiederkehrende Rollen und Archetypen

Zuständig: Hauptsession (Shots) und `bw-story` (Rollenwahl pro Folge).

**Datengrundlage:** Texte und Bilder der 15 Referenzvideos (`../referenzen/ANALYSE.md`). Mehr habe ich nicht gesehen,
es ist keine Auswertung „aller“ viralen Videos. Ein **Paketbote** kommt in keinem der 15 vor. Das Muster „Mutter und
Postbote“ ist als Archetyp plausibel, aber **nicht belegt**. Gesichert ist nur, was in der Tabelle als „gemessen“ steht.

## 1. Gemessen: Rollen in den 15 Videos

| Rolle | Videos | Funktion in der Geschichte | Erkennbar am Bild (soweit gesehen) |
|---|---|---|---|
| **Bürgermeister** | R01 R05 R06 R14 R15 (5 von 15, 10 Nennungen, häufigste Figur) | Autorität, die die Regel schützt, daran verdient oder sie bricht. Oft der Schuldige der Wendung (R01 Deal, R14 geht gratis) oder der Gag (R05 tanzt in Unterhose, R15 wird zu Stein) | R01: Zylinder, Goldkette mit Medaille, weißer Bart und Schnurrbart, bordeauxroter Anzug |
| **Eltern** (Mama/Papa) | R02 R06 R07 R10 R15 | Mama: Ziel der Rettung (R10, R15). Papa: Sicherheitschef (R07), Geheimnisträger (R02, R15). Gutes Elternteil ist oft das Geheimnis | Alltagskleidung, Papa teils in Uniform |
| **Behörde / Wächter** (Polizei, Wachen, Regierung, Kommandant) | R01 R07 R08 R10 R14 R15 | Durchsetzer der Regel. Meist Gegenspieler, selten Helfer | Uniform, Mütze, Taschenlampen, Drohnen |
| **Wissenschaftler / Erfinder / Ältester** | R01 R04 R05 R07 R11 R15 | Wissensträger: erklärt die Wahrheit oder hat sie verursacht | Weißer Kittel, alte Männer, Tagebuch |
| **Bester Freund / Freundin** | R08 R09 R11 | Auslöser der Störung („He discovered a ship“, „my little brother followed the truck“) oder Rückhalt | Gleichaltrig, oft Name (Oliver) |
| **Kleine Schwester/Bruder** | R09 R12 R13 | Der Preis der Geschichte, Ziel der Rettung, oft Quelle des emotionalen Twists (Lily in R12 und R13) | rosa Mütze/Jacke, klein |
| **Haustier** | R12 R13 R15 | Sieht die Wahrheit vor den Menschen („Biscuit“, der Hund, der den Erzähler noch sieht) | Hund |
| **Oma/Opa** | R13 | Nur Nebengag („I bet it's Grandpa“) | – |
| **Lehrer** | R15 | Gag-Opfer in einer Beispielszene („My dog ate my homework!“) | – |
| **Der Unheimliche** | R03 R09 | Mysteriöser Mann (Regenmacher, Eiswagenmann), stellt die Falle | hoch, dunkel gekleidet, Hut/Mütze |
| **Namensgag-Figuren** | R06 | Rolle = Name (OK, Like, Bro, Wow): jede Figur hat ein Wort als Namen und einen Reichtum | – |

**Namen, die in mehreren Videos wiederkehren:** Lily (R12, R13, kleine Schwester, 7 Jahre), Biscuit (R12, R13, Hund),
Mason (R09, R14), Oliver (R09, R11), Huss (R05, R06, Meme). Das ist ein Hinweis, dass die Erzähler dieselben Namen oder
dieselbe Vorlage benutzen. Er ist kein Beleg für eine einzelne Serie.

## 2. Was daraus folgt (Empfehlung, kein Messwert)

- Die Zuschauer erkennen **Funktion vor Gesicht**: Wer ist Autorität, wer ist Opfer, wer hat ein Geheimnis. Jede Folge braucht
  deshalb genau diese Rollen und ein Aussehen, das die Funktion in einem Blick zeigt.
- **Ein Wiedererkennungs-Cast bindet an die Serie.** Bei den Referenzen kehren die Rollen wieder, nicht die Figuren. Wir
  können beides: Tiko, Oma, Papa und Schwester als feste Familie, und die „Stadt-Rollen“ pro Folge.

## 3. Unser Cast (feste Figuren, Design gesperrt)

| Rolle (Archetyp) | Figur | Funktion in jeder Folge |
|---|---|---|
| Ich-Erzähler, Außenseiter | **TIKO** | Entdecker, bricht die Regel |
| Die Heimliche / Wissensträgerin | **GRANDMA** | Weiß etwas, hat den Preis heimlich gezahlt (Wendung „verborgene Güte“) |
| Der Praktiker | **DAD** | Macht Alltags-Erfindungen für die Regel, ist oft Teil des Geheimnisses |
| Der Preis / die Rettung | **SISTER** | Quelle des emotionalen Moments, Ziel der Rettung |

## 4. Wiederkehrende Stadt-Rollen (Vorschlag, mit vorhandenen Figuren baubar)

Bei jeder Folge werden **zwei bis drei** davon besetzt. Auswahl nach der Regel, nicht alle auf einmal.

| Archetyp | Funktion | Vorhandene Figur / Hinweis |
|---|---|---|
| **Der Bürgermeister** | Autorität, Schuldiger oder Gag | `MAYOR` (cast_ext) |
| **Die Wache** (Polizei, Security) | Durchsetzer der Regel | `COP` |
| **Der Wissenschaftler / Erfinder** | erklärt oder verursacht die Regel | `SCIENTIST` (cast_ext) |
| **Der beste Freund** | löst die Störung aus | `KID`, `KID3` |
| **Der Streber** | kennt die Regeln auswendig, petzt | `NERD` (cast_ext) |
| **Der Unheimliche** | stellt die Falle | `ROBBER` (schwarz) |
| **Der Rüpel** | Gegenspieler unter Kindern | `BULLY` |
| **Der Arbeiter / Fahrer** | zeigt die Regel im Alltag | `WORKER`, `PILOT`, `FISHER` |
| **Die Verkäuferin** | zeigt Preisregeln | `TELLER` |
| **Das Haustier** | sieht die Wahrheit | kein Modell, **neu nötig** (Hund aus Würfeln) |

## 4b. Fertige Archetypen-Figuren (`engine/cast_ext.py`, in `kit.py` geladen)

Zugriff: `cast_ext.CAST["nerd"]` oder `kit.cast_ext.NERD`. Jede Figur ist an einem Blick erkennbar.

| Name | Erkennungsmerkmale | Passende Stadt-Rolle |
|---|---|---|
| `NERD` | runde Brille, Hasenzähne, Sommersprossen, Pullunder, rote Fliege | Streber, kennt die Regeln |
| `GOTH` | schwarzes Haar mit Seitenpony, Lidschatten, dunkle Lippen, Totenkopf, Nietenhalsband | Außenseiter, sieht die Wahrheit zuerst |
| `JOCK` | rote Collegejacke mit gelbem „W“, blonder Kurzhaarschnitt | Rüpel oder Held der Schule |
| `CHEER` | große rote Schleife, Top mit „C“ | Beliebte, Gerüchteküche |
| `PUNK` | pinke Stacheln, Nietenjacke mit Anarchie-A | Regelbrecher |
| `GAMER` | Headset mit Mikro, Controller auf dem Hoodie | Tüftler, findet den Glitch |
| `CHEF` | hohe Kochmütze, doppelreihige Jacke, Schnurrbart | Bäcker, Koch, Verkäufer |
| `SCIENTIST` | wilde weiße Büschel, Schutzbrille auf der Stirn, Laborkittel | Wissenschaftler, erklärt oder verursacht die Regel |
| `MAYOR` | Zylinder, Goldkette mit Medaillon, weißer Schnurrbart, bordeauxroter Anzug | Bürgermeister |
| `HIPPIE` | Regenbogen-Stirnband, lila Brille, Batik-Shirt | Ältester, Sonderling |
| `POSTMAN` | Postmütze, Ledertasche mit Brief, Gurt, Schnurrbart | Paketbote, Bote der Nachricht |
| `PAINTER` | rote Baskenmütze, Ringelshirt, Schürze mit Farbklecksen und Pinsel | Künstler, Zeuge |

Grenzen: Die Cheerleader hat noch keine Pompons. Hippie und Maler sind über Farbe und Muster erkennbar, nicht über die Silhouette.

## 5. Regeln für den Einsatz

- Jede Rolle hat ein **eindeutiges Silhouetten- und Farbmerkmal** (Zylinder, Kittel, Uniform). Nie zwei Rollen mit gleicher Farbe.
- **Funktion in einem Satz im Text.** „Our mayor, the man with the golden chain, …“. Danach nur noch „the mayor“.
- Höchstens 1–2 Namen pro Folge, alle anderen sind Rollen (Referenz: „the mayor“, „a guy“, „my teacher“).
- Neue Figuren brauchen die Freigabe des Nutzers, weil die Figurendesigns gesperrt sind (HANDOFF.md). Vorschlag zuerst als Bild.
