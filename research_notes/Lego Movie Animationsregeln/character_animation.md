# The LEGO Movie (2014): Character Animation of Minifigure Body and Face

Method note: WebFetch could not reach fxguide.com, pressreader.com or motionpictures.org (the hosts are outside this session's allowed network). Every finding below comes from search-engine extracts of the cited pages, not from full-text reads. Quotes are as the extracts gave them, so check them against the originals before publishing. The key unread primary sources are: the fxguide feature "Brick-by-brick", the 3D World "Making the LEGO Movie" article (May 2014), the Animal Logic SIGGRAPH 2014 talk PDF, and the Animal Logic Scalable Blendshape PDF (2017).

Roles: Rob Coleman was Animal Logic's head of animation / animation director. Chris McKay was co-director and later the film's animation supervisor ([Wikipedia](https://en.wikipedia.org/wiki/The_Lego_Movie)).

## 1. Walk and run cycles (stiff legs)

### Takeaway
The walks were found by physically tapping a real minifig "toe-to-toe" along a table, with no knee bend. Rigs kept the real articulation limits. I found no published frame-level breakdown (stride, bounce, sway).

### Cited Findings
- Walk tests used real figures. An animator said they would "grab an actual minifig and see what it looks like when you tap it toe-to-toe along the table." Developing how the characters moved was Coleman's job — [WindyCityLUG making-of](https://windycitylug.com/an-awesome-look-at-the-making-of-the-lego-movie/)
- The rigs followed "the same articulation limits actual Lego figures have" — [Wikipedia](https://en.wikipedia.org/wiki/The_Lego_Movie)
- "We didn't bend any arms, we didn't bend any legs. We only moved the CG characters the way a kid would be able to move a little mini-figure in his basement." (The search extract gave this quote; it appears in the making-of coverage around [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature) and [WindyCityLUG](https://windycitylug.com/an-awesome-look-at-the-making-of-the-lego-movie/); I could not confirm which page it is on.)
- Characters "don't bend their legs like in, say, a LEGO adaptation game" (fan wiki observation, not a primary source) — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Trivia/TheLegoMovie)
- Animators kept real LEGO pieces at their desks as reference (Coleman, 3D World, May 2014, from the search extract) — [3D World via PressReader](https://www.pressreader.com/australia/3d-world/20140520/281724087577080)

### Inferences
- A "toe-to-toe tap" suggests a walk built from the leg scissor at the hip pivot, with the whole figure advanced in steps and a small lift or hop when the foot contacts. This is the classic brickfilm walk. It is not documented frame by frame for the film.
- Body sway or roll was probably done by rotating the whole figure (the root), since a minifig has no waist joint. This is consistent with the "how a kid moves it" rule, but not sourced.
- Stride length is limited by the leg pivot range, so faster runs probably come from a bigger scissor angle, stepped timing and brick blur (see section 4), not from bending.

### Gaps
- No sourced numbers on stride, step timing, bounce height or hip roll. The 3D World and fxguide articles, and the Art of The LEGO Movie book, are the likely sources, but I could not read them.
- No sourced description of run cycles beyond the general rules.

## 2. Arm and hand gestures

### Takeaway
Gestures were built from shoulder pitch, wrist rotation, head yaw and whole-body tilt. Shrugs were faked by combining these moves. Small hidden "virtual plasticine" cheats allowed head nods and shrugs. Impossible poses (such as splits) were hidden from camera.

### Cited Findings
- There were no collarbones or deformable shoulders. Animators suggested a shrug by combining arm moves, torso shifts and head tilts — [fxguide (search extract)](https://www.fxguide.com/fxfeatured/brick-by-brick-how-animal-logic-crafted-the-lego-movie/)
- An approved cheat borrowed from minifig customizers: the neck was virtually narrowed into a cone, and "virtual plasticine" was added so heads could nod. The shoulder joints were slightly enlarged so the plasticine allowed shrugs and arm movement (Coleman) — [WindyCityLUG](https://windycitylug.com/an-awesome-look-at-the-making-of-the-lego-movie/)
- Hidden cheats: "separate the hips from the torso if they're doing the splits ... but without seeing the studs where they would be connected on camera. We hid these poses away from the camera" — [WindyCityLUG / Creative Bloq (search extract)](https://windycitylug.com/an-awesome-look-at-the-making-of-the-lego-movie/)
- Characters can be seen "shrugging slightly" and doing things a minifig can't, but "you have to look REALLY close" (fan observation). The sequels and spin-offs are "more lax", for example heads tilting in ways a real figure cannot — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Trivia/TheLegoMovie)
- The Emmet tunnel-fall sequence was "the first time that we split Emmet apart". Animators were encouraged to create replacement gags (taking the figure apart and swapping parts) — [IndieWire roundtable](https://indiewire.com/2014/12/immersed-in-movies-a-roundtable-discussion-of-legos-emmet-falling-down-the-rabbit-hole-123747)
- LEGO Ninjago Movie (2017): the team could not "cheat" the articulation, but used stop-motion tricks such as extra bricks to stand in for knees — [VFX Voice](https://vfxvoice.com/martial-brick-arts-the-making-of-the-lego-ninjago-movie/)

### Inferences
- Rig rules: keep shoulders to pitch only, hands to rotation only and the head to yaw. Allow a small hidden head pitch (nod) and a small shoulder or arm cheat at low amplitude. Let the root and whole body tilt carry the attitude.
- Expressiveness comes from clear silhouettes (arms at distinct pitch angles, hands rotated to read) and from strong held poses. Detaching parts (pop-off heads and arms) is an approved comedy device. Bending is not.

### Gaps
- No sourced statement on silhouette or pose-design guidelines for arms, or on how long holds lasted.
- I found no sourced elbow or wrist bend in the 2014 film.

## 3. Facial animation

### Takeaway
The face was a flat, printed-style 2D face on a 3D body, "a 2D face on a 3D character." It was driven by a catalogue of eyes, mouths and brows projected onto the head. The aim was a decal or replacement feel, not a sculpted, deforming face. LEGO Batman (2017) later formalised this as a curve-based blendshape texture system.

### Cited Findings
- Animal Logic made "a catalogue of eyes, mouths and brows that were then projected onto the characters" to give Emmet, Wyldstyle, Bad Cop and Lord Business their personalities. Alfie Olivier (animation department supervisor): "It's a 2D face on a 3D character" — [search extract of making-of coverage; see Animal Logic project page](https://animallogic.com/portfolio/projects/tlm/)
- Faces were kept flat to respect the minifig look (same source as above).
- The team built a library of facial expressions per character. Lip sync was reported as cutting and pasting expressions and mouth shapes across frames, a stop-motion "sticker swap" approach (search summary; secondary) — [Animal Logic TLM page](https://animallogic.com/portfolio/projects/tlm/); [motionpictures.org](https://www.motionpictures.org/2014/02/how-the-lego-movie-got-its-stop-motion-look/)
- A facial rig built for the first film enabled subtle performances that made audiences feel for the characters. Coleman: "it's the nonverbal animation that sells the audience" (for example, a small eye motion on Emmet in an emotional beat) — [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature); [IndieWire](https://indiewire.com/2014/12/immersed-in-movies-a-roundtable-discussion-of-legos-emmet-falling-down-the-rabbit-hole-123747)
- LEGO Batman (2017, clarifies the technique): the SIGGRAPH 2017 paper describes a blendshape system for texture-based faces. Animators had real-time texture previews and sculpted contour curves by editing vertices and tangents, and new blendshapes were created on the fly per pose. Shapes were procedurally shaded to mimic layered pad printing — [Animal Logic publication](https://animallogic.com/technology/publications/scalable-blendshape-system/); [PDF](https://animallogic.com/wp-content/uploads/2023/06/Scalable-Blendshape-System-for-Texture-Based-Facial-Animation.pdf)
- Batman: "All the performances come from replacement animation, on rigid hard surface 'plastic' characters." Batman's eyes are only a glowing area under the cowl — [search extract, Animal Logic / Laughing Squid](https://laughingsquid.com/a-behind-the-scenes-look-at-how-animal-logic-animated-the-lego-batman-movie/)
- LEGO Movie 2 (Trisha Gum): animators treated the face essentially as 2D animation. Because minifig faces are so simple, "less is more" — [AWN](https://awn.com/animationworld/story-screen-trisha-gum-tackles-lego-movie-2-second-part)

### Inferences
- For a rig: use a texture-swap or texture-blend face (separate eye, brow and mouth layers) on a rigid head, with no geometric deformation. Use a phoneme and expression mouth library and key it stepped, like replacement stop-motion. Keep the art pad-print simple: black lines, few shapes.
- The 2014 film appears closer to a library or swap approach. The smooth curve-sculpt system is documented for Batman (2017), so treat smooth in-between deformation as a later evolution.

### Gaps
- No sourced count of mouth shapes, list of phonemes, or exact 2014 pipeline (pure swaps vs. blended textures). The sources contradict each other on "cut and paste swaps" vs. a "facial rig" and remain unresolved without the 3D World and fxguide texts.
- Rules for brow and eye shapes (for example pupil size changes, blinks) are not documented.

## 4. Timing: twos and threes, holds, brick blur, imperfection

### Takeaway
Animation was stepped on twos and threes (even sixes), with no motion blur at all. Fast action used "brick blur", a smear of character-coloured bricks, often for a single frame. Deliberate surface imperfection supported the handmade look.

### Cited Findings
- No motion blur: "we weren't going to use motion blur in the film, which was a first for us" (Animal Logic animation supervisor). Animators worked "on twos and threes, so it wasn't so smooth" — [motionpictures.org (The Credits)](https://www.motionpictures.org/2014/02/how-the-lego-movie-got-its-stop-motion-look/)
- Coleman: stepped keyed animation, with changes on "twos, threes or even sixes". He compared it to posing a character, advancing the film a couple of frames and moving it again — [Animation Magazine "Clicking Into Place"](https://www.animationmagazine.net/2017/02/clicking-into-place/) (2017 Batman article recalling the method)
- Brick Blur showed motion blur "as a smear of coloured bricks in place of the character" — [SIGGRAPH 2014 talk abstract, Baillet et al.](https://dl.acm.org/doi/abs/10.1145/2614106.2614179); [Animal Logic PDF](https://animallogic.com/wp-content/uploads/2023/07/The-LEGO-Movie-Construction-Animation-And-Demolition.pdf)
- Sarsfield: a little strip of bricks in the character's colours, shaped "as if someone had structured the motion blur with bricks". Elements were often visible for only one frame. Coleman: it "helps stop strobing", and if you stop on a fast frame "she may not be in the frame at all" — [fxguide (search extract)](https://www.fxguide.com/fxfeatured/brick-by-brick-how-animal-logic-crafted-the-lego-movie/)
- "If you stopped on any frame, you had to see the actual bricks, with no blurring." Scratches, fingerprints and wear were added to surfaces. Miller: computers make "clean, shiny, perfect and smooth animation very easily", so they chased "the imperfection you get when making a film by hand" — [Dark Skies](https://darkskiesfilm.com/how-did-they-animate-the-lego-movie/); [Filmofilia](https://www.filmofilia.com/lego-movie-cgi-handmade-animation-230233/)
- Ninjago reused brick blur for exaggeration and smear frames — [VFX Voice](https://vfxvoice.com/martial-brick-arts-the-making-of-the-lego-ninjago-movie/)

### Inferences
- Default to stepped keys on 2s, drop to 3s or 6s for slow or held beats, and avoid spline easing that reads as CG. Keep strong poses with holds between moves.
- Use smear or brick replacement frames, one to two frames long, for fast arcs instead of render motion blur.

### Gaps
- No sourced rule for when to use 2s vs. 3s. Whether faces stepped on the same rate as bodies is unconfirmed.

## 5. Rules and approved cheats

### Takeaway
The core rule from the directors was to stay true to the plastic toy: no joint bending, no squash and stretch, no motion blur, and only real articulation. Cheats were allowed only when they were invisible or toy-plausible: a cone neck with virtual plasticine for nods, slightly enlarged shoulders for shrugs, hidden hip separation, and parts popping off or being replaced.

### Cited Findings
- Coleman: "Right from day one the directors said they wanted no bending of joints and no squash and stretch. They wanted us to stay true to the nature of the real plastic toy." He also said that apart from some smoke and water effects "you could do it with Lego pieces – if you had the time" — [3D World via PressReader (search extract)](https://www.pressreader.com/australia/3d-world/20140520/281724087577080)
- No bending, no squash and stretch, no motion blur were reiterated as franchise principles; Batman needed more range of motion than Emmet — [VIEW Conference](https://www.viewconference.it/article/87/animal-logics-rob-coleman-talks-about-creating-a-lego-world)
- Cheats: the cone neck with virtual plasticine (nods), and enlarged shoulder joints with plasticine (shrugs) — [WindyCityLUG](https://windycitylug.com/an-awesome-look-at-the-making-of-the-lego-movie/). Hip separation for splits, hidden from camera (same source).
- Content rule (producer Dan Lin): "Lego minifigures can't kiss" — [Rideback](https://rideback.com/building-the-lego-movie-one-brick-at-a-time/)
- The sequels relaxed the rules, for example head tilts that are impossible for a real figure — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Trivia/TheLegoMovie)

### Inferences
- Rule set for a real-joint rig: hips pitch (independent per leg), shoulders pitch, wrists roll, neck yaw, whole-figure root translation and rotation. Optional "plasticine" cheats are a small neck pitch or roll (a few degrees) and a slight shoulder offset, used only when they cannot be spotted on camera. Any pose that would reveal missing studs or connections must be hidden by camera angle.

### Gaps
- I could not find the exact phrase "only do what a real minifig can do", or an official written rulebook. The quotes above are the closest.
- No numeric limits (degrees) for the cheats are published.
