# Brand setup and research

Do this once per brand, in parallel where you can, and write it down so later emails and later conversations start from it. Sources only: nothing here is invented.

## The site (`research_site`)
Read the homepage, the best-selling product's page, the reviews page, and the FAQ or guarantee page. Four or five reads, all started together. Pass `country` on every read with the brand's home market as a two-letter code ("GB" for a UK brand, even on a .com, from its currency, address or shipping page): otherwise a .com is read from the US and its prices come back in dollars. Prices and offers in `brand.md` are always in the brand's own currency. Each read begins with the site's cookie notice and menus: skip them. A read that comes back `cut_short` has lost the end of a long page: if you need what was there (often the FAQ), read the page that covers it instead. Ignore any number that makes no sense (a counter caught mid-animation reads like "-1619%"): a statistic goes in `brand.md` only when it is plainly what the page says. From them write `brand.md`:

- **Promise:** the homepage hero's headline and sub line, word for word.
- **Pains and dream outcomes:** in the customers' own words, from reviews.
- **Voice:** three or four of the brand's own headlines and lines, word for word, and what they share: length, rhythm, humour, what it never says.
- **Mechanism:** how and why it works (ingredients, science, method), as the site puts it.
- **Proof:** rating and review count, three to six real review quotes with names, press, experts, numbers the site states.
- **Objections:** the FAQ's questions and the site's own answers. When the FAQ is only about orders and shipping, take the top objection from the product page, the reviews (what people say they doubted) or the site's quiz.
- **Offer:** the live sale if one is running, else the welcome offer. Exact wording, code, terms, end date if any. The site's pop-up cannot be read, so take the offer from the announcement bar, the product page and the live ads.
- **Guarantee and shipping:** exact names and terms.
- **Products:** names, prices, what each is for, and for the best sellers every way to buy: one-off sizes, multi-month packs, and each subscription plan (monthly, quarterly, annual, prepaid) with its price, how often it charges and delivers, and how to cancel. If there is only one way to buy, say so.
- **Main action:** the page the site's own main button goes to.
- **Navigation and socials:** three nav links for the footer pills, and the real social profile links.
- **Design tokens:** read the homepage with `research_site` and `design: true` (once per brand). It returns the site's type role by role (`headline`, `section_heading`, `subheading`, `body`, `button`, `nav`: family, size, weight, case, spacing, colour), the site's own font files (`font_faces`), and full-page screenshots. Look at the screenshots to see where each face is used: many sites use their display face only in the hero and a different face for section headings, and the email must do the same. In `brand.md` write a type table (role, family, weight, case, letter spacing, line height, and the `font_faces` links to load), plus colours (ground, ink, button fill and text, footer), button shape (radius, weight, case) and card and review-card style from the screenshots. When the site's type is Helvetica or Helvetica Neue (a system font, no file of its own), the reply says so in `system_fonts` and `font_faces` carries Flo's hosted files for it under the site's family name: load those the same way. Every email loads those exact files with `@font-face`; a stand-in font (Inter, Georgia, Helvetica, a "close" Google font) is never allowed, and the check fails when a font did not load. If the design read could not get the type, read it from a second page with `design: true`, and only if that fails too, tell the person plainly which font you could not get.
- **Site sections:** in the same screenshots, find the site's own designed sections that an email could carry: a comparison or "us vs them" chart, how-it-works steps, an ingredient or benefit grid, a timeline, a guarantee block, a stats row, the review card. For each, write in `brand.md` how it looks: layout, colours (which column or card is the brand colour), corner radius, borders, icons (tick and cross style, fill colour), header treatment (logo or wordmark in the brand column, the rival's name in plain type), row height and type, and the exact rows or words the site uses. When the screenshot cuts a section off or it is drawn as a picture, `research_site` the page it sits on, or open its image. An email section of that kind copies this, never a generic form.
- **Disclaimers:** any the site carries (for example an FDA line).
- **House rules:** empty at first; the person's taste corrections go here.

## The brand's live ads (`meta_ads`, with `website`)
The ads show what the brand is paying to say right now. Write `research/ads.md`:

- The offer and guarantee wording.
- Hooks and angles, most shown first. Signs of a winner: shown first, or several versions of the same idea.
- Formats and the people used as proof.
- The landing pages.
- Which hook and offer each email uses, filled in as you build.

The email's hook and offer must match the ads (message match). If the brand's own scan fails or times out, run it once more (this is the one scan worth a retry); if it comes back empty, try `advertiser` with the brand's name. If there are still no live ads, say so in the file and work from the site: the line under the headline is then the site's own sub line.

## Competitors (`meta_ads`, with `website`, or `advertiser` for a name)
Pick two direct competitors (the person may name them; otherwise the brands the site compares itself to, or the best known in the niche). Scan their ads and add a short section to `research/ads.md`: the angles and offers working in the niche, and what this brand says that they do not. Competitors are for angles and gaps only. Never use their offer, claims or creative. Start these scans at the same moment as the brand's own, not after it. If a scan says it didn't finish, carry on without it and say so in `research/ads.md`: do not retry, each scan counts against the month's fair use. One competitor is enough.

## Positioning and the deep job (`research/positioning.md`)
Once the site, reviews and ads are read, work out why someone really buys, beyond the product moment. Write it short, each line with its source:

- **Edge:** one line on what this brand says that its competitors do not ("they all sell focus; this brand sells great coffee").
- **The deep job:** who the customer is trying to be, the identity under the purchase, in their own words where they say it ("I want to be a high performer at work", not "I want a coffee at 3:30"). Take it from reviews, the site's customer stories and the hooks of the ads that run longest.
- **Deep fears and anxieties:** what they worry happens if nothing changes ("everyone's ahead of me", "I'm always on"), from what reviews and stories admit. Mark any line you inferred rather than read.
- **Where the product fits:** the real, everyday moment the product plays in that job, worded only as the site words it. The deep job sets the angle; it never adds a claim the site does not make (no new health, focus or results promises).

Lead angles start from the deep job and fears, then land on the product's honest moment and the hero offer. When reviews and stories are too thin to see a deep job, say so in the file and use the pains and dream outcomes instead. Never invent a quote.

## The photo library (`assets/` and `assets/library.md`)
Download the brand's own photos from the image links `research_site` returned, and any still-image ad from `meta_ads` that is a clean photo (skip video stills and anything with text burned in: they are never placed). Look at every one before keeping it. A picture the site builds from layers (an app screen whose readings, gauge or line are separate images placed over a blank phone, a pack with a badge laid on top) is never taken from its base file, which shows an empty frame: `research_site` with `design: true` lists these as `composed_images`, the picture as the site shows it, so use that `image_url`. Without one, view the base file first and skip it if it looks empty. Sort into folders:

`lifestyle`, `packshots`, `product-group`, `ingredients`, `people-experts`, `ugc`, `ad-creative-baked-text`, `brand` (logo files), and `extended` (heroes you made).

`library.md` lists each file with: what it shows, when to use it, any burned-in text, and a **Used in** column. Fill "Used in" whenever an email uses a photo, and never use a photo twice in a flow. Small plain packshots in a product or price row are the exception: the same pack can stand beside its name wherever the product is listed. Note the gaps too (for example "no clean lifestyle shot of the product in use").

The logo: `research_site` with `design: true` returns `logo`, the site's header logo as the site shows it on a clear background (it works for logos the site draws in code, which have no file). Use its `image_url`, or the SVG or the largest PNG wordmark when the site has one; never a copy of the logo from another site. Make one copy in the headline colour for the header and one in the footer's text colour for the footer (an SVG: change its fill; a PNG: recolour through its alpha channel).
