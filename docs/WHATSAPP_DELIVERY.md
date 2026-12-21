# Delivering the briefing on WhatsApp

Written 18 December 2026. This is the reasoning behind
`.github/workflows/deliver-whatsapp.yml`, which delivers the same PDF to
WhatsApp alongside the existing Telegram channel. Telegram is unchanged.

## Owner-only is the recommended way to start

Sending to **your number alone** and forwarding by hand is both simpler and
cheaper, and the workflow supports it with no code change: set
`WHATSAPP_OWNER_PHONE` and leave `WHATSAPP_RECIPIENTS` unset.

It also unlocks a much lighter setup. Meta's free **test business number**,
created automatically when you add the WhatsApp product, can send to up to
**five verified recipient numbers at no charge and with no payment method on
file**. For a list of one that is the whole requirement — no business
verification to wait on, nothing to bill.

The catch is that a test number is one-way: your recipients cannot message it.
So the 24-hour window can never open, the free-form path is dead, and the
template is not a fallback but the only route. Set the
`WHATSAPP_TEMPLATE_ONLY` variable to `true` and the workflow skips the
free-form attempt rather than making a request that is certain to be refused
every morning.

A note on **usernames**: WhatsApp has begun rolling usernames out, but the
Business Platform addresses **phone numbers only**. There is no way to send to
a username, yours included. E.164 is the only identifier here.

Forwarding works normally — a document received from a business number
forwards like any other, so manual distribution costs you nothing but the
taps.

## The short version

| Question | Answer |
|---|---|
| Can it be done? | Yes, for a small fixed list, with one real constraint — see "the 24-hour window" |
| Which route? | Meta's WhatsApp Cloud API, called directly with `curl` |
| Existing GitHub integration to reuse? | None worth using. All the credible projects are libraries or self-hosted gateways, not Actions |
| Extra Claude tokens per run? | None. Delivery is `curl` and the standard library; no model is invoked |
| Extra money per run? | **Zero** for owner-only on a test number. Roughly **US$0.02–0.03 per edition** for five recipients on a real number using templates — see "cost" |
| Biggest risk | Meta Business verification is a one-off hurdle, and a hand-made access token expires in 24 hours |

## Why WhatsApp is not simply "Telegram with a different token"

This is the crux, and everything else in the design follows from it.

A Telegram bot may message anyone who has ever pressed *start*, forever. The
WhatsApp Business Platform does not work that way. A free-form message — which
is what a PDF with a caption is — may only be sent **inside 24 hours of the
recipient's last message to your business number**. Outside that window Meta
rejects it with error `131047` ("re-engagement message"), and the only way
through is a **message template** approved in advance.

The briefing fires at about 07:17 GMT+7, to people who were most likely asleep
and have not messaged the bot. So the window will usually be **shut**, and a
naive implementation would work perfectly in testing — because you had just
messaged the number yourself — and then fail silently every morning after.

The workflow therefore does both:

1. Try the free-form document first. When it works it is the better message,
   and it is cheaper.
2. If Meta returns `131047` or `131026`, resend the same uploaded file as an
   approved **utility template with a document header**.

Without a template configured, the workflow still runs, warns loudly, and
delivers only to whoever happens to have an open window. That degradation is
stated in the run summary rather than left to be discovered.

## The three routes, compared

| | **Meta Cloud API** (chosen) | **BSP: Twilio / Vonage / 360dialog** | **Unofficial: whatsapp-web.js, Baileys** |
|---|---|---|---|
| What it is | Meta's own hosted API | A reseller wrapping the same API | A reverse-engineered WhatsApp Web client |
| Account needed | Meta Business account, verified | Provider account; they handle some verification | Any ordinary WhatsApp account |
| Terms of service | Sanctioned | Sanctioned | **Against WhatsApp's terms** |
| Ban risk | None beyond ordinary policy | None beyond ordinary policy | **Real. The number can be banned without appeal** |
| Fits GitHub Actions? | Yes — stateless HTTPS calls | Yes — stateless HTTPS calls | **Poorly.** Needs a long-lived logged-in session and a persisted auth store; a 10-minute job that logs in fresh each morning is exactly the pattern that triggers bans |
| 24-hour window applies? | Yes | Yes | No — this is its only real advantage |
| Cost | Meta's per-message fee only | Meta's fee **plus** the provider's markup and often a monthly minimum | Free |
| Maintenance | Stable, versioned API | Stable | Breaks whenever WhatsApp changes its web client; `Baileys` carries **no licence at all**, which is a problem of its own for a public repo |

