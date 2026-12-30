# MoonBoard LED protocol

[![CI](https://github.com/ArcaneDiver/moonboard-protocol/actions/workflows/ci.yml/badge.svg)](https://github.com/ArcaneDiver/moonboard-protocol/actions/workflows/ci.yml)
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-blue.svg)](LICENSE)

How to light a MoonBoard over Bluetooth: an open specification of the LED
protocol, with test vectors and measurements from real hardware.

**[Read the specification →](SPEC.md)**

## In one minute

The LED controller is a Bluetooth Low Energy peripheral. Connect to it without
pairing, then write a short ASCII string to its Nordic UART characteristic:

```text
l#S0,P90,E197#
  │  │   └──── E = end, red      LED 197 = K18, top right
  │  └──────── P = move, blue    LED 90  = F18
  └─────────── S = start, green  LED 0   = A1, bottom left
```

Split it into writes of at most 20 bytes. Send `l##` to turn everything off.

The part that surprises people is capacity. On the controller measured for this
project, streaming more than 18 writes per second, or more than 3 writes per
frame, breaks the connection, and the controller can then stay unreachable until
its power is removed. The [pacing rules](SPEC.md#7-capacity-and-pacing) avoid it.

## What is here

| | |
| --- | --- |
| [SPEC.md](SPEC.md) | The specification: discovery, frames, LED addressing, pacing, failure modes |
| [docs/evidence.md](docs/evidence.md) | What was measured on hardware, how, and what it does not prove |
| [vectors/](vectors/) | JSON test vectors for any language |

Every claim in the specification says whether it was measured, corroborated by
others, reported once, or is unknown.

## Implementations

| Library | Language | Runs on |
| --- | --- | --- |
| [moonboard-ble-python](https://github.com/ArcaneDiver/moonboard-ble-python) | Python | Linux, macOS, Windows |
| [moonboard-ble-js](https://github.com/ArcaneDiver/moonboard-ble-js) | TypeScript | Browsers with Web Bluetooth, or any runtime with your own transport |

Both pass all the vectors in this repository. To list another implementation,
open a pull request that says which [conformance classes](SPEC.md#10-conformance)
it passes.

## Related work

This project builds on several years of public reverse engineering, listed in the
[references](SPEC.md#12-references). For newer controllers, and the Pro model in
particular, the [Boardsesh specification][Boardsesh] covers more ground: it is
based on analysis of the official app. This one is based on measurements at the
wall, and focuses on how the controller behaves under load.

## Contributing

The most useful contribution is a report from a controller that is not ours. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

The text is licensed under [CC BY 4.0](LICENSE). The contents of `vectors/` and
`tools/` are dedicated to the public domain under [CC0 1.0](LICENSES/CC0-1.0.txt).

This is an independent project. It is not affiliated with or endorsed by Moon
Climbing. MoonBoard is a trademark of its owner.

[Boardsesh]: https://github.com/boardsesh/boardsesh/blob/main/packages/shared/moonboard-ble-protocol/docs/MOONBOARD_BLUETOOTH_PROTOCOL_SPEC.md
