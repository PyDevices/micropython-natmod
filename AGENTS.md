# AGENTS.md

- Tests: `python3 -m unittest discover -s tests -p 'test_natmod_*.py'`, from
  the repository root.
- A kit change isn't proved until `examples/hello` and `tests/natmod` build
  with a clean `make` and import on the stock MicroPython v1.29.0 Unix port.
- Every file in `natmod/` is used by other repositories at a tag: renaming a
  file or a Make variable breaks them when they move up.
- `.github/workflows/natmod-*.yml` run in other repositories at a tag too:
  their inputs and outputs are a contract. Check them with `actionlint`.
- `mpy_ld` finds qstrs by reading source text, comments included. Read the
  [traps](natmod/README.md#traps) before you debug a link or import error.
- `make clean` between two values of `ARCH`: they share one output name.