### On the unofficial route, since you asked to see it

`whatsapp-web.js` (≈23k stars, actively maintained) and `Baileys` (≈12k stars,
actively maintained) genuinely work and genuinely sidestep the window problem.
I am not recommending them here, for three reasons that are about this
particular system rather than about purity:

1. **The architecture fights them.** They need a persistent authenticated
   session. GitHub Actions gives you a fresh container for ten minutes. You
   would be committing an encrypted session store to the repo, or standing up a
   small always-on server — which is a bigger change than the delivery itself.
2. **The failure mode is losing your number.** Not a bounced message: the
   WhatsApp account. For a briefing whose whole point is arriving every
   weekday, a channel that can disappear permanently and without appeal is
   worse than one that costs two cents.
3. **It is a public repository.** Committing session credentials for an
   unofficial client, under a repo with no licence on the upstream library, is
   not a thing to do in public.

If you ever want it anyway, the sane shape is a small self-hosted gateway
(`wwebjs-api` or `Evolution API`) on a cheap VPS, with this workflow POSTing
the PDF to it — and a spare number, never your personal one.

## Existing GitHub integrations: what is actually out there

I searched GitHub for Actions and libraries. The honest answer is that **there
is no maintained, reusable GitHub Action for sending a WhatsApp document.**

| What I found | Verdict |
|---|---|
| `ishween/whatsapp-push-notify-action` (41 stars, last pushed **2020**) | Abandoned, predates the Cloud API, text only |
| Marketplace search for "whatsapp action" | Dominated by unrelated Termux spam-script repos |
| Vonage's "GitHub Actions with the Messages API" tutorial | A tutorial for building your own action, not a package; Vonage-specific |
| `wwebjs/whatsapp-web.js`, `WhiskeySockets/Baileys` | Real and maintained, but unofficial clients — see above |
| Language SDKs (`netflie/whatsapp-cloud-api` for PHP, various Python wrappers) | Fine libraries, but all the Python ones I found have ≤1 star; adding a dependency to save three `curl` calls is a bad trade |
| Pipedream / Zapier connectors | No-code hosted workflows, not Actions; adds a third-party service holding the PDF |

So the workflow calls Meta's two endpoints directly. That is about sixty lines
of `curl` and it depends on nothing that can be abandoned.

## Cost per edition

Meta moved to **per-message** pricing on 1 July 2025, and changed the free
allowances again on **1 October 2026**. As of now:

| Message type | Billing |
|---|---|
| Service (free-form, inside the window) | **1,000 free per business number per month**, then billed at the utility rate |
| Utility template | Billed from the first message, **including** inside the 24-hour window — this changed on 1 October 2026 |
| Utility rate, United States | ≈ **US$0.0034** per message |
| Utility rate, range across markets | ≈ $0.0008 (Colombia) to $0.055 (Germany) |

For this briefing — about 22 editions a month, five recipients:

- **Window open (service messages):** ~110 messages a month, comfortably inside
  the 1,000 free allowance. **Zero.**
- **Window shut (template every time):** 110 × ~$0.0034 ≈ **$0.37 a month** at
  US rates; under $1 even at the higher end of the range. Rates are set by the
  **recipient's** country code, so a GMT+7 list is billed at those countries'
  rates, not at yours.

Either way the figure is negligible against the Claude tokens the report
itself costs, which do not change.

**Uncertainty:** these rates come from secondary sources (vendor blogs), not
Meta's own rate card, and they disagree on details. Check
`developers.facebook.com` pricing before relying on a number. The direction —
"cents per month, not dollars" — is safe; the exact figure is not.

## What changes in this repository, and what does not

