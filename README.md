# Shape Merge

Based on Dr. Frank's Shape Combiner.

A cross-platform Python application for combining Second Life shape XML files.

The selected facial parameters from a head shape are copied into a body shape. The body shape provides the base for the generated output.

## Requirements

- Python 3.9 or newer
- PySide6 for the graphical interface

## Installation

From the repository root, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```bash
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

Then install Shape Merge:

```bash
python -m pip install -e .
```

To install Shape Merge with the test dependencies, use:

```bash
python -m pip install -e '.[test]'
```

Keep the virtual environment activated while running `shape-merge`,
`shape-merge-cli`, or the tests. The `.venv/` directory is ignored by Git.

## Graphical interface

Launch:

```bash
shape-merge
```

Choose or drag and drop:

1. A head shape XML file
2. A body shape XML file
3. A destination XML file

Then select **Combine shapes**.

## Command line

```bash
shape-merge-cli head.xml body.xml --output combined.xml
```

## Tests

The repository does not include avatar shape samples. To run tests that combine
shapes, provide your own files at `tests/fixtures/head.xml` and
`tests/fixtures/body.xml`. These local files are ignored by Git. Tests that
require them are skipped if either file is missing.

```bash
pytest
```

## Project layout

- `shape_merge/core.py` — XML-combining logic
- `shape_merge/ui.py` — graphical interface
- `shape_merge/cli.py` — command-line interface
- `tests/` — automated tests

## Firestorm: Exporting and Importing Shapes

### Export shapes to merge

1. Wear the shape you want to use as the head.
2. In Firestorm, select **Developer > Avatar > Character Test > Appearance to
   XML**.
3. Save the XML file with a name that identifies it as the head shape, such as
   `head.xml`.
4. Wear the shape you want to use as the body.
5. Repeat the export steps and save the file with a name such as `body.xml`.

### Import the combined shape

1. In your Second Life inventory, create a new shape.
2. Wear the new shape and open it in the shape editor.
3. At the bottom of the shape editor, click **Import** and select the combined
   XML file.
4. Save the shape changes.
