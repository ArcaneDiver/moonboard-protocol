# Contributing

Thank you for helping. There are two main ways to contribute.

## Report what your controller does

This is the most valuable contribution, because so far only one controller has
been measured. Use the [hardware report form][form]. Please include:

- the controller model and firmware version, or a photo of the label;
- its Bluetooth services, for example from the nRF Connect app;
- the exact frames you sent, and what the wall did.

Results that contradict the specification are welcome.

**Be careful with load tests.** Too much traffic can leave a controller
unreachable until its power is removed. Only test a controller you own or have
permission to test, and make sure you can reach its plug.

## Change the specification

1. For anything beyond a wording fix, open an issue first.
2. Give each new claim an [evidence level](SPEC.md#21-evidence-levels) and a
   source. **[M]** needs an entry in [docs/evidence.md](docs/evidence.md).
3. If behaviour changes, update the vectors and run
   `python3 tools/check_vectors.py`. It needs only Python 3.11 or later.
4. Add a line under *Unreleased* in [CHANGELOG.md](CHANGELOG.md).

Describe behaviour that can be observed or that is documented in public. Do not
submit code or assets copied from the official app or its firmware, or text from
projects whose license does not allow it.

By contributing you agree to license your work under the
[terms of this repository](README.md#license), and to follow the
[code of conduct](CODE_OF_CONDUCT.md).

## Release

1. Set the new version in `SPEC.md`, `CITATION.cff` and every file in `vectors/`.
2. Move the *Unreleased* entries in `CHANGELOG.md` under the new version.
3. Run `python3 tools/check_vectors.py`, which also checks that the versions
   agree.
4. Tag the commit `vX.Y.Z` and create a GitHub release from the changelog entry.
5. Move the `spec` submodule of each client library to the new tag.

[form]: https://github.com/ArcaneDiver/moonboard-protocol/issues/new?template=hardware-report.yml
