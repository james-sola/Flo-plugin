# Flo AI for Claude Code

The e-commerce email designer for Claude. Type your brand's website and Claude designs on-brand emails and whole flows with your real photos, checked on desktop and phone, ready for Klaviyo.

## Install

In Claude Code (the Code tab in the Claude desktop app, or your terminal), paste:

```
/plugin install flo --marketplace james-sola/flo-plugin
```

Then ask for your first flow:

```
/flo:flow welcome flow for yourbrand.com
```

Sign in to Flo when Claude asks. Your board opens with each email as it's made.

### Codex and the ChatGPT desktop app

```
codex plugin marketplace add james-sola/flo-plugin
codex plugin add flo@flo
```

Or install Flo from Plugins in the ChatGPT desktop app. Then ask in plain words, for example "build a welcome flow for yourbrand.com".

## Pricing

£1 for your first 5 emails, then £99 a month for 15. Everything runs through Flo: no other accounts or keys. Start at [tryfloai.com](https://tryfloai.com).

## Commands

- `/flo:setup-brand yourbrand.com`: read the site and set up the brand kit
- `/flo:flow welcome flow for yourbrand.com`: design a whole flow
- `/flo:month yourbrand.com`: plan and design a month of campaigns
- `/flo:canvas`: put the emails on a Claude canvas you can share
- `/flo:export`: save the emails to Flo and send them to Klaviyo
