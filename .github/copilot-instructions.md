Project intent

This small workspace contains utilities to parse Excel-based hardware topology/netlist sheets and simple data-splitting helpers. The most important script is `handleTopology.py` which reads Excel sheets, converts shorthand net patterns into full net names, maps nets to pins and writes results back to Excel.

Key files

- `handleTopology.py` — main logic: reads Excel (openpyxl/pandas), splits sheets into logical blocks, builds net->pin and pin->net dictionaries, expands shorthand patterns (`expand_pattern1`, `expand_pattern2`, `parsekuohao`, `parsehang`) and generates final netlists. Use this file for examples of pattern expansion and Excel IO.
- `split_dataframe.py` — helper for splitting a sheet by empty rows/columns into sub-DataFrames. Useful when reading multi-block sheets.
- `helloworld.py`, `test.py` — tiny example scripts showing simple usage and pandas IO.
- `1.xlsx`, `2.xlsx` — example input/output Excel files used by the scripts.

Important patterns and conventions for edits

- Excel IO: code relies on pandas.read_excel(..., sheet_name=None, header=None, index_col=0, engine='openpyxl') to load all sheets into a dict. When writing, use pandas.ExcelWriter with engine `openpyxl` and `mode='a'` then call the workspace-specific `adjust_column_width` helper to set column widths.
- Data splitting: `tuopu.sptdf` splits a sheet DataFrame into a list of sub-DataFrames using empty-index rows as separators. `split_dataframe.py` variant splits columns and then rows by empty lines. When adding new parsing code follow those splitting approaches rather than assuming uniform rectangular tables.
- Pattern expansion: `expand_pattern1`, `expand_pattern2`, `parsekuohao`, `parsehang` implement project-specific shorthand parsing (bracket ranges like `[1:4]`, slash variants like `A/B`, and combinations). If you modify or extend shorthand support, add unit tests exercising combinations used in `handleTopology.py` (examples: "ASAAC_GTH_R/T[6]_P/N[0:1]", "J0.A1").
- Naming conventions: refdesPrefix default is `S` and `zfillnumber` controls zero-padding. Many functions expect strings with `refdes.pin` format (e.g. `J0.A1` style). Keep these formats consistent when editing code that constructs `refdes_pinNumber` fields.

Developer workflows (how to run & debug)

- Run scripts directly with the workspace Python. Example (PowerShell):
  python .\handleTopology.py

- Typical quick checks:
  - Open `1.xlsx` with the expected sheet names used by `handleTopology.py` and run `split_dataframe.py` or `handleTopology.py` to observe output files (`2.xlsx` or `*_OUTPUT.xlsx`).
  - Insert `print(...)` statements in `tuopu` methods to trace pattern parsing and net->pin dictionary contents. The code already prints progress when reading sheets.

Project-specific gotchas

- Many functions depend on Excel cells being strings (no implicit NaN). The code sometimes strips spaces with `.str.replace(' ','')` and uses `index == ''` to detect separators. Be conservative when changing dtype or header handling.
- The code uses Chinese comments and prints; keep print messages or add dual-language comments if adding user-facing logs.
- Some paths in `main()` are hard-coded (E:/Project/...), update `tp.inpath`/`tp.outpath` before running locally.

Examples to reference when editing

- To expand a pattern and find pins for module DY: see `getNet2Pin(...); print(modulenameNetpindict_dict['DY'])` in `handleTopology.py`.
- To convert assembled netlist rows to single pin-per-row form, see `convress()` and `df_deduplicate()` methods.

When in doubt

- Search for `expand_pattern1`/`parsekuohao`/`sptdf` in `handleTopology.py` to locate parsing logic. Prefer reusing these helpers when implementing new net-name transforms.
- If you add new CLI flags or config, keep defaults backward-compatible: scripts assume running on local files and not within a package.

If anything here is unclear or you want this trimmed or expanded (examples, tests, CLI usage), tell me which parts to iterate on.
