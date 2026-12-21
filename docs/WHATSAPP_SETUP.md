# Turning on WhatsApp delivery — step by step

For someone who has never used Meta's developer tools. Everything here is done
in a browser: no terminal, no installs, nothing on your computer. You need your
phone with WhatsApp on it to receive a confirmation code, and about 45 minutes.

`docs/WHATSAPP_DELIVERY.md` explains *why* it is built this way. This file is
only the clicking.

## The five things you are collecting

Four of them go into GitHub at the end. It helps to know what they are before
you go looking for them, because Meta's dashboard shows several similar-looking
numbers and it is easy to copy the wrong one.

| Thing | Looks like | Common mistake |
|---|---|---|
| **Phone number ID** | a long number, e.g. `109somethinglong` | Copying the **phone number** instead. These are different. The ID is Meta's internal name for the sender |
| **Access token** | a very long string starting `EAA…` | Using the temporary one on the setup page. It dies in 24 hours |
| **Your own number** | `+447700900123` | Writing it with spaces or without the country code |
| **Template name** | e.g. `daily_briefing` | Using the display title instead of the name. They can differ |
| **WhatsApp Business Account ID** | a long number | Not needed by this workflow, but you will see it. Ignore it |

Keep them in a scratch note as you go. **Nothing should be pasted into this
chat** — the token is a password for your WhatsApp account.

---

## Part 1 — Create the app and get a test number

1. Go to **<https://developers.facebook.com>** and log in with your normal
   Facebook account. You do not need a Facebook Page or any adverts.
2. Top right → **My Apps** → **Create App**.
3. It asks what you want to build. Choose the **WhatsApp** use case. Give the
   app any name (`daily-econ-briefing` is fine) and a contact email.
4. It will ask for a **Business portfolio**. If you have none, let it create
   one. This is just a container; it does not make you a company.
5. When the app is created, find **WhatsApp** in the left sidebar and click
   **API Setup** (sometimes shown as *Start using the API*).

You are now on the page you will come back to repeatedly. Meta has already
created, free and automatically:

- a **test phone number** that sends on your behalf,
- a WhatsApp Business Account to hold it.

The test number costs nothing, needs no payment method, and needs no business
verification. For sending to yourself it is all you need.

**On this page, copy the "Phone number ID"** into your note. It sits under the
*From* number. Again: the ID, not the number.

---

## Part 2 — Add your own number as a recipient

A test number may only send to numbers you have explicitly verified, up to
five. Yours must be one of them.

1. Still on **API Setup**, find the **To** field and click **Manage phone
   number list** (wording varies — *Add recipient* is the same thing).
2. Enter your own number in full international form: `+44...`, `+84...`.
3. WhatsApp sends a code **to your phone, inside WhatsApp itself** — not by
   SMS. Enter it.
4. Optionally press **Send message** on that page. You should receive a
   `hello_world` message within seconds. If it arrives, the plumbing works.

If nothing arrives, stop here and fix it. Nothing later will work either.

---

## Part 3 — Get a token that does not expire

The token shown on the API Setup page expires in **24 hours**. It is for
clicking about with, not for a workflow that runs every weekday. This part
exists solely to avoid a Friday morning where everything silently stops.

1. Go to **<https://business.facebook.com/settings>** — this is *Business
   Settings*, a different site from the developer dashboard. Make sure the
   business portfolio selected is the one your app is in.
2. Left sidebar → **Users** → **System users** → **Add**.
3. Name it anything (`briefing-sender`). Role: **Admin**.
4. With it selected, click **Add assets**. Assign **both**:
   - under **Apps**, your app, with **Full control**;
   - under **WhatsApp accounts**, the WhatsApp Business Account, with **Full
     control**.

   Missing the second is the most common reason a token looks valid and is
   refused at send time.
