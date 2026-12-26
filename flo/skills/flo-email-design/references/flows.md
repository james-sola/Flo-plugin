# Flow playbooks

One job per email. Each email moves one force: it raises the dream outcome, proves it is likely, shortens the wait, or lowers the effort and risk. Fill every email from `brand.md` (promise, pains, mechanism, proof, objections, offer, guarantee) and `research/ads.md` (hooks). Every email carries the button above the fold and again at the end, to the site's main action.

## Rules for every flow (James's playbook)
1. **Buyers leave.** Anyone who orders drops out before the next send. Say who leaves in the flow's segmentation line.
2. **Offers fit the person.** First-order codes go only to people who have never bought. Past customers never get a first-order offer. Only real, live offers are printed.
3. **No discount in email 1 of any abandonment flow.** Intent is highest there; a code teaches people to abandon.
4. **Subject line and hero carry the email.** Each gets a benefit- or pain-led subject, preview text and hero headline.
5. **Proof stack:** when they will feel or see the result, what goes in and how it is tested, reviews with names, and the money-back guarantee if the brand has one.
6. **Subscribe and save is the default second step** for one-time buyers when the brand sells subscriptions. Subscribers are left out of one-time flows, and their next step is a longer plan when the brand sells one (Bigger plans, below).
7. **The shopper's own products, never a named product.** Browse and cart emails are about the one product the person looked at or added; checkout is about every item in their order. That product block is live: Klaviyo fills it in for each person, and Flo adds it above the footer of every cart, checkout and browse email when the flow is built in Klaviyo (`build_flow`). So never bake a pack shot in and call it "your cart" or "your order". Design the email around the brand's promise and proof, end the last section so a product row can follow it on the same ground, and say in the flow's brief that the live product block is added on the way into Klaviyo.
8. **One look per flow.** Email 1 sets the look and every other email follows it. Everything lands in Klaviyo as a Draft; a person switches it on.

All flows for a brand sit on one board, each as its own `flow` in the email's first-line comment, and no photo repeats across any of them.