Unchanged: the skill, the PDF build, the verification, the commit to
`editions/`, the firing times, and `deliver.yml`. `briefing.yml` gains one
step and nothing else. The Telegram
channel keeps the subscriber list, `/start`, `/stop`, the recall bot, the
entitlement logic and the Stripe paywall. **None of that is ported.**

Added:

| File | Purpose |
|---|---|
| `.github/workflows/deliver-whatsapp.yml` | The delivery itself, in its own concurrency group. Picks the edition with the same `pick_edition.py`, uploads the PDF once, reuses the media id for every recipient |
| `scripts/whatsapp_recipients.py` | Parses and validates the recipient list from a secret; masks numbers for the public log |
| `scripts/test_whatsapp_recipients.py` | Its tests |
| `scripts/test_whatsapp_delivery.sh` | Extracts the send step from the workflow and runs it against a stand-in for Meta, so the template fallback is tested without waiting for a real shut window. Both are in `scripts/test_all.sh`'s `--channels` group, which runs every morning but cannot withhold the briefing |
| A `Deliver to WhatsApp` step in `briefing.yml` | Dispatches the above, after the Telegram step. A `GITHUB_TOKEN` push fires no `push` trigger in another workflow, so the channel has to be invoked explicitly — the same reason `deliver.yml` is dispatched rather than triggered. The step is `continue-on-error`: once the briefing has reached Telegram the run has succeeded, and a WhatsApp fault must not make it look otherwise |

Two deliberate differences from the Telegram workflow:

- **An unconfigured channel skips quietly.** No token means a notice and a
  clean exit, not a red run. Telegram is the channel that works today, and a
  briefing that was delivered should not look broken.
- **An unparseable recipient list is fatal.** Telegram degrades to owner-only
  when its remote list is unreachable, which is right, because the list lives
  elsewhere and the owner's id is known-good. Here the list *is* the
  configuration, and guessing at a subset of somebody's phone numbers is not a
  safe degradation.

### Recipient privacy

Phone numbers are more sensitive than Telegram chat ids and this repository is
public. Nothing prints a whole number: the module masks to the last three
digits, as `subscribers.py` does for chat ids, and scrubs Meta's error bodies —
which echo the recipient's `wa_id` in full — before they reach the log.

The list is held in a secret rather than in the Worker's KV because at five
recipients the secret *is* the store: there is no enrolment to serve and no
entitlement to compute. If the WhatsApp list ever needs to grow or self-serve,
move it to the Worker and reuse `subscribers.py`'s shape.

## Setting it up — what only you can do

Click-by-click instructions, for someone who has not used Meta's developer
tools before, are in [`WHATSAPP_SETUP.md`](WHATSAPP_SETUP.md). What follows is
the summary.

1. **Meta Business** — create or use a Business account at
   `business.facebook.com` and complete business verification. This is the
   slow step; allow days, not minutes.
2. **WhatsApp Business app** — in `developers.facebook.com`, add the WhatsApp
   product. You get a free test number immediately, which is enough to try the
   whole flow before verification completes.
3. **A permanent token** — the token shown in the dashboard expires in **24
   hours**. Create a *System User* in Business Settings, give it the
   `whatsapp_business_messaging` permission, and generate a non-expiring token.
   A hand-copied temporary token is the single most common reason this works
   on Thursday and fails on Friday.
4. **Repository secrets:**

   | Secret | Value |
   |---|---|
   | `WHATSAPP_TOKEN` | The system user token |
   | `WHATSAPP_PHONE_NUMBER_ID` | The *phone number ID* from the dashboard, not the phone number |
   | `WHATSAPP_OWNER_PHONE` | Your number, E.164 (`+447700900123`). Sent first; its failure stops the run |
   | `WHATSAPP_RECIPIENTS` | The others, comma- or newline-separated. May be empty |

   For owner-only, set `WHATSAPP_OWNER_PHONE` and leave `WHATSAPP_RECIPIENTS`
   unset. With neither set the workflow stops with a clear error rather than
   delivering to nobody quietly.

   Optional repository **variables** (not secrets):

   | Variable | Effect |
   |---|---|
   | `WHATSAPP_TEMPLATE_NAME` | The approved template. Without it, only recipients inside the 24-hour window are reachable |
   | `WHATSAPP_TEMPLATE_LANG` | Template language, default `en` |
   | `WHATSAPP_TEMPLATE_ONLY` | `true` skips the free-form attempt. Set this on a test number, where the window can never open |
   | `WHATSAPP_API_VERSION` | Graph API version, default `v23.0` |

