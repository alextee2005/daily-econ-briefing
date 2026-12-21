#!/usr/bin/env bash
#
# Exercise the send loop in deliver-whatsapp.yml. Run: bash scripts/test_whatsapp_delivery.sh
#
# The logic worth testing is not in a module. It is in the workflow's shell: try
# a free-form document, and if Meta refuses it because the 24-hour window is
# shut, resend the same upload as a template. That branch cannot be tested by
# running the workflow, because in testing the window is always open — you have
# just messaged the number — so the fallback never fires and the morning run is
# the first thing that ever takes it.
#
# So the step's script is extracted from the YAML verbatim, never copied, and
# run against a stand-in for Meta that returns the real refusal shapes. Copying
# it would let the test and the thing it tests drift, which is the failure this
# file exists to prevent.
#
# Three properties are pinned:
#
#   1. a shut window is retried as a template, and counts as delivered;
#   2. the owner's failure stops the run before the rest of the list, and says
#      which cause it was — a shut window and a bad token both end up here, and
#      sending someone to re-check a token that was never the problem costs a
#      morning;
#   3. no whole phone number reaches the log or the run summary. Meta echoes the
#      recipient's wa_id in both success and error bodies, this repository is
#      public, and so is every Actions log it produces.
set -uo pipefail

cd "$(dirname "$0")/.."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/bin"

failures=0
check() {  # check <label> <condition-exit-code> [detail]
  if [ "$2" = "0" ]; then printf 'PASS  %s\n' "$1"
  else failures=$((failures + 1)); printf 'FAIL  %s%s\n' "$1" "${3:+ — $3}"; fi
}

# Named, rather than left to surface as a bare traceback. When PyYAML was
# missing from requirements.txt this suite failed inside the briefing's gate
# with "No module named 'yaml'" and four words of context, and no edition was
# produced for three days. The dependency is the first thing to check.
if ! python3 -c 'import yaml' 2>/dev/null; then
  echo "FAIL  PyYAML is not installed, so the workflow cannot be read."
  echo "      It is a pipeline dependency: pip install -r requirements.txt"
  exit 1
fi

python3 - "$WORK" <<'PY'
import sys, yaml
work = sys.argv[1]
steps = yaml.safe_load(open('.github/workflows/deliver-whatsapp.yml'))['jobs']['send']['steps']
script = next(s['run'] for s in steps if s.get('name') == 'Send to every recipient')
open(f'{work}/send.sh', 'w').write(script)
PY
[ -s "$WORK/send.sh" ] || { echo "FAIL  could not extract the send step from the workflow"; exit 1; }

# A stand-in for the Graph API. It reads the payload curl was given, so it can
# tell the free-form attempt from the template retry, and answers per recipient:
#   …123  window shut; the template rescues it
#   …567  window open; free-form succeeds first time
#   …999  a template fault, which is NOT a window problem and must not be retried
cat > "$WORK/bin/curl" <<'STUB'
#!/usr/bin/env python3
import json, sys
args = sys.argv[1:]
out = args[args.index('-o') + 1]
payload = json.loads(args[args.index('-d') + 1])
to, is_tpl = payload['to'], payload.get('type') == 'template'
# wa_id is the recipient's number in full. Meta really does return it, in
# success and failure alike; the masking exists because of this.
sent = {"messaging_product": "whatsapp", "contacts": [{"wa_id": to}],
        "messages": [{"id": "wamid.X"}]}
if to.endswith('123'):
    body = sent if is_tpl else {"error": {
        "code": 131047, "message": f"Re-engagement message to {to}",
        "error_data": {"details": f"24 hours have passed since {to} replied"}}}
elif to.endswith('567'):
    body = sent
else:
    body = {"error": {"code": 132001, "message": "Template name does not exist",
                      "error_data": {"details": "template not approved"}}}
json.dump(body, open(out, 'w'))
sys.stdout.write("200")
STUB
chmod +x "$WORK/bin/curl"

# Not `ls | tail -1`: this repository mixes two filename conventions and a byte
# sort returns the 2026-09-07 edition, which is the bug pick_edition.py exists
# to fix. Any real file will do here, so take the one the picker chooses.
PDF="$(python3 scripts/pick_edition.py | sed -n 's/^pdf=//p')"
[ -f "$PDF" ] || { echo "FAIL  no edition to use as a fixture"; exit 1; }

run_send() {  # run_send <recipients-file> <template-name> <log> <summary> [template-only]
  PATH="$WORK/bin:$PATH" \
  TOKEN=stub PHONE_ID=0 API_VERSION=vTEST MEDIA_ID=stub-media \
  PDF="$PDF" EDITION_DATE=2026-12-18 WHY="the test's fixture" \
  TEMPLATE_NAME="$2" TEMPLATE_LANG=en TEMPLATE_ONLY="${5:-}" \
  GITHUB_STEP_SUMMARY="$4" \
  bash "$WORK/send.sh" > "$3" 2>&1
  echo $?
}

