# MoonBoard LED protocol

| | |
| --- | --- |
| **Version** | 0.1.0 |
| **Status** | Draft. Complete for the Nordic UART controller, which is the only one tested here |
| **Changes** | [CHANGELOG.md](CHANGELOG.md) |

This document describes how a phone or computer tells a MoonBoard LED controller
which holds to light over Bluetooth Low Energy (BLE). It is an independent
description written for interoperability. It is not published, reviewed or
endorsed by Moon Climbing.

## Contents

1. [Overview](#1-overview)
2. [Conventions](#2-conventions)
3. [Discovery and connection](#3-discovery-and-connection)
4. [Frames](#4-frames)
5. [LED addressing](#5-led-addressing)
6. [Fragmentation](#6-fragmentation)
7. [Capacity and pacing](#7-capacity-and-pacing)
8. [Failure modes](#8-failure-modes)
9. [Security considerations](#9-security-considerations)
10. [Conformance](#10-conformance)
11. [Open questions](#11-open-questions)
12. [References](#12-references)

## 1. Overview

The controller is a BLE peripheral. The client, normally the official app,
connects to it, writes a short ASCII string, and the wall changes. A complete
exchange looks like this:

```mermaid
sequenceDiagram
    participant C as Client (central)
    participant B as Controller (peripheral)
    B-->>C: advertises "MoonBoard A"
    C->>B: connect, no pairing
    C->>B: write "l#S0,P90,E197#"
    Note over B: A1 green, F18 blue, K18 red
    C->>B: write "l##"
    Note over B: all LEDs off
    C->>B: disconnect
```

Three properties shape everything else:

- **A frame is the whole picture.** It lists the holds that are lit. Every hold
  it leaves out goes dark.
- **There is no feedback.** Nothing in the LED path confirms that a frame was
  drawn.
- **Capacity is small and overload is not graceful.** A controller that is sent
  too much drops the link, and can stay unreachable until it is power-cycled
  ([section 8](#8-failure-modes)).

## 2. Conventions

The key words MUST, MUST NOT, SHOULD, SHOULD NOT, RECOMMENDED and MAY are to be
interpreted as described in BCP 14 ([RFC 2119], [RFC 8174]) when, and only when,
they appear in capitals. Grammar is written in ABNF ([RFC 5234], [RFC 7405]).

A **frame** is one complete message. A **chunk** is the part of a frame carried
by one BLE write.

### 2.1 Evidence levels

The protocol has no public specification, so this document says how each fact is
known:

| Tag | Meaning |
| --- | --- |
| **[M]** | Measured on an official controller for this project. See [docs/evidence.md](docs/evidence.md) |
| **[C]** | Corroborated: independent public implementations agree, or other people report it from an official controller |
| **[R]** | Reported by a single third party and not confirmed here |
| **[U]** | Unknown |

All **[M]** results come from **one** controller, whose model and firmware
version were not recorded. Treat them as true for that unit and likely for its
siblings.

## 3. Discovery and connection

### 3.1 Advertising

The controller advertises the name `MoonBoard A` **[M]**. Older public notes
spell it `Moonboard A` **[C]**, so clients MUST NOT compare the name
case-sensitively. A client SHOULD match the prefix `moonboard`, ignoring case,
and SHOULD let the user pick a device explicitly, because the name can differ.

The service UUID in the advertisement identifies a generic serial service, not a
MoonBoard. Clients SHOULD NOT treat it as sufficient on its own.

### 3.2 Controller families

| Family | Service | Write characteristic | Status |
| --- | --- | --- | --- |
| Nordic UART | `6e400001-b5a3-f393-e0a9-e50e24dcca9e` | `6e400002-b5a3-f393-e0a9-e50e24dcca9e` | **[M]** |
| RedBearLab | `713d0000-503e-4c75-ba94-3148f18d941e` | `713d0003-503e-4c75-ba94-3148f18d941e` | **[R]** |
| Third legacy profile | `2c9285bc-dfd0-4fd8-a13d-393660f8a060` | `5b2bf25f-9a69-4a5a-8788-6f3ddcb97fc4` | **[R]** |
| Pro | `7a112233-4455-6677-8899-aabbccddee01` | Several, with a different binary protocol | **[R]** |

This specification covers the frame protocol used by the **Nordic UART** family.
The **RedBearLab** family is reported to use the same frames. The other two were
found by [Boardsesh] through static analysis of the official app. The Pro family
adds a PIN and does not use the frames described here, so clients MUST NOT send
them to it.

A client that supports several families SHOULD look for Nordic UART first.

The Nordic UART service also defines a notify characteristic,
`6e400003-b5a3-f393-e0a9-e50e24dcca9e`. Its use by the controller is **[U]** and
clients do not need it.

### 3.3 Connecting

1. Connect without pairing or bonding **[C]**. No encryption is involved.
2. Discover services and find the write characteristic.
3. Start writing. There is no handshake or initial message.

The controller accepts more than one connection at a time. A client could connect
while a phone was already attached **[M]**. How it handles frames whose chunks
arrive interleaved from two clients is **[U]**.

## 4. Frames

### 4.1 Grammar

```abnf
frame    = [ config ] %s"l#" [ hold *( "," hold ) ] "#"
config   = "~" flag *( "," flag ) "*"
flag     = %x41-5A                  ; "A" to "Z"
hold     = type index
type     = %s"S" / %s"P" / %s"E"    ; core types
         / %s"L" / %s"R" / %s"M" / %s"F"   ; extended types
index    = "0" / ( %x31-39 *2DIGIT ) ; no leading zeros
```

Frames are ASCII. They contain no spaces, no line ending, no length and no
checksum. The leading letter is a lowercase `L`, not the digit one.

Examples:

| Frame | Effect |
| --- | --- |
| `l#S0,P90,E197#` | A1 green, F18 blue, K18 red |
| `l##` | Everything off |
| `~D*l#S0,E197#` | As above for A1 and K18, with the additional LEDs requested |

### 4.2 Hold types

| Letter | Role | Colour | Evidence |
| --- | --- | --- | --- |
| `S` | Start | Green | **[C]** |
| `P` | Move | Blue | **[C]** |
| `E` | End | Red | **[C]** |
| `L` | Left hand | Violet | **[C]** in DIY firmware, **[U]** on official controllers |
| `R` | Right hand | Blue | **[C]** in DIY firmware, **[U]** on official controllers |
| `M` | Match | Pink | **[C]** in DIY firmware, **[U]** on official controllers |
| `F` | Foot | Cyan | **[C]** in DIY firmware, **[U]** on official controllers |

Colours are fixed and there is no brightness control. General-purpose clients
SHOULD use only `S`, `P` and `E` unless the user asks for the extended types.

The controller does not check that a frame is a sensible climb. A frame made only
of `P` holds is drawn normally **[M]**.

### 4.3 Drawing

A frame replaces the previous one completely, and the change appears atomic: no
partially drawn state is visible **[M]**. The empty frame `l##` turns everything
off **[C]**.

### 4.4 Order and duplicates

Senders MUST NOT list the same index twice. What a controller does with a
duplicate is **[U]**.

Senders SHOULD list holds in ascending index order. One user of an official
controller reports wrong colours when holds are grouped by type instead **[R]**
([willslawrence]). Frames published as captures from the official app are not
sorted **[R]** ([labs-tibox]), so order probably does not matter on every
controller. Sorting costs nothing and avoids the question.

A frame that is sorted and free of duplicates is in **canonical form**.

### 4.5 Configuration flags

| Flag | Meaning | Evidence |
| --- | --- | --- |
| `D` | Also light an additional LED next to each hold | **[C]** in DIY firmware, **[U]** on official controllers |
| `B` | Possibly the app's "beta colours" setting | **[R]** |
| `M` | Related to the MoonBoard Mini | **[R]** |

Flags apply to the frame they precede. When several are present, the official app
writes them in the order `D`, `B`, `M` **[R]** ([Boardsesh]), and senders SHOULD
do the same.

Some clients send `~D` without the closing `*`. Popular DIY firmware accepts both
forms, but senders MUST include the `*`. Receivers MAY accept the short form.

## 5. LED addressing

An index is a position along the LED strip, counted from zero **[M]**. The strip
starts at A1, in the bottom left corner seen from the front, and runs up column
A, down column B, up column C, and so on:

```text
        A    B    C          J    K
  18   17   18   53  ...   162  197
  17   16   19   52  ...   163  196
   :    :    :    :          :    :
   2    1   34   37  ...   178  181
   1    0   35   36  ...   179  180
```

With `column` counted from 0 at A, and `row` from 0 at the bottom:

```text
index = column * rows + row                 if column is even
index = column * rows + (rows - 1 - row)    if column is odd
```

| Grid | Columns | Rows | Indices | Evidence |
| --- | --- | --- | --- | --- |
| Standard | 11 (A to K) | 18 | 0 to 197 | **[M]** |
| Mini | 11 (A to K) | 12 | 0 to 131 | **[C]** |

Reference points on the standard grid: A1 = 0, A18 = 17, B18 = 18, B1 = 35,
K1 = 180, K18 = 197.

Some sources give the range as 1 to 198. That does not match the controller that
was measured, nor the firmware that works with the official app.

Senders MUST NOT send an index outside the grid.

## 6. Fragmentation

A frame is written to the characteristic in order, in chunks of at most
**20 bytes** **[M]**. Chunks can be split anywhere, including in the middle of a
hold: the controller finds the end of the frame by its final `#`.

- Senders MUST NOT send chunks larger than 20 bytes unless they know that the
  controller accepts them. DIY firmware is reported to discard everything after
  the twentieth byte, even when a larger MTU was negotiated **[R]**.
- Senders MUST write all the chunks of a frame before starting another frame.
- Senders SHOULD choose the write type from the properties of the characteristic.
  Write without response is what was used for the measurements in section 7. The
  RedBearLab characteristic is reported to accept only write with response **[R]**.

The official app is reported not to limit itself to 20 bytes: it requests an MTU of
242, writes chunks of the negotiated MTU minus 3 bytes, and falls back to 20 when the
negotiation fails. After each write without response it pauses for 5 ms **[R]**
([Boardsesh]). Which MTU a controller agrees to is **[U]**. An MTU above 23 shows
that the link can carry larger chunks, not that the controller reads them whole.

A sender MUST NOT abandon a frame half way through and carry on. The receiver
would still be waiting for a `#`, would take the one in the next frame's `l#` as
the end of the old frame, and would lose the new one. If a write fails part way
through a frame, the sender SHOULD disconnect.

## 7. Capacity and pacing

### 7.1 What was measured

Two independent limits were found by streaming frames to an official controller:

- about **18 chunks per second**, sustained **[M]**;
- about **3 chunks per frame** (60 bytes, roughly a dozen holds) when frames are
  streamed **[M]**.

The second limit is the surprising one. At the same 18 chunks per second, frames
of 3 chunks at 6 frames per second ran for a minute, while frames of 6 chunks at
3 frames per second lost the link after about 17 seconds. Sending bigger frames
more slowly does not buy capacity, and neither does spreading the chunks over the
frame period **[M]**.

Every test used 20-byte chunks. Whether the limits count writes or bytes is
therefore **[U]**: a controller that accepts larger chunks might draw more holds per
frame at the same number of writes.

These limits concern **streaming**. A single larger frame followed by silence, as
when a climb is selected, is ordinary use. Very large frames are less certain.
One user reports that a 213-byte frame was drawn and a 208-byte frame was not
**[R]** ([willslawrence]).

### 7.2 Write completion is not a signal

A write without response completes when the packet enters the local Bluetooth
queue. Success therefore says nothing about whether the controller is keeping up,
and a client that only awaits its writes will overrun it. Clients MUST limit their
own rate.

### 7.3 Recommended pacing

Senders SHOULD wait at least `interval(n)` between the start of a frame of `n`
chunks and the start of the next frame:

```text
interval(n) = n / 18 s              if n <= 3
interval(n) = max(n / 18 s, 1 s)    if n >  3
```

Unused time is not saved up: a pause does not entitle the sender to a burst.

Only the 3-chunk case, 6 frames per second, was tested directly. Applying the
same chunk rate to frames of 1 or 2 chunks is an extrapolation. The one-second
floor for larger frames is a safety margin chosen for this document, not a
measurement.

DIY controllers may be far more capable. Senders MAY use other values when they
know the controller.

## 8. Failure modes

When the limits in section 7 are exceeded, the controller does not slow down. It
drops frames and then closes the connection **[M]**.

It can then become **stuck**: it refuses every new connection, including those
from the official app, until its power is removed **[M]**. The same happens when
the client process dies with the connection open **[M]**.

Clients therefore:

- MUST disconnect explicitly before exiting, including when interrupted;
- MUST put a time limit on every write and on the disconnection itself, because a
  controller in trouble may never answer and a hung client tends to be killed;
- SHOULD NOT reconnect in a tight loop after losing the link;
- SHOULD tell the user to power-cycle the controller when it was working and can
  no longer be found.

## 9. Security considerations

The protocol has no authentication, encryption or integrity protection. Anyone in
radio range can connect to a controller, change what it shows, or overload it
until it needs a power cycle. Clients cannot prevent this. They should not send
anything confidential, and should not treat a device name as proof of identity.

Only connect to controllers you own or have permission to use.

The Nordic UART controller is reported to expose a firmware update service as
well **[R]** ([e-sr]). Clients MUST NOT write to it. This specification does not
describe it.

## 10. Conformance

The [vectors](vectors/) directory contains machine-readable test vectors. An
implementation may claim conformance to one or more classes:

| Class | Requirement | Vectors |
| --- | --- | --- |
| **Addressing** | Converts positions to indices and back on the grids it supports | `addressing.json` |
| **Encoder** | Produces canonical frames, splits them into chunks, rejects invalid input | `encoding.json` |
| **Parser** | Accepts every valid frame and rejects malformed ones | `parsing.json` |
| **Pacer** | Implements section 7.3 | `pacing.json` |

## 11. Open questions

Answers from other controllers are welcome. There is a [form][hardware-report]
for them.

1. Which controller models and firmware versions exist, and do they share the
   limits in section 7?
2. What MTU does the official controller negotiate, and does it accept chunks
   larger than 20 bytes?
3. If it does, do the limits in section 7 count writes or bytes?
4. What is the largest single frame that is drawn reliably?
5. How do official controllers treat `L`, `R`, `M`, `F` and the flags?
6. Does the RedBearLab family behave as reported?
7. Does the controller ever send notifications?
8. What happens when two clients write at the same time?

## 12. References

- [e-sr/moonboard][e-sr]: first public description of the advertising data,
  services and frame format.
- [FabianRig/ArduinoMoonBoardLED][FabianRig]: DIY controller that works with the
  official app. Source for the extended types, `D` and the Mini.
- [labs-tibox/moonboard-esp32-ledble][labs-tibox]: DIY controller. Source for
  sample messages with flags.
- [AlessandroAvi/Moonboard_controllerLED][AlessandroAvi]: DIY controller.
- [willslawrence/moonboard][willslawrence]: web client used with an official
  controller. Confirms 0-based indices and the three colours.
- [Boardsesh MoonBoard specification][Boardsesh]: static analysis of the official
  app. Source for the controller families other than Nordic UART, for the syntax
  and order of the flags, and for the MTU and pacing used by the app. Goes deeper
  than this document on the Pro family.
- [boardhang/boardhang-app][boardhang]: web and iOS client. Source for the
  20-byte limit of DIY firmware and the RedBearLab write type.

MoonBoard is a trademark of its owner and is used here only to identify the
hardware.

[AlessandroAvi]: https://github.com/AlessandroAvi/Moonboard_controllerLED
[Boardsesh]: https://github.com/boardsesh/boardsesh/blob/main/packages/shared/moonboard-ble-protocol/docs/MOONBOARD_BLUETOOTH_PROTOCOL_SPEC.md
[FabianRig]: https://github.com/FabianRig/ArduinoMoonBoardLED
[RFC 2119]: https://www.rfc-editor.org/rfc/rfc2119
[RFC 5234]: https://www.rfc-editor.org/rfc/rfc5234
[RFC 7405]: https://www.rfc-editor.org/rfc/rfc7405
[RFC 8174]: https://www.rfc-editor.org/rfc/rfc8174
[boardhang]: https://github.com/boardhang/boardhang-app/blob/main/shared/spec/ble-protocol.md
[e-sr]: https://github.com/e-sr/moonboard/blob/master/ble/README.md
[hardware-report]: https://github.com/ArcaneDiver/moonboard-protocol/issues/new?template=hardware-report.yml
[labs-tibox]: https://github.com/labs-tibox/moonboard-esp32-ledble
[willslawrence]: https://github.com/willslawrence/moonboard
