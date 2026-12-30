# Changelog

All notable changes to the specification and the test vectors are listed here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

Versions follow [Semantic Versioning](https://semver.org/), read from the point of
view of an implementation:

- **major**: a conforming implementation may stop conforming;
- **minor**: new optional behaviour, new vectors, or stronger evidence;
- **patch**: wording only.

Before 1.0.0, minor versions may contain breaking changes.

## [Unreleased]

### Added

- How the official app is reported to negotiate the MTU and pace its writes.

### Changed

- The load limits are now stated for 20-byte chunks, the only size tested. Whether
  they count writes or bytes is an open question.

## [0.1.0] - 2026-12-30

First version.

### Added

- Specification of the frame protocol for the Nordic UART controller.
- Evidence levels for every claim, and a record of the hardware measurements.
- Test vectors for addressing, encoding, parsing and pacing.

[Unreleased]: https://github.com/ArcaneDiver/moonboard-protocol/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/ArcaneDiver/moonboard-protocol/releases/tag/v0.1.0