5. **Each recipient messages the bot once.** WhatsApp requires opt-in, and the
   number must have messaged your business number at least once before you can
   reach it at all.
6. **Submit the template.** Create a **utility** template with a **document
   header** and a body containing **exactly one variable**, which receives the
   edition date:

   > **Header:** document
   > **Body:** `Your Daily Economic Briefing for {{1}} is attached.`

   Approval usually takes minutes to a few hours. Set
   `WHATSAPP_TEMPLATE_NAME` to its name once approved. Creating the template
   requires a sample document uploaded through the Resumable Upload API, whose
   `header_handle` is **not** interchangeable with the media id used at send
   time — a known point of confusion.

7. **Dry run.** Run the workflow by hand from the Actions tab with
   `dry_run` ticked: it resolves the list and checks the file, and sends
   nothing. Then run it for real with a specific `file`.

## Things I could not verify from here

Flagging these rather than presenting them as settled:

- **Graph API version.** The workflow defaults to `v23.0` and reads
  `vars.WHATSAPP_API_VERSION` so it can be moved without a code change. I could
  not confirm the current version from the documentation I could reach; check
  it before the first run.
- **Error code `131026`.** Sources disagree on whether a shut window returns
  `131047`, `131026`, or either depending on the recipient. The workflow treats
  both as "retry with the template", which is harmless if one of them never
  appears.
- **Asynchronous failures.** Meta can accept a message with HTTP 200 and then
  fail it in a delivery-status webhook. This workflow reports what the
  synchronous call said. A message counted as "sent" here could still fail
  afterwards; catching that would mean subscribing to status webhooks in the
  Worker, which is not built.
- **Test number longevity.** Meta's own get-started guide documents the free
  test number and its five-recipient allowance, but says nothing about how long
  a test number survives or whether it is guaranteed. Third-party guidance that
  it cannot receive messages is consistent but secondary. If the test number is
  ever withdrawn, the move to a real number is a token and a phone number id,
  not a rewrite.
- **No live test.** `scripts/test_whatsapp_delivery.sh` verifies the loop, the
  template fallback, the owner abort, the diagnostics and that no whole phone
  number reaches a log — all against a stand-in for Meta that returns the
  documented refusal shapes. **Nothing has been sent to a real WhatsApp
  number**, and no token was ever held here. The first real run is the first
  real test; do it by hand from the Actions tab, not by waiting for 07:17.

## Sources

- [Send messages (Cloud API)](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages)
- [Document messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/document-messages)
- [Media templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-media/)
- [Template components](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components)
- [Media API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/media/media-api)
- [WhatsApp error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)
- [Vonage: WhatsApp template management](https://developer.vonage.com/messages/guides/whatsapp-template-management) — on `header_handle` versus media id
- [360dialog error reference](https://docs.360dialog.com/partner/support-and-updates/help-and-troubleshooting/error-messages) — on `131047` / `131026`
- Pricing (secondary, treat as indicative): [Blueticks](https://blueticks.co/blog/whatsapp-business-pricing-change-2026-per-message), [Kanal](https://getkanal.com/blog/whatsapp-business-pricing-guide), [ReflektLab](https://reflektlab.ai/blog/whatsapp-business-api-pricing/)
- [whatsapp-web.js](https://github.com/wwebjs/whatsapp-web.js), [Baileys](https://github.com/WhiskeySockets/Baileys), [wwebjs-api](https://github.com/avoylenko/wwebjs-api)
- [Vonage: building GitHub Actions with the Messages API](https://developer.vonage.com/en/blog/building-github-actions-with-the-vonage-messages-api)
