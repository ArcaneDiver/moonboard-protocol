# Working on the specification

`SPEC.md` is the source of truth for two client libraries, which pin this repository
as a submodule and run its vectors as tests.

## Evidence

- Every claim about a controller carries a tag from section 2.1 of `SPEC.md`.
- **[M]** is reserved for results recorded in `docs/evidence.md`, which come from a
  person standing at a wall. Reading code, simulating, or reasoning gives at most
  **[C]** or **[R]**, with the source named.
- When sources disagree, write down the disagreement. When nobody knows, tag it
  **[U]** and add it to section 11.
- Check what a tool really reports before calling its output a measurement. The MTU in
  `docs/evidence.md` is the cautionary tale.

## Changing behaviour

Work in this order: `SPEC.md`, then `vectors/`, then `tools/check_vectors.py`, then
`CHANGELOG.md`.

- The file layout and JSON keys in `vectors/` are an interface that the libraries
  parse. Adding cases is a minor change, renaming or restructuring is a breaking one.
- `tools/check_vectors.py` is an independent reading of `SPEC.md`. Derive it from the
  text, so that it can catch a mistake in a library. When it disagrees with a vector,
  the text decides which one is wrong.

Done means that both of these pass:

```console
python3 tools/check_vectors.py
pnpm dlx markdownlint-cli2 "**/*.md"
```

## Sources

Several of the projects in section 12 are GPL or have no license. Take facts from
them, state them in your own words, and link the source.
