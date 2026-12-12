# Brand setup and research

Do this once per brand, in parallel where you can, and write it down so later emails and later conversations start from it. Sources only: nothing here is invented.

## The site (`research_site`)
Read the homepage, the best-selling product's page, the reviews page, and the FAQ or guarantee page. Four or five reads, all started together. Each read begins with the site's cookie notice and menus: skip them. A read that comes back `cut_short` has lost the end of a long page: if you need what was there (often the FAQ), read the page that covers it instead. Ignore any number that makes no sense (a counter caught mid-animation reads like "-1619%"): a statistic goes in `brand.md` only when it is plainly what the page says. From them write `brand.md`:

- **Promise:** the homepage hero's headline and sub line, word for word.
- **Pains and dream outcomes:** in the customers' own words, from reviews.
- **Mechanism:** how and why it works (ingredients, science, method), as the site puts it.
- **Proof:** rating and review count, three to six real review quotes with names, press, experts, numbers the site states.
- **Objections:** the FAQ's questions and the site's own answers. When the FAQ is only about orders and shipping, take the top objection from the product page, the reviews (what people say they doubted) or the site's quiz.
- **Offer:** the live sale if one is running, else the welcome offer. Exact wording, code, terms, end date if any. The site's pop-up cannot be read, so take the offer from the announcement bar, the product page and the live ads.
- **Guarantee and shipping:** exact names and terms.
- **Products:** names, prices, what each is for.
- **Main action:** the page the site's own main button goes to.
- **Navigation and socials:** three nav links for the footer pills, and the real social profile links.
- **Design tokens:** the site's headline and body fonts, its colours (ground, ink, button fill and text, footer), button shape (radius, weight, case), card and review-card style. `research_site` returns no CSS, so fetch the homepage's HTML and its main stylesheet yourself (a plain download of a public page) and read the values there. One fetch, two minutes at most: what you cannot confirm, take from what the site visibly does and note it as unconfirmed in `brand.md`.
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

## The photo library (`assets/` and `assets/library.md`)
Download the brand's own photos from the image links `research_site` returned, and any still-image ad from `meta_ads` that is a clean photo (skip video stills and anything with text burned in: they are never placed). Look at every one before keeping it. Sort into folders:

`lifestyle`, `packshots`, `product-group`, `ingredients`, `people-experts`, `ugc`, `ad-creative-baked-text`, `brand` (logo files), and `extended` (heroes you made).

`library.md` lists each file with: what it shows, when to use it, any burned-in text, and a **Used in** column. Fill "Used in" whenever an email uses a photo, and never use a photo twice in a flow. Small plain packshots in a product or price row are the exception: the same pack can stand beside its name wherever the product is listed. Note the gaps too (for example "no clean lifestyle shot of the product in use").

The logo: get the SVG or the largest PNG wordmark. Make one copy in the headline colour for the header and one in the footer's text colour for the footer (an SVG: change its fill; a PNG: recolour through its alpha channel).
