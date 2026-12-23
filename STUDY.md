# Study — The Cat Clearly Did Not Knock Over That Mug

Blind round: no other entries seen, no earlier cat-mug entry opened.
Judged (most important first) on: (1) on-subject — calm house cat beside a
knocked-over coffee mug, totally innocent; (2) story reads in an instant;
(3) expression/body language funnier than the spill; (4) clean square
composition, eye straight to the joke; (5) craft in light/colour/rendering.
The winning reading: innocence obvious AND evidence just as obvious.

## Twelve concepts

1. **Direct wide-eyed stare, mug foreground right.** Huge orange tabby sits
   bolt upright left-of-centre, enormous round eyes locked on the viewer,
   paws neatly together; a big red mug lies on its side in the right
   foreground, coffee flooding toward the viewer, paw prints in the spill
   leading back to the cat. Scores: subject 5, instant 5, expression 5,
   composition 5, craft 4. The stare *is* the denial; the prints are the
   evidence. Thumbnail-proof.
2. **Glance away (side-eye).** Same staging, pupils slid hard away from the
   mug, head still facing us. Expression 5 (classic guilt), but a vision
   judge may read it as merely looking at something off-frame; instant 4.
3. **Whistling innocent.** Eyes up at the ceiling, mouth a tiny "o", one paw
   behind the back. Funny, but whistling reads poorly on a cat face in flat
   shapes; expression 3, craft risk.
4. **Frozen mid-paw.** One paw still raised over the toppled mug, caught in
   the act. Story 5, but "sitting calmly / completely innocent" fails —
   criterion 1/3 risk: it reads guilty, not innocent.
5. **Top-down table view.** Cat and spill seen from above, spill shaped like
   a question mark. Clever, but the face (criterion 3) is foreshortened and
   weak; expression 2.
6. **Extreme close-up face, mug tiny in corner.** Expression 5, but the mug
   and spill shrink below instant-read size; story 2, composition 3.
7. **Cat behind the spill, mug between viewer and cat.** Depth staging,
   spill as a brown "moat". Mug occludes paws; prints hidden; instant 3.
8. **Two-panel before/after.** Left: mug upright, cat reaching. Right: spill,
   innocent stare. Story 5 but splits the square, halves the face, and the
   brief asks for one picture of the aftermath; composition 2.
9. **Cat wearing a halo / angel wings.** Instant gag, but props replace
   expression; criterion 3 says the *look* must sell it. Expression 3,
   and halo clip-art cheapens craft.
10. **Speech bubble "who, me?"** Text is allowed, but criterion 2 rewards a
    story that needs no caption; leaning on words concedes the picture is
    weaker. Keep as fallback only.
11. **Profile cat, nose in the air, mug behind it.** Snooty denial is funny,
    but a profile face loses the wide-eyes stare; expression 3.
12. **Kitten, oversized mug.** Cute scale joke; but a kitten reads "accident"
    more than "denial", and the mug must stay a normal coffee mug to read
    instantly. Expression 4, story 4.

## Choice

Concept 1, with one borrow from concept 2: pupils centred on the viewer
(the level stare) but the head tilted a few degrees — the tilt is the
"who, me?" without words. Evidence stacked three ways so it survives a
thumbnail: (a) mug clearly on its side, mouth open toward the spill;
(b) a glossy coffee flood with droplets reaching the bottom edge;
(c) three coffee paw prints walking from the puddle straight to the cat's
neatly-placed front paw, which has one brown toe. Innocence stacked too:
huge round eyes with small pupils, raised brow arcs, ears up, tiny flat
mouth, paws together like a choirboy, tail curled tidily around its feet —
everything about the body says "I have been sitting here for hours."

Colour: teal wall against an orange tabby (complementary pop), warm wood
table, red mug as the third accent, dark-brown coffee. One soft window
light from upper left, clean shapes, thick dark outlines, no clutter —
a framed picture and nothing else on the wall.

## Rendering plan

Stdlib-only Python (no PIL guarantee in the sandbox): own rasteriser
(scanline polygon fill, rotated ellipses, cubic-bezier blobs, thick round
strokes, alpha blending) at 2048×2048, box-downscaled to 1024×1024 for
anti-aliasing, own PNG encoder via zlib/struct. Deterministic, no assets.