5. Click **Generate new token**. Choose your app. Set expiry to **Never**.
6. Tick these permissions:
   - `whatsapp_business_messaging`
   - `whatsapp_business_management`

   Several guides also tick `business_management`; it is not needed to send,
   and Meta's own older documentation lists only the first. Ticking all three
   does no harm.
7. **Copy the token now.** It is shown once and never again. If you lose it,
   generate another.

"Never expires" means no expiry date. Meta can still revoke it — if sending
breaks months from now with an authorisation error, this is the first thing to
re-check.

---

## Part 4 — Create the message template

### Why this part is not optional

WhatsApp does not let a business message you whenever it likes. A normal
message — a PDF with a caption — only reaches you **within 24 hours of your
last message to that number**. The briefing goes out at about 07:17 GMT+7,
when you are asleep and have not messaged it, so that window is shut.

A **template** is a message approved in advance, which may be sent at any time.
On a test number it is the *only* route, because a test number cannot receive
your replies at all, so the 24-hour window can never open.

### Creating it

1. Go to **WhatsApp Manager** → **Manage templates**, or straight to
   **<https://business.facebook.com/wa/manage/message-templates>**. Check the
   WhatsApp Business Account selected at the top is yours.
2. **Create template**.
3. **Category: Utility.** This matters. *Marketing* costs roughly seven times
   more per message and is held to stricter rules; a document you asked for is
   a utility message.
4. **Name:** `daily_briefing`. Lower case, underscores, no spaces. Write it in
   your note exactly.
5. **Language:** English. If you pick anything else, you must set the
   `WHATSAPP_TEMPLATE_LANG` variable in Part 5 to match its code.
6. **Header:** choose **Media**, then **Document**. It will ask for a **sample
   file** — upload any PDF, for instance one from the `editions/` folder in
   this repository. The sample is only for the reviewer; each day's real PDF is
   attached at send time.
7. **Body**, exactly one variable:

   ```
   Your Daily Economic Briefing for {{1}} is attached.
   ```

   You will be asked for a sample value for `{{1}}`: put `2026-12-18`.

   **The count must be exactly one.** The workflow sends one value, the
   edition date. Two variables, or none, and every send fails with a `132xxx`
   error.

8. Leave the footer and buttons empty. **Submit.**

Approval usually takes minutes, occasionally hours. Wait for **Approved** —
*In review* will not send.

---

## Part 5 — Put the values into GitHub

GitHub keeps two kinds of setting, and the difference matters:

- **Secrets** are write-only. Nobody, including you, can read one back — you
  can only overwrite it. Tokens and phone numbers go here.
- **Variables** are plain text and visible to anyone who can see the
  repository. Template names and version numbers go here.

This repository is **public**, so never put a phone number or token in a
variable.

Go to the repository → **Settings** → **Secrets and variables** → **Actions**.
You will see two tabs.

### Secrets tab → New repository secret, four times

| Name | Value |
|---|---|
| `WHATSAPP_TOKEN` | The `EAA…` token from Part 3 |
| `WHATSAPP_PHONE_NUMBER_ID` | The phone number **ID** from Part 1 |
| `WHATSAPP_OWNER_PHONE` | Your number, e.g. `+447700900123` |
| `WHATSAPP_RECIPIENTS` | **Leave this one out entirely.** Owner-only is the point |

### Variables tab → New repository variable, twice

| Name | Value | Why |
|---|---|---|
| `WHATSAPP_TEMPLATE_NAME` | `daily_briefing` | Without it, nothing can be sent outside the 24-hour window |
| `WHATSAPP_TEMPLATE_ONLY` | `true` | Skips the normal-message attempt, which on a test number can never succeed |

Two more variables exist and are best left alone unless something breaks:
`WHATSAPP_TEMPLATE_LANG` (default `en`) and `WHATSAPP_API_VERSION` (default
`v23.0`).

---

## Part 6 — Test it before the schedule does

Do **not** let the 07:17 run be the first attempt.

1. Repository → **Actions** tab → **Deliver briefing to WhatsApp** in the left
   list → **Run workflow**.
