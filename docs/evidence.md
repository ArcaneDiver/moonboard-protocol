# Hardware evidence

This page records what was measured on an official MoonBoard LED controller, how,
and what the measurements cannot tell you. It backs every claim tagged **[M]** in
the [specification](../SPEC.md).

## Setup

| | |
| --- | --- |
| Dates | 8 and 9 September 2026 |
| Controller | One official MoonBoard LED controller, standard 11 × 18 board. Model and firmware version not recorded |
| Client | Linux, BlueZ, Python 3.13, bleak 3.0.2 |
| Writes | Write without response, 20-byte chunks, chunks of a frame sent back to back unless noted |
| Observation | By eye at the wall, plus the link state reported by the client |

## Protocol results

| Question | Result |
| --- | --- |
| Advertised name | `MoonBoard A`, with a capital B |
| First index | 0. Index 0 lights A1, and the strip snakes up and down the columns |
| Is a start or end hold required? | No. Frames with only `P` holds are drawn |
| Redraw | Atomic. No partially drawn frame was seen |
| Connections | A client can connect while a phone is already connected |

## Load results

"Chunks/s" is chunks per frame multiplied by frames per second.

| Chunks per frame | Frames/s | Chunks/s | Duration | Outcome |
| ---: | ---: | ---: | --- | --- |
| Various | unpaced | as fast as possible | A few seconds | Link lost |
| 3 | 1 to 6 | 3 to 18 | 8 s each | Link held |
| 3 | 4 and 8, alternating | 12 and 24 | 6 s each | Link held, with occasional stalls and skipped frames. Which of the two rates caused them was not recorded |
| 3 | 6 | 18 | 12 s | No stalls |
| 3 | 6 | 18 | 60 s | Link held |
| 6 | 3 | 18 | About 17 s | Link lost |
| 8 | 6 | 48 | Under 12 s | Link lost |

Two follow-up questions were tested:

- **Does a pause between chunks help?** Not measurably. The chunks of larger
  frames were spread over 60% of the frame period and the limit did not move.
- **Does write completion show a backlog?** No. A probe that timed one confirmed
  write after a burst reported no backlog at 8 frames per second, yet the wall
  skipped frames in the next test, which alternated 4 and 8.

## Recovery

After losing the link through overload, or after the client process was killed
with the connection open, the controller refused all new connections, including
those from the official app. Removing its power restored it.

## Limits of this evidence

- **One unit.** Nothing here shows how much controllers vary.
- **Summaries only.** The conclusions were written down but the raw logs were not
  kept, so the table cannot be re-analysed.
- **The MTU was not measured.** The client printed 23, but bleak returns 23 on
  Linux as a default when the value has not been read from BlueZ. What the tests do
  show is that 20-byte chunks work. With BlueZ 5.62 or later, bleak reports the real
  value as `max_write_without_response_size` on the characteristic.
- **Only 20-byte chunks were tested.** The load results say nothing about frames sent
  in fewer, larger writes.
- **`l##` was used, not studied.** The test tools relied on it to blank the wall
  between phases. It was not recorded as a result of its own, so the specification
  tags it as corroborated and not as measured.
- **Tested but not recorded.** The answers for duplicate holds, a 60-hold frame,
  the `D` flag and notifications were not written down. They are listed as open or
  unknown.

## Adding evidence

Use the [hardware report form][form]. A useful report names the controller
(photograph the label), lists its Bluetooth services, and says what was sent and
what the wall did. Reports that contradict this page are the most valuable ones.

[form]: https://github.com/ArcaneDiver/moonboard-protocol/issues/new?template=hardware-report.yml
