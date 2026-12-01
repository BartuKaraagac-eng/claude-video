# The LEGO Movie (2014, Animal Logic): camera, lighting, materials, rendering look

Method note: the network blocked direct fetches of fxguide.com, cgw.com, animallogic.com (incl. the SIGGRAPH PDF) and expandedcinematography.com. The findings below come from search-engine extracts of those pages and of other sources. They are not from a full read. Quotes are as excerpted. Check them against the originals before treating them as verbatim.

## Camera: lenses, macro/tilt-shift feel, depth of field, movement, framing

### Takeaway
The camera is treated as a real camera operated at minifigure scale. It uses an anamorphic 2.39:1 frame, a fixed virtual lens kit of mostly wide lenses (about 18–21 mm), shallow but deliberately reduced depth of field with an anamorphic bokeh kernel, and keyframed "Steadicam-style" rigs with weight and inertia instead of floating CG cameras. Depth of field was mostly added in compositing (Nuke), not in-render.

### Cited Findings
- Aspect ratio 2.39:1, anamorphic version; 2K digital intermediate master — [IMDb tech specs](https://www.imdb.com/title/tt1490017/technical/); [ShotOnWhat](https://shotonwhat.com/the-lego-movie-2014)
- Pablo Plaisted (cinematographer / Layout Supervisor) led camera work that "strove to emulate a camera operated at a Lego scale" — [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html); [Animal Logic project page](https://animallogic.com/portfolio/projects/tlm/)
- The team avoided "floating, computer-controlled" cameras and used virtual Steadicam rigs, "all keyframe animated" — [Animal Logic project page](https://animallogic.com/portfolio/projects/tlm/)
- The rigs mimicked real camera rigs at minifigure scale, with weight and inertia keyframed in — [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html)
- A virtual lens kit was agreed with the directors early. Focal lengths sat mostly around 18–21 mm, and 40 mm was rarely exceeded. (This comes from an Animal Logic interview reposted on Tumblr, a secondary copy.) — [Tumblr repost](https://stuffxcmpltcy.tumblr.com/post/103713464023/the-lego-movie-anamorphic-virtual-cinematography)
- Craig Welsh (lighting supervisor): "if we really put a lipstick camera into a set built with LEGO and photographed it, the depth of field would be so shallow the backgrounds would be a blur." The team tested DOF settings against real photography — [CGW, Lighting the LEGO Movie](https://www.cgw.com/Press-Center/In-Focus/2014/Lighting-the-LEGO-Movie.aspx); [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html)
- Depth of field was "generally shallow". Overshooting DOF caused distracting "popping", so focus pulls were handled carefully, sometimes frame by frame on close shots — [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html)
- DOF pipeline: focus distance and f-stop were set in Layout, carried through lighting and finalized in comp. Alex Fry (Colour Pipeline Lead) built a "LegoLens" Nuke kit whose basic job was to "apply the Depth of Field accurately" from the layout camera. Options included an anamorphic focal-length factor, lens breathing and chromatic aberration — [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html)
- Lens breathing was often turned off because it shifted framing away from layout's intent — [Expanded Cinematography](https://www.expandedcinematography.com/industrialised-cinematography.html) (search extract; may refer partly to later films)
- Compositing supervisor Julien Leveugle said Peregrine Labs' Bokeh was used in about 90% of shots because of the miniature scale. It used a custom anamorphic kernel image throughout and sat in a "Lego Lens" group of about 8 instances with controls for chromatic aberration, lens breathing and f-stop offsets — [Peregrine Labs](https://peregrinelabs.com/blogs/news/defocusing-bricks-with-bokeh-animal-logic-and-the-lego-movie)
- Renders came out sharp (deep renders). Focus was matched later in comp with Bokeh — [fxguide, The art of deep compositing](https://www.fxguide.com/fxfeatured/the-art-of-deep-compositing/)
- Lens distortion was applied in the DI, only loosely modelled on anamorphic lenses — [Expanded Cinematography](https://www.expandedcinematography.com/industrialised-cinematography.html) (search extract; film attribution unclear)
- Comparison: on LEGO Batman (2017) the conceit was "a Lego sized film crew with say a tiny 50mm Lego lens", giving a shallow DOF "that obeyed the laws of physics, but just on a smaller scale". DOF and flares moved into Glimpse on that film — [fxguide, Keeping it real](https://www.fxguide.com/fxfeatured/the-batman-movie-keeping-it-real/)
- Directors' framing goal (Chris Miller): take "a very homemade, stop-motion LEGO brick film and try to make that as cinematic as possible" — [Indiewire / McKay interview](https://www.indiewire.com/features/general/immersed-in-movies-talking-the-lego-movie-with-chris-mckay-124407/) (search extract)

### Inferences
- Renderer rule: use a physical camera with a real sensor size and a minifig-scale lens kit. Mostly wide focal lengths (about 18–21 mm equivalent), a cap near 40 mm, and a 2.39:1 frame.
- DOF should come from real optics at miniature scale, but with a softened f-stop (a stopped-down "lipstick camera") so that sets stay readable. Defocus is strong at close range, and backgrounds are soft but recognisable. Use an oval (anamorphic) bokeh kernel. Avoid strong tilt-shift exaggeration: the macro feel comes from real-scale DOF, not a synthetic tilt-shift band.
- Camera motion should be keyframed with inertia and slight operator imperfection, as if shot on a dolly or Steadicam at minifig scale. Avoid weightless or impossible moves. Stepped (on-twos) motion of the camera itself is not documented.
- Keep focus pulls smooth, with no sudden DOF jumps.

### Gaps
- No primary source confirms the exact f-stops, sensor size or full list of focal lengths. The 18–21 mm figure rests on a secondary repost.
- Whether the camera itself was animated on twos is not documented.
- No source documents a "tilt-shift" technique as such.

## Lighting: practicals, philosophy, selling scale

### Takeaway
Lighting was physically plausible and photoreal, based on macro photography of real bricks. Sets were lit as if they were miniature sets lit by real fixtures, and practicals were often built from LEGO pieces themselves. Outdoor scenes used simpler environment lighting, while interiors borrowed action-film lighting. Ray-traced subsurface scattering and dense-geometry indirect light were central to selling the plastic scale.

### Cited Findings
- Welsh led a crew of 45: 3 lighting leads, a handful of compositors and 6 TDs. Only "legal" LEGO colours were used, and the plastic was emulated "with the correct diffusion and colors" — [Animation Mentor, 11 Lighting Tips](https://www.animationmentor.com/blog/11-lighting-tips-from-the-lego-movie/)
- The goal was "absolute photo-realism", supported by extensive macro photography of real bricks to set the shader and surface look — [CGW](https://www.cgw.com/Press-Center/In-Focus/2014/Lighting-the-LEGO-Movie.aspx); [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html)
- A photoreal look on a PRMan-based pipeline with physically plausible shading — [CGW](https://www.cgw.com/Press-Center/In-Focus/2014/Lighting-the-LEGO-Movie.aspx)
- Light rigs for sets, props and characters were built so scenes read as miniature sets lit by real light fittings. Practical lights were also used to draw attention to action — [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html) (truncated extract)
- Grant Freckelton (production designer): the aim was realism combined with a highly cinematic style. Outdoor scenes used simpler environment lighting, and indoor scenes used action-film lighting — [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature)
- Example: Welsh cited *Basic Instinct* and *The Rock*. A grille-shaped LEGO piece was placed over a fluorescent light to cast grate-patterned light — [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature)
- A colour script was planned, but key lighting was largely done "on the fly" after story changes — [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature)
- Welsh: LEGO plastic scatters light through it, so "you need to do a lot of ray-traced calculations to get subsurface scattering" — [CGW](https://www.cgw.com/Press-Center/In-Focus/2014/Lighting-the-LEGO-Movie.aspx)
- Point-based indirect illumination could not handle the geometric density of LEGO cities. The point clouds became immense, so more shading was moved into Glimpse — [Max Liani blog](https://maxliani.wordpress.com/2020/04/16/life-stories-the-glimpse-renderer-part-2/)

### Inferences
- Renderer rule: use physically based lights with inverse-square falloff at real (cm-scale) distances. Light should look like it comes from desk or studio-sized sources relative to the set: big soft sources, fast falloff and small-scale contact shadows. This sells miniature scale.
- Prefer motivated practicals made from LEGO elements (transparent bricks and light pieces, grille pieces as gobos) and real-world-style key lights.
- Strong colour bounce between saturated plastic surfaces and SSS translucency in thin and transparent parts are key scale cues. Global illumination must be ray-traced, because cached or point-based GI struggled here.

### Gaps
- The full "11 lighting tips" text and the complete Expanded Cinematography practical-lights section could not be retrieved.
- No source gives specific light intensities, colour temperatures or HDRI usage.

## Materials: plastic shading, SSS, imperfections

### Takeaway
Each brick type had one sophisticated plastic shader with several texture variants (roughness, "plastic warp", decals), assigned randomly or by hand. Scratches and stud details were semi-procedural, minifig prints were shaded as layered printing, and models got a small procedural transform jitter to look imperfectly assembled. Fingerprints, scratches and other imperfections were officially part of the look.

### Cited Findings
- Animal Logic modelled every element and virtually built every scene brick by brick. It mentions more than 2000 individual LEGO bricks "surfaced with scratches, fingerprints and imperfections" — [Animal Logic project page](https://animallogic.com/portfolio/projects/tlm/)
- Animators followed stop-motion rules as closely as possible, and imperfections such as fingerprint smudges were added on bricks — [LEGO.com](https://www.lego.com/en-us/categories/adults-welcome/article/was-the-lego-movie-stop-motion)
- SIGGRAPH 2014 talk (Smith and Heckenberg, "Bricks, Bricks and More Bricks"):
  - Every brick had a sophisticated shader and numerous texture variations, giving high-quality default shading.
  - "Multiple variants of textures could be randomly or manually assigned to channels such as plastic warp, roughness and decals."
  - Semi-procedural scratches and stud details.
  - Minifig decals were procedurally shaded "to give the effect of the layered printing".
  - "A small procedural transform jitter" simulated imperfectly assembled models.
  - [Animal Logic publication](https://animallogic.com/technology/publications/the-lego-movie-bricks-bricks-and-more-bricks/); [PDF](https://animallogic.com/wp-content/uploads/2023/06/The-LEGO-Movie-Bricks-Bricks-and-More-Bricks.pdf)
- Scale of build: 3,863,484 unique virtual bricks and 15,080,330 total pieces, as reported from the fxguide episode — [The Film Stage](https://thefilmstage.com/watch-creation-of-the-lego-movie-explored-in-extensive-30-minute-fx-guide-episode)
- LEGO's strict colour palette had to be replicated — [fxguide, Brick-by-brick](https://www.fxguide.com/fxfeatured/brick-by-brick-how-animal-logic-crafted-the-lego-movie/) (search extract)
- The render combined raytracing without radiosity caching (specular and glossy reflections and refractions), SSS and dense geometry — [Max Liani Q&A](https://videoandfilmmaker.com/wp/news/qa-animal-logics-max-liani-creator-glimpse-ray-trace-rendering-engine/)
- Rigs used real minifig articulation limits — [Wikipedia](https://en.wikipedia.org/wiki/The_Lego_Movie)

### Inferences
- Renderer rule: use a single parametric ABS plastic shader. It needs a glossy dielectric coat (IOR about 1.5), SSS or translucency, and a constrained official colour palette. Per-instance random variation should cover roughness maps, subtle normal "warp" (non-flat faces), scratch masks, fingerprint and smudge roughness masks, and decal wear.
- Apply a tiny random position and rotation jitter per brick, at sub-millimetre scale, so seams and gaps vary.
- Decals and prints should be a separate layer over the plastic, with their own roughness and slight edge wear.
- Mold seams, sprue marks and dust are plausible and in keeping with the look, but they are not documented for the 2014 film (see Gaps).

### Gaps
- No retrieved source explicitly mentions mold seams, sprue or injection marks, or dust as a surface layer on the 2014 film. "Dust" FX were made of bricks.
- Specific SSS parameters, roughness values and the colour list are not available.
- The full SIGGRAPH PDF was not readable, so how fingerprints were applied (texture variants or procedural) is unconfirmed.

## Brick-built effects and the "everything is LEGO" rule

### Takeaway
All effects (water and ocean, smoke, dust, clouds, fire, explosions, lasers, even motion blur) were built from real LEGO elements and animated by replacement, like stop motion.

### Cited Findings
- Lord and Miller: "We want all the effects to be made with replacement animation of Lego bricks like fire, water, smoke, and explosions." Also: "if there's supposed to be motion blur, we're doing a motion blur effect built out of Lego bricks" — [Indiewire](https://www.indiewire.com/2014/11/immersed-in-movies-going-deeper-into-the-lego-movie-with-directors-lord-and-miller-123847/)
- Clouds and water were made of bricks, as were buildings blown into brick pieces — [fxguide, Brick-by-brick](https://www.fxguide.com/fxfeatured/brick-by-brick-how-animal-logic-crafted-the-lego-movie/) (search extract)
- "Even simulated FX like oceans, dust and clouds were to be made of bricks" — [SIGGRAPH 2014 talk](https://animallogic.com/technology/publications/the-lego-movie-bricks-bricks-and-more-bricks/)
- Small smoke puffs used LEGO ice-cream pieces, and lasers were transparent rods (IMDb trivia, user-sourced) — [IMDb trivia](https://www.imdb.com/title/tt1490017/trivia/)
- Explosions were expanding spheres of transparent orange and yellow bricks (low-reliability source) — [eathealthy365](https://eathealthy365.com/the-animation-process-of-the-lego-movie-explained/)
- SIGGRAPH 2014 also had "Building Blocks for The LEGO Movie" (Gray, Coleman, Sarsfield, Heckenberg) and "Construction, Animation, Demolition", covering construction and destruction tools — [SIGGRAPH history](https://history.siggraph.org/?p=89547); [Animal Logic](https://animallogic.com/technology/publications/2014-lego-movie-construction-animation-demolition/)
- Animation was in a stop-motion style. McKay wanted it "imperfect and not slick", like brick films — [Wikipedia](https://en.wikipedia.org/wiki/The_Lego_Movie); [LEGO.com](https://www.lego.com/en-us/categories/adults-welcome/article/was-the-lego-movie-stop-motion)
- Characters were usually animated on twos for a handmade feel. The LEGO Movie 2 page says this explicitly about the studio's practice — [Animal Logic, LEGO Movie 2](https://animallogic.com/portfolio/projects/the-lego-movie-2/)

### Inferences
- Renderer rule: effects simulations drive the placement of instanced real LEGO parts, with no volumetrics or particles. Examples: water as animated transparent blue 1x1 and 1x2 plates or tiles; smoke as white or grey round pieces; fire and explosions as transparent orange, yellow and red pieces; lasers as transparent rods. Elements pop in and out per frame (replacement), stepped on twos.
- Every element must be a real LEGO part in a legal colour. No deformation of rigid parts and no squash and stretch.

### Gaps
- The exact element IDs per effect come mostly from fan or trivia sources.
- The step rate for effects is not documented.

## Render and compositing: renderer, motion blur, grain, grading, lens FX

### Takeaway
Rendering was PRMan plus Glimpse, a new Animal Logic ray tracer that began as a PRMan "rayserver" and grew into the main renderer during production. Motion blur was deliberately left out to mimic stop motion. DOF and lens effects (anamorphic bokeh, chromatic aberration, breathing, distortion) were added in Nuke and the DI, and the film was mastered as a 2K DI. No grain specifics were found.

### Cited Findings
- Glimpse started as a rayserver for PRMan because the show still relied on RenderMan's point-cloud SSS. It evolved during production into a renderer with fully ray-traced SSS — [CGW](https://www.cgw.com/Press-Center/In-Focus/2014/Lighting-the-LEGO-Movie.aspx); [Max Liani blog](https://maxliani.wordpress.com/2020/04/16/life-stories-the-glimpse-renderer-part-2/)
- Glimpse is a unidirectional path tracer, refined on The LEGO Movie. LEGO Batman (2017) was the first film rendered entirely in Glimpse — [Rendering the Darkness, SIGGRAPH 2017](https://history.siggraph.org/learning/rendering-the-darkness-glimpse-on-the-lego-batman-movie-by-heckenberg-emrose-reid-balzer-roille-et-al/)
- "A creative decision was made to not use motion blur" — [fxguide, Brick-by-brick](https://www.fxguide.com/fxfeatured/brick-by-brick-how-animal-logic-crafted-the-lego-movie/) (search extract)
- Motion blur was replaced by brick-built smear effects — [Indiewire](https://www.indiewire.com/2014/11/immersed-in-movies-going-deeper-into-the-lego-movie-with-directors-lord-and-miller-123847/)
- LegoLens and Bokeh in Nuke handled DOF, chromatic aberration and lens breathing. An anamorphic kernel was used in about 90% of shots — [Peregrine Labs](https://peregrinelabs.com/blogs/news/defocusing-bricks-with-bokeh-animal-logic-and-the-lego-movie); [Expanded Cinematography](https://www.expandedcinematography.com/the-cinematography-of-the-lego-movie.html)
- Master format: 2K digital intermediate — [IMDb tech specs](https://www.imdb.com/title/tt1490017/technical/)
- Glimpse renders carry a speckled, grit-like noise. This was noted on Expanded Cinematography, but it is unclear whether it was intended as grain — [Expanded Cinematography](https://www.expandedcinematography.com/industrialised-cinematography.html)

### Inferences
- Renderer rule: shutter at 0 (no motion blur). Use stepped or on-twos motion and render each pose crisply.
- Render sharp images and add physically matched defocus in post with an anamorphic oval kernel. Add mild chromatic aberration, light lens distortion and vignetting. Lens flares should be subtle in the 2014 look, since physically based flares arrived with LEGO Movie 2.
- Use a photographic grade that keeps official LEGO colours accurate, with saturated but believable values.
- Grain: treat it as optional and subtle, since it is undocumented.

### Gaps
- No source found on film grain, grading LUTs or the colourist for the 2014 film. Grading sources cover LEGO Batman (Sam Chynoweth, Baselight) and LEGO Movie 2 (Keiran Lee).
- Vignette use on the 2014 film is unconfirmed.
- Full fxguide "Brick-by-brick" text not retrieved: fxguide.com was unreachable from this session.