# --- 1. the fallback, and the normal mixed case ----------------------------
printf '447700900123 owner\n84901234567 recipient\n447700900999 recipient\n' \
  > /tmp/recipients.txt
rc=$(run_send /tmp/recipients.txt daily_briefing "$WORK/1.log" "$WORK/1.md")
check "a mixed list does not abort when a non-owner fails" "$([ "$rc" = 0 ] && echo 0 || echo 1)" "exit $rc"
grep -q 'outside the 24-hour window (131047), using the template' "$WORK/1.log"
check "a shut window is detected and retried as a template" $?
grep -q '| `…123` | owner | template | sent |' "$WORK/1.md"
check "the retried recipient is recorded as delivered, by template" $?
grep -q '| `…567` | recipient | free-form | sent |' "$WORK/1.md"
check "an open window is delivered free-form, without a template" $?
grep -q '2 of 3 delivered' "$WORK/1.md"
check "the count distinguishes delivered from attempted" $?
grep -q 'code 132001' "$WORK/1.md"
check "a template fault is reported with its code, not retried" $?
# One upload is the point of the media id; a retry must not add a second.
[ "$(grep -c 'using the template' "$WORK/1.log")" = 1 ]
check "the retry reuses the same upload" $?

# --- 2. the owner's failure stops the run, with the right cause ------------
printf '447700900999 owner\n84901234567 recipient\n' > /tmp/recipients.txt
rc=$(run_send /tmp/recipients.txt daily_briefing "$WORK/2.log" "$WORK/2.md")
check "a non-window owner failure stops the run" "$([ "$rc" = 1 ] && echo 0 || echo 1)" "exit $rc"
grep -q 'Check WHATSAPP_TOKEN' "$WORK/2.log"
check "...and names the token and phone number id as the cause" $?
grep -q '…567' "$WORK/2.log"
check "...before working through the rest of the list" "$([ $? = 1 ] && echo 0 || echo 1)"

printf '447700900123 owner\n' > /tmp/recipients.txt
rc=$(run_send /tmp/recipients.txt "" "$WORK/3.log" "$WORK/3.md")
check "with no template, a shut window is a failure" "$([ "$rc" = 1 ] && echo 0 || echo 1)" "exit $rc"
grep -q 'No WHATSAPP_TEMPLATE_NAME' "$WORK/3.log"
check "...warned about up front, not only after the event" $?
grep -q 'outside the 24-hour window and no template' "$WORK/3.log"
check "...and diagnosed as the window, not as a bad token" $?
grep -q 'Check WHATSAPP_TOKEN' "$WORK/3.log"
check "...without also blaming the token" "$([ $? = 1 ] && echo 0 || echo 1)"

# --- 3. template-only, for a number whose window can never open ------------
# The owner-only configuration: one recipient, delivered straight as a
# template. The stub refuses free-form for …123, so if the free-form attempt
# were still being made this would show the 131047 detour.
printf '447700900123 owner\n' > /tmp/recipients.txt
rc=$(run_send /tmp/recipients.txt daily_briefing "$WORK/4.log" "$WORK/4.md" true)
check "template-only delivers to an owner-only list" "$([ "$rc" = 0 ] && echo 0 || echo 1)" "exit $rc"
grep -q 'outside the 24-hour window' "$WORK/4.log"
check "...without the pointless free-form attempt first" "$([ $? = 1 ] && echo 0 || echo 1)"
grep -q '| `…123` | owner | template | sent |' "$WORK/4.md"
check "...and records it as a template send" $?
grep -q '1 of 1 delivered' "$WORK/4.md"
check "...with an accurate count" $?

# Template-only with no template is the one combination that can send nothing
# at all, so it must stop before uploading rather than fail per recipient.
rc=$(run_send /tmp/recipients.txt "" "$WORK/5.log" "$WORK/5.md" true)
check "template-only with no template name is refused up front" "$([ "$rc" = 1 ] && echo 0 || echo 1)" "exit $rc"
grep -q 'leaves no way to send anything at all' "$WORK/5.log"
check "...and says why" $?

# --- 4. nothing leaks ------------------------------------------------------
# Meta's bodies carried 447700900123, 84901234567 and 447700900999 in full,
# inside wa_id and inside the error text. Nothing of the sort may survive.
LEAKED="$(grep -rhoE '447700900123|84901234567|447700900999|7700900123|901234567|7700900999' \
  "$WORK"/*.log "$WORK"/*.md 2>/dev/null | sort -u)"
check "no whole phone number reaches a log or the run summary" \
  "$([ -z "$LEAKED" ] && echo 0 || echo 1)" "${LEAKED:-}"

printf '\n%s failure(s)\n' "$failures"
[ "$failures" = 0 ]
