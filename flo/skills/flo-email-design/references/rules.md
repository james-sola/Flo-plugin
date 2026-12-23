# The rules

Every one of these came from a real correction. They apply to every email. `check.py` fails the ones code can see; the rest are yours to see in the screenshots.

## Above the fold
- Logo centred at the top, then the headline, one supporting line, and the button: all visible on a phone without scrolling.
- A striking real photograph, full bleed, behind all of it. Header text and button centred.
- The header logo is the same colour as the headline. Navy headline, navy logo. White headline, white logo. Recolour the wordmark through its alpha channel; never leave a dark logo on a dark photo.
- No eyebrow, anywhere: no small label, pill or kicker above the headline or above any section heading, in any case or style. The heading opens its section on its own. No "Day 2 of 5".
- At most one round badge (a circular sticker such as "100-day guarantee") in an email, and only for a second fact the headline does not already say. At most one ticker.

## Words
- Settle four things before you write a word, from the homepage, the product page and the FAQ or story page: the **voice** (three or four of the brand's own lines, word for word, and what they share: length, humour, what it never says), the **reader** (who they are, the moment they are in, what makes them hesitate), the **edge** (the one thing only this brand can say) and the **deep job** from the research. The kit gives you colours and type, not these.
- A theme someone gives you (a season, a mood, an occasion) is the setting, never the message. The message is why this product, for this reader, in that setting.
- Every heading gives the reader something: a benefit they would pay for, a fact that proves it, or a doubt answered. Put a rival's name on it: if it is still just as true, it is too generic, so rebuild it on the edge, a real detail or the reader's own words.
- Never settle for a line that only sets a mood, or a neat rhyme or pair of opposites that says nothing about the product. Wordplay is welcome when it carries the benefit and the brand talks that way.
- Write in the brand's voice: each heading should sit next to the brand's own lines without standing out. A real benefit never means a new claim: promise only what the site promises.
- Benefit headline in short giant lines. No price in the headline (sale emails are the exception, below).
- Lead with the same pain or dream outcome the brand's site hero and live ads lead with, in the customers' own words.
- No em dashes or en dashes anywhere, including the subject and preview.
- Subject line and preview text for every email. The preview adds what the subject leaves out, 40 to 110 characters.
- Every email has its own angle. No heading is used twice in a flow.
- Offers are true. The hero offer is the live sale or ad offer, otherwise the site's welcome offer. Never "when you register". No deadline or "last chance" when the offer does not end.
- Never invent a product, price, offer, code, review, star rating, statistic, ranking or guarantee. If the site does not say it, the email does not say it.

## Type
- The brand's real fonts only, loaded from the site's own files with `@font-face` (`research_site` with `design: true` lists them). Never a stand-in (Inter, Georgia, Helvetica or a "close" Google font) when the site has a font file. A site set in a system font (Arial, Georgia) has none: use the `font_faces` `research_site` gives for it, or the closest Google Font when it gives none, and never ask for a file.
- Each face in the role the site gives it: the hero face only for the H1 when that is how the site uses it, the section-heading face for H2s, the body face for copy and buttons, with the site's weights, case and letter spacing.
- No widows: a heading never ends on a line with one short word. Put `text-wrap: balance` on every heading and break the headline's lines by hand so each is a whole phrase; the check fails a widow.
- Headline lines never touch. Set line-height from the font's real letters (figures, "$" and descenders included) at both widths; the check fails overlapping lines.

## Buttons
- A button above the fold and the same button again at the end, at least.
- Button copy is the benefit or the offer in the customer's voice: "Claim my 50% off", "Try it risk-free", "Find my formula". Never "Buy now", "Shop now" or "Learn more". No price on a button unless the price itself is the offer.
- The button links to the site's main action: its buy page, its membership page, its quiz. Never a side page.
- Nothing sits beside a button on its line: no price, note or second link.
- The button never blends in. Nothing next to it shares its colour (no black card beside a black button). It is the highest-contrast thing in its area.
- Keep the button as the brand's site draws it. Never add an outline, stroke, glow or shadow the site's own button does not have. When its colour is weak on the ground, change what is behind it (a lighter or darker card or ground) or use the site's other button style.
- Button shape and type follow the brand's site. So does its colour, when that colour stands out on every hero of the flow. When it does not, contrast wins: use the site's next button style (most sites have a light and a dark one). The shape, size and type are locked across the flow; the fill may flip between that light and dark pair, so a dark hero gets the light button and a light hero the dark one. Never drop the best photo to keep one fill.

## Hero and photos
- Seamless hero: the type sits on the photo's own extended backdrop, never on a separate band above the photo. See `hero.md`.
- The hero runs into the next section with no visible join: the first section starts on the same colour the photo ends on, with no band, line or change of shade between them.
- No abrupt transition where a photo ends: it ends on a clean edge into a ground of the same colour, or carries on as the ground. No gradient over the hero, no fade to hide a seam, no gradient into the footer.
- Type never sits over a face, a product or a busy part of a photo, and it reads at a glance on a phone: the headline, the line under it and the logo sit on a calm, even part of the backdrop, dark type on a light area or white type on a dark one. If you have to squint, move the type, extend the backdrop or choose another photo. Never fix it with a gradient, a shadow or a tint over the photo.
- The hero photo shows the product, or a person with it. An ingredient or texture on its own is a section photo, never a hero.
- Real brand photos and logos only. Never redraw a product, a pack or a logo. Products at real scale.
- No person or product cropped or cut off, in any photo. Faces whole, packs whole.
- No photo used twice in an email or across a flow (small plain packshots in a product or price row may repeat). Ad creative with baked-in text is never placed as it is.
- Welcome email 1: the hero shows the core offer and the brand's product range.
- Every photo in an email shares the hero's light and colour.

## Layout
- The ground is one exact colour from the site's list, never a near match picked to blend with a photo's backdrop. When the photo's backdrop is tan, beige or brown and the brand's is not, use another photo or extend this one into the brand colour. The footer follows the site's own footer or main brand colour, not a dark brown or black the site does not use as a background.
- Ground colours come from the brand's own palette: the colours the site uses for its backgrounds, as `research_site` lists them. Never a colour sampled from a photo (no brown or beige ground because the photo is warm). Choose a hero photo whose backdrop already is a brand colour, or extend it into one.
- One continuous ground from logo to footer. One equal gap between headline, line, pill and button, and between sections.
- Flowing and cohesive: the whole email reads as one piece. One ground colour carries from the hero to the footer; a section that needs contrast is an inset rounded panel on that ground, never a new full-width band. The same card style, corner radius and gap all the way down.
- Everything lines up. Every card, panel and row sits on the same left and right edges at each width, a column of cards shares one width, and numbers, icons and text inside rows share their edges and centres. A card that ends short of the cards above or below it is a mistake.
- Phone first: lay out and judge the 390 render before the 600 one. Type, cards, icons and products are sized to read easily there.
- Products are shown big: a pack shot fills most of the width of its card or section on a phone. Never a small picture floating in an empty card.
- An offer section holds its own button: the saving, the product and the button together in the same card or section, the button straight under the product. Badges and guarantees come after the button.
- Three to five sections after the hero, each a different form (benefit cards, a product row, a review, how-it-works steps, a guarantee card, a comparison), building one story to the closing button.
- When the site has its own design for a section (a comparison or "us vs them" chart, steps, a benefit grid, a timeline, a guarantee, a stats row), the email's version copies it: the same layout, colours, column treatment, icons and words, scaled to 600 and 390. The generic forms in `components.html` are only for sections the site does not have. Claims the site makes in that section still pass the truth rules: leave out a row you could not stand behind in an email (for example a health or sleep claim).
- Press is shown with the publications' real logos, as the site shows them, in one centred row or one logo above each quote, all in one colour. Never a publication's name typed out as a label. If the site has no press logos you can use, leave the press section out.
- Centred by default: headings, press, guarantees, short lists and their icons are centred on a phone. Left-aligned text only inside a long review or a step-by-step list.
- Reviews are in the customer's real words and copy the site's own review card: its stars, its name line, its shape. When the site's card is a widget you cannot read, use the plain card in `components.html` with the stars in the brand's colour. They sit in their own container.
- Glass cards (soft translucent panels) where they suit the brand.
- A discount code sits alone in its pill as "Use code: CODE". With no code, a short offer pill ("50% off + free shipping"). Terms go outside it as plain copy.
- Across a flow the header, type, button, card style and footer are locked: write that shared style once and use it word for word in every email's file. The angle, photos, ground colour and the mix of section forms change.

## Sale emails
- The saving is the headline, in the biggest type: "30% OFF", "UP TO 40% OFF" when only some products are included, or the product's name when the offer covers one product. Never a bare price. When the saving differs by pack, headline the one the brand's ads state if it is true of the entry pack, else "UP TO" the largest.
- The benefit is the line under it. Products in clear rows with the was price, the now price and the saving. Gifts in a titled list.
- Flat, clear bands. Clarity beats effects on a sale.

## Footer (the same for every brand)
- Solid brand colour with a hard top edge: the site's own footer colour, or its darkest brand colour. The small legal text must read easily on it.
- The big footer logo is the header wordmark.
- Three stacked outline pill links, about 168 by 44, from the site's own navigation ("Shop all", "The science", "Reviews").
- Solid social glyphs in the footer's text colour, no circles around them, linking to the brand's real profiles: only the networks the site links to (more glyphs are in `components.html`). A site that links to none gets a footer without the row: never guess a profile, never hold the email to ask for one.
- `{{ organization.full_address }}` exactly as written, then an underlined Unsubscribe.
- No "you're getting this because" line.
- Disclaimers and fine print (12 to 14px) go on their own line right above the footer, never inside it and never tucked under a button mid-email. After the closing button's section is where it belongs.
