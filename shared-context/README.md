# STARK_TOWER Shared Context

This directory stores cross-agent state that Heimdall, Jarvis, Banner, and Pepper
may all read or update.

## Files

- `tech-radar.json`
  Weekly or rolling radar items that deserve review.
- `paper-topic-subscriptions.json`
  User-requested paper watches. Heimdall should check these during custom paper digests.

## Rules

- Heimdall may append or refresh high-signal radar items.
- Jarvis or Heimdall may add, edit, pause, or delete topic subscriptions when the user asks.
- Pepper may read these files but should not silently change them.
