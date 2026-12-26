# The hero

The opening decides whether the email looks like a top agency made it. The look: one striking real photograph from the very top of the email to below the button, edge to edge, with the logo, headline, line and button on the photo's own calm backdrop and the subject (the product, the person) just under the button.

## Making it

1. **Pick** the brand's best real photo for this email's idea from `assets/library.md`, one no other email has used. Lifestyle or product-in-scene beats a plain packshot. Open it and look. It must pass three tests: the subject is whole (no product, pack or person cut by the frame's sides or bottom, because that cut becomes the hero's edge); nothing of the subject touches the side you will extend (a dropper, arm or branch leaving the top of the frame gets continued by the image model, which is a drawn product); and it is wider than it is tall, or near square. A tall portrait fills most of the frame: crop it to the part that holds the subject first, then extend. Skip a photo with rounded or see-through corners unless you crop inside them first: the corners show at the join. When fewer photos pass than the flow has emails, crop one that fails down to a part that passes (a different part of a photo counts as the same photo, so use each once), or extend a plain-backdrop packshot group; never bend the tests.
2. **Extend it** so there is room for the type: `extend_hero` with the photo's link, `side: "above"` (every email hero; `"both"` only when the subject sits hard on the photo's bottom edge and needs ground under it), and a `scene` line in the photo's own terms. Say what really continues: "the same sunlit kitchen wall and window light", "rich blue sky continuing through the branches", "the same warm oak table running on". Never ask for a pale, plain or blurred area: it comes back as a flat haze that looks pasted on.
   - The tool paints the new area and pastes the original photo's pixels back over the result, so the product and people are exactly the brand's. It returns a tall image, 1024 by 2304, so a phone has room for all the type above the subject, and `original_box`: where the original sits. It takes about 40 seconds, so start every email's hero at once, one per email and no spares.
   - A local file (a crop you made) needs a link first: `add_photo` with `data_base64` returns one. Keep it under about 1MB.
3. **Read what comes back.** The tool checks the photo for free before it pays for anything: a photo that is too small, has rounded or see-through corners, or is a cutout is refused with the reason (nothing is used from the month's allowance), so pick or crop another. After making it, Flo looks at the result the way a viewer would and makes it once more if the extension shows; `review` has that verdict. `warnings` flags a subject running off the extended edge, or a result that still shows after the second go: look hard at that area, and if anything there looks drawn, crop the photo clear of that edge and extend again.
4. **Look at it** at full size. The join must be invisible and the new area calm enough to read a headline on. If the join shows, run it once more with a better `scene`. Never hide a join under flat colour, a blur or a gradient.
5. **Set it from `advice`, never by eye.** The result carries measured values:
   - `hero_min_height`: the hero's `min-height` at 600 and at 390. It puts the subject just under the button and never runs past the image (a taller hero shows a flat band).
   - `ground_at_bottom_edge`: `--ground`, the colour of the section under the hero, so the photo ends on a clean edge into the same colour. When the bottom edge is the subject itself (a shirt, a hand, a table), take `--ground` from the photo's backdrop colour instead and let the photo end on one clean straight edge. Each email's ground follows its own hero, so grounds differ across a flow; that is right.
   - `ink`: dark or light for the hero's logo, headline, line and button. Recolour the header logo to match. On a light-ink hero the button flips to the light version for that hero only; the sections below keep the ink that reads on their ground.
   - `subjects_attribute`: copy it, exactly as given, onto the element that shows the hero (the starter's `data-flo="hero"`). It lists the faces, hands and people Flo found in the image, and the render check maps them through your CSS at both widths. `type_clearance` says how far above the image's bottom edge the first face or hand starts at 600 and 390: the headline, line and button end at least 40px above it. For your own photo with nobody in it, write `data-flo-subjects="none"`.
   Set the image as the hero's background (`--hero-photo`) the way the starter does: full width, anchored to the bottom, never `cover` (which cuts the sides off a product range).
6. **Check it in the render** (`check.py`): any text, panel, badge or button over a face or hand fails, at 390 and at 600, and type must end 40px above one. On a phone at least the top third of the subject shows on the first screen (about 600px tall). When it fails, lower the photo (a taller hero) or shorten the type; never slide the type over the person.
7. **Look at the join and the corners** on the screenshots, above all by the button and in the top corners: a ghost (a faint half see-through copy of an edge, arm or object) or a smudged patch means the extension failed there. Extend again or crop that part away. Never keep it.

## When the photo has no room and the backdrop is plain
A studio shot on a flat or softly graded backdrop can be extended in code instead: repeat the smoothed edge rows upward and add matching grain. Use this only for plain backdrops; anything with texture, light falloff or objects goes through `extend_hero`.

## The sale email
The offer email of a flow (welcome email 5) still opens on a real photograph, with the saving as the giant headline on its backdrop. "Flat, clear bands" in the sale rules is about the sections below the hero: price rows, the guarantee, plain grounds. Never build a hero from a cutout on flat colour.

## Ad photos with text baked in
Never place them as they are. Prefer another photo. If it is the only good one, crop the text out, then extend. Crop only: never paint over text with a patch of colour.

## Never
- Type on a separate colour band above a boxed photo.
- Type over the subject.
- A gradient or dark overlay across the photo to make type readable. Pick calmer backdrop or different ink.
- A product, pack or logo drawn by an image model.
