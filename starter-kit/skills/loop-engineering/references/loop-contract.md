# Loop contract

Copy this into `.loop/contract.md` and fill it in before the first pass.

## Goal

One or two sentences. What is different when this is done?

## Acceptance checks

Runnable commands only, each with a clear pass or fail.

1. `command here`: what a pass looks like
2. `command here`: what a pass looks like

## Limits

- Max passes: 5
- Stop early if the same failure appears on two passes in a row.

## Out of scope

Files, systems or behaviours this loop must not touch.

## Exit

Finish with exactly one of these tags, on its own last line:

- `<exit_status>COMPLETE</exit_status>`: every acceptance check passed in the latest pass
- `<exit_status>STOPPED</exit_status>`: a limit was hit; the work is not done
