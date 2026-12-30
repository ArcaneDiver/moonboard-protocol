# Test vectors

Language-neutral test cases for implementations of the [specification](../SPEC.md).
A JSON parser is all you need.

Add this repository to your project as a git submodule and pin it to a tagged
release. If you prefer to copy the files, note which version you took: they are
dedicated to the public domain under [CC0 1.0](../LICENSES/CC0-1.0.txt), so you can
do this without attribution.

Every file has a `spec_version`. Grids are named `standard` (18 rows) and `mini`
(12 rows). Hold types are named `start`, `move`, `end`, `left`, `right`, `match`
and `foot`. The names in the JSON are only labels: your API can use others.

| File | Contents |
| --- | --- |
| `addressing.json` | `grids.*.positions` lists every position in index order, so `positions[i]` is the hold lit by index `i`. `invalid_positions` and `invalid_indices` must be rejected |
| `encoding.json` | `valid`: `holds` and `flags` must produce exactly `frame`, and splitting it must produce exactly `chunks`. `invalid`: must be rejected |
| `parsing.json` | `valid`: `frame` must produce exactly `flags` and `holds`, in that order. `malformed`: must be rejected |
| `pacing.json` | For each frame, `at_ms` is when the sender asks to send it, `chunks` is its size, and `start_ms` is the earliest time it may start. Writes are assumed to take no time. Compare with `tolerance_ms` |

Positions in `invalid_positions` are invalid as written. An API that trims spaces
or accepts lowercase letters for convenience may skip the cases it deliberately
allows, and should say so in its tests.

Run `python3 tools/check_vectors.py` from the root of the repository after any
change.