## First, the funnel
Look at how the site sells before choosing flows:
- **Welcome offer** (pop-up with a discount): welcome flow, and the offer is that welcome offer or the live sale.
- **Quiz funnel** (the site's main button is a quiz): the welcome flow's job is to get the quiz finished; quiz takers get the quiz flow instead.
- **Subscription or trial:** the risk-reversal and "how it fits your routine" emails matter most; post-purchase is about the second order, then the longer plan (Bigger plans, below).

## Welcome (5 emails: straight away, day 1, day 3, day 5, day 7; for people who have never ordered; buyers leave)
1. **Dream outcome and offer.** Feels like the homepage hero: the site's promise as the headline, the ad's hook as the line under it, a striking lifestyle photo, three or four benefit cards, the offer pill. The hero shows the core offer and the product range.
2. **Mechanism.** How and why it works: the ingredients, science or method, a product shot, three how-it-works points.
3. **Proof.** Real reviews in customers' words, the rating and count, an expert, press or founder line.
4. **The top objection,** answered head-on, with the question itself as the headline.
5. **Risk reversal and the offer again.** The offer as the huge headline (sale rules), the guarantee card, the bestseller or starter bundle, subscribe and save. "Risk-free", not "last chance", unless the offer really ends.

The welcome code is front and centre in email 1 and a quiet reminder in emails 2 to 4. With no welcome offer, email 1 leads with the bestseller and email 5 is the starter bundle or risk-free trial.

## Quiz (7 emails: 30 minutes after the quiz, then days 1 to 5 and day 7; buyers leave)
Written to the person's quiz result. 1 their result and the product it points to; 2 why that product fits their answer (mechanism); 3 people like them (proof matched to the result); 4 their likely objection; 5 how it fits their day; 6 the offer and guarantee; 7 a plain last note from the founder. Non-buyers then get lead campaigns.

## Abandoned checkout (3 emails: 1 hour, day 1, day 2; starts on Started Checkout; anyone; leaves on order)
They were closest, so short and direct.
1. **Your order is saved.** Their order, the way back to checkout, and reassurance: delivery time, guarantee, secure checkout. No offer.
2. **Proof and the main doubt.** Reviews, when they will see the result, the guarantee. No offer.
3. **Finish it.** People who have never bought get the welcome code; past customers get a plain reminder with subscribe and save.

## Abandoned cart (3 emails: 4 hours, day 1, day 2; starts on Added to Cart; anyone; leaves on checkout or order)
1. **Still yours.** The product they added, its main benefit, the button back to the cart. No offer.
2. **The doubt.** Reviews for that kind of product, when they will see the result, the guarantee. No offer.
3. **Come back.** People who have never bought get the welcome code; past customers get the bestsellers that pair with it. Never invent urgency.

## Browse abandonment (2 light emails: 2 hours, day 1; starts on Viewed Product; nobody who had this flow in the last 30 days; leaves on cart, checkout or order)
1. **The one you looked at.** The problem it solves and one review. No offer.
2. **Not sure which one?** Bestsellers and the guarantee, for people still comparing. No offer.

## Post-purchase, first order (5 emails: 1 hour, day 3, day 10, day 18, day 25; one-time buyers, subscribers get their own welcome)
The job is a habit and a second order by day 25.
1. **Thank you,** and what happens next, as a plain note from the founder. No sell.
2. **How to use it:** how much, when, what to pair it with, how long until results, in the site's own guidance.
3. **How are you finding it?** The review ask, after a week of use; the brand's review reward if it has one.
4. **The one that pairs with yours.** The natural second product, with subscribe and save.
5. **Running low?** Restock before the pack runs out, and make the bigger step the main offer: subscribe and save, or the larger pack when there is no subscription (Bigger plans, below). The same size again is the quiet second choice. Timing follows the pack: a 60-day pack restocks at day 55.

## Post-purchase, returning customers (3 emails: 1 hour, day 7, day 25)
1. **Good to have you back:** short and warm, not a how-to.
2. **Something else:** the product that pairs with what they keep ordering, or what is new.
3. **Time to restock?** They already trust it, so lead with the bigger step: subscribe and save, or the multi-month pack or prepaid plan if the brand sells one. Skip this email if the site has neither.

## Subscribers (5 emails: straight away, day 10, day 35, day 67, day 74 on a monthly plan; starts on Subscription started; leaves on cancelling)
Only when the brand sells subscriptions. `build_flow` kind `subscription_welcome`; Klaviyo adds what they subscribed to above the footer.
1. **You're in.** What arrives and when, and how to skip, swap or pause. No sell.
2. **Get the most from it.** The site's own guidance, and when to expect a result.
3. **How is it going?** After the second delivery: results from people at the same point, and the review ask.
4. **The bigger plan,** a week after the third delivery and well before the next charge.
5. **The doubt about it,** a week later: "what if I want to stop?" or "what if I have too much?", in the brand's own terms.
Emails 4 and 5 exist only when a longer plan passes the test below; without one the flow is the first three. Other delivery gaps move the days: the ask stays a week after the third delivery.

## Bigger plans (quarterly, annual, multi-month packs)
This raises LTV after the first order: people commit for longer once the product has earned it.

**Is it right for this brand?** All four, or leave it out:
- The brand sells that plan now. Read every buying option on the product page and note its price, how often it charges and delivers, and its cancel terms. Never invent a plan, a saving or a free gift. If there is none and the product suits one, tell the team in one line that it is worth testing, and carry on without it.
- People use the product up or use it all year. A one-off purchase (a mattress, a gift) has no plan to move to: sell what pairs with it.
- The longer plan is really better for them: cheaper per month, or fewer deliveries with something extra.
- It keeps. A year of something that goes off is only right when it is paid yearly and still delivered fresh.

**One step at a time,** to the next plan the brand sells:
- One order: subscribe and save, or the larger pack. Not annual: it asks too much of someone still deciding.
- Monthly: quarterly, after the third delivery. Straight to annual only when there is no quarterly.
- Quarterly: annual, after the second or third delivery.
- Annual: nothing to upsell. A clear notice before renewal, then what pairs with it.
Never pitch a plan someone is already on, and never to someone who has cancelled or paused.

**The email.** Lead with what they keep (the routine, never running out), with the saving as the proof. Work the saving out against what this person pays now, like for like: the monthly plan's price, never the one-off price. Show it in a two-column "your plan now" and "the longer plan" comparison: price a month, total charged, deliveries. Say the full amount charged today, when it renews and how to cancel, close to the button. One plan, one button. No countdown unless the offer really ends.

**The button.** Buying a second plan at checkout can leave the first one running, so people pay twice. Send subscribers to the brand's own manage-subscription page when it lets them switch. If you cannot see that it does, tell the team to confirm how the old plan ends before the flow goes live.

**Before it goes live,** say what a person must check in Klaviyo. The flow is one straight line, so Flo does not split people by plan: anyone already on the longest plan has to be left out of emails 4 and 5. With both a quarterly and an annual step, build the first step and say the second needs its own flow.

**Did it work?** Judge it on people who moved plan and revenue per customer, against those who did not get the email, and on how many stay past the first renewal. Clicks alone will not tell you.

## Winback (3 emails: day 45, day 52, day 59 after the last order, or the brand's real reorder cycle plus 15 days; one-time buyers who did not reorder; subscribers left out; leaves on order)
1. **Did you run out?** A check-in on their routine: what they lose when they stop, what is new. No offer.
2. **What you've missed.** Reviews, new products, bestsellers. No offer.
3. **Come back.** The brand's real winback offer if it has one, and a way to hear less.
