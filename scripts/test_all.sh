#!/usr/bin/env bash
#
# Every self-test, in one place.
#
# This exists because "run the tests" meant different things in different
# places. briefing.yml listed eight commands, the last of them `node
# worker/test.mjs`; working locally it was easy to run the Python ones, see them
# pass, and never discover that the Worker suite was part of the gate. A change
# to the Worker then failed the morning briefing on tests that had passed on
# every run before it.
#
# So the list lives here and briefing.yml calls this. Local and CI now mean the
# same thing by construction rather than by remembering.
#
#   bash scripts/test_all.sh             # everything, the default
#   bash scripts/test_all.sh --core      # only what gates the briefing
#   bash scripts/test_all.sh --channels  # only the delivery-channel suites
#
# WHY THERE ARE TWO GROUPS
#
# On 18 December 2026 a WhatsApp test failed on the runner — it needed PyYAML,
# which requirements.txt did not list — and because every later step in
# briefing.yml is conditional on the self-test passing, no edition was produced
# for three days. A fault in a delivery channel that is not even configured
# yet stopped the product.
#
# CORE is what must hold before it is worth spending a Claude run: the
# schedule, the output validation, the failure reporting, who receives the
# briefing, and the Worker that answers them. A failure there means the run
# would be wrong, so it must stop the run.
#
# CHANNELS is the WhatsApp delivery path. It is worth testing every morning and
# it is not worth withholding a briefing over, because the report is produced
# and delivered to Telegram whatever it says. briefing.yml runs this group in
# its own step marked continue-on-error.
#
# The split is HERE and not in briefing.yml deliberately. Moving the names into
# the workflow would recreate exactly the drift this file was written to stop:
# two lists, and a local run that quietly means something different from CI.
# The default with no arguments is still everything, so "run the tests" is
# unchanged for a person.
#
# test_gate.py needs the packages in requirements.txt and so does
# test_whatsapp_delivery.sh, which reads the workflow YAML; the rest need only
# the standard library, and the Worker suite needs node. Fails on the first
# failing suite, because a gate that reports everything and then runs anyway is
# not a gate.
set -euo pipefail

cd "$(dirname "$0")/.."

CORE=(
  scripts/test_gate.py
  scripts/test_verify.py
  scripts/test_run_report.py
  scripts/test_subscribers.py
  scripts/test_pick_edition.py
  scripts/test_recall_message.py
  scripts/test_entitlement.py
  # The figure checks are CORE because they are the difference between a
  # briefing and a briefing that needs correcting on page 1. They cannot
  # withhold an edition themselves; this suite only pins that they still
  # catch the edition-92 shape and still pass the edition-91 shape.
  scripts/test_figures.py
  # The Worker answers subscribers in real time and carries its own copy of the
  # wording and the command menus; test_subscribers.py compares the two so they
  # cannot drift. This runs the Worker's own behaviour.
  worker/test.mjs
)

CHANNELS=(
  scripts/test_whatsapp_recipients.py
  # The WhatsApp delivery loop lives in workflow shell rather than in a module,
  # so its suite extracts that step from the YAML and runs it against a stand-in
  # for Meta. See that file's header for why it is not a Python test.
  scripts/test_whatsapp_delivery.sh
)

run_suite() {
  echo "=== $1"
  case "$1" in
    *.py)  python3 "$1" ;;
    *.sh)  bash "$1" ;;
    *.mjs) node "$1" ;;
    *)     echo "Unknown suite type: $1" >&2; return 1 ;;
  esac
}

case "${1:-}" in
  --core)     SUITES=("${CORE[@]}") ;;
  --channels) SUITES=("${CHANNELS[@]}") ;;
  "")         SUITES=("${CORE[@]}" "${CHANNELS[@]}") ;;
  *)
    echo "Usage: $0 [--core|--channels]" >&2
    exit 2
    ;;
esac

# A suite in neither group would never run anywhere, which is the one new way
# this file can now fail quietly — the very failure it was written to prevent,
# reintroduced by its own split. So check that every suite on disk is listed.
# Warned about rather than fatal in the gate: an unlisted test is a bookkeeping
# mistake, and withholding the briefing over one is the overreaction this whole
# change exists to undo.
UNLISTED=""
for found in scripts/test_*.py scripts/test_*.sh; do
  [ -e "$found" ] || continue
  [ "$found" = "scripts/test_all.sh" ] && continue
  case " ${CORE[*]} ${CHANNELS[*]} " in
    *" $found "*) ;;
    *) UNLISTED="${UNLISTED} ${found}" ;;
  esac
done
if [ -n "$UNLISTED" ]; then
  echo "::warning::These suites are in neither CORE nor CHANNELS, so they run" >&2
  echo "::warning::nowhere:${UNLISTED}. Add them to scripts/test_all.sh." >&2
fi

for suite in "${SUITES[@]}"; do
  run_suite "$suite"
done

# Fatal only on a full run, where nothing is waiting on the answer.
if [ -n "$UNLISTED" ] && [ -z "${1:-}" ]; then
  echo "Unlisted suite(s):${UNLISTED}" >&2
  exit 1
fi