2. Tick **dry_run**. Leave *file* blank. Run it.

   This resolves your recipient list and checks the PDF. It uploads nothing and
   sends nothing. It should finish green in under a minute, and the run summary
   should say it would send to **1 recipient**. If it says *not configured*, a
   secret name is misspelled.

3. Run it again with **dry_run unticked**. Leave *file* blank to take the
   newest edition.

The PDF should arrive on your phone within a few seconds. Open the run's
summary and you should see a table with one row, `…123 | owner | template |
sent`, where the digits are the last three of your number.

From then on it is automatic: each weekday `briefing.yml` builds the edition,
delivers it to Telegram, and then dispatches this workflow. You forward the PDF
to whoever should have it.

---

## When something goes wrong

The run summary names an error code. These are the ones you are likely to meet.

| Code | What it means | What to do |
|---|---|---|
| *"not configured"* notice, green run | `WHATSAPP_TOKEN` or `WHATSAPP_PHONE_NUMBER_ID` is missing | Check spelling. They are case-sensitive and must be **secrets**, not variables |
| `131047`, `131026` | The 24-hour window is shut | Expected on a test number. Set `WHATSAPP_TEMPLATE_ONLY=true` and check the template is **Approved** |
| `131030` | Recipient not on the allowed list | Redo Part 2 for that number |
| `132000` | Wrong number of variables | The body must have exactly one `{{1}}` |
| `132001` | Template not found | The **name** does not match `WHATSAPP_TEMPLATE_NAME`, or the language code differs |
| `132015`, template *Paused*/*Rejected* | Meta rejected or paused it | Read the reason in WhatsApp Manager and resubmit |
| `190`, `401`, *invalid OAuth token* | Expired or revoked token | You used the temporary one. Redo Part 3 |
| `470`, `131031` | Account restricted | Check for a policy notice in WhatsApp Manager |
| Owner failure stops the run | By design | The owner's send issues the upload every later send reuses, so its failure means the setup is wrong, not that one recipient is stale |

A failure here never affects Telegram. That delivery has already happened by
the time this workflow starts, and its dispatch step is marked
`continue-on-error` precisely so a WhatsApp problem cannot make a delivered
briefing look failed.

## Things this guide is not certain about

Stated plainly rather than glossed over:

- **Menu wording moves.** Meta renames these screens often, and the labels
  above are drawn from current documentation and third-party guides rather
  than from me clicking through it. Expect the words to differ slightly; the
  shape of the flow — app, test number, recipient, system user, template — is
  stable.
- **The permission list.** Sources disagree on whether `business_management` is
  needed alongside the two WhatsApp permissions. Ticking it is harmless.
- **How long test numbers last.** Meta documents the free test number and its
  five-recipient allowance but says nothing about longevity. If yours is ever
  withdrawn, moving to a real number is a new token and a new phone number ID,
  nothing more.
- **Whether a test number can send a document-header template.** Test numbers
  can send templates and the Media API works for them, but I have not seen
  this specific combination confirmed in Meta's documentation. Part 6 is where
  you would find out; if it fails, the error code table above says what to do.
- **Nothing here has been run against a live account.** No token was ever held
  in the session that wrote this.

## Sources

- [Cloud API: get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started)
- [Authorization tokens for the WhatsApp Business Platform](https://developers.facebook.com/blog/post/2022/12/05/auth-tokens/)
- [Media templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-media/)
- [Template components](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components)
- [WhatsApp error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)
- [About the platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform) — test-number allowances
- System user steps, secondary and consistent with each other:
  [WooCommerce](https://woocommerce.com/document/how-to-generate-and-connect-a-meta-system-user-access-token-for-whatsapp-cloud-api/),
  [oncloudapi](https://oncloudapi.com/blogs/how-to-create-a-permanent-whatsapp-business-api-access-token-for-production)
- [GitHub: secrets and variables for Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions)
