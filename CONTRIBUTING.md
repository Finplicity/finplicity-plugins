# Contributing a plugin

Plugins reach the catalog by pull request. Each pull request is checked
automatically and reviewed before it is merged, and merging publishes the
plugin's new version.

## Terms

By submitting a plugin in a pull request, you license it under the MIT License
in [LICENSE](LICENSE), and you confirm that you have the right to do so. Opening
the pull request accepts these terms.

## Plugin folder format

Each plugin is one top-level folder named after the plugin's `name`:

```text
<name>/
  plugin.json      the manifest
  main.py          the functions the plugin exposes
  <module>.py      any other modules main.py uses
  README.md        what the plugin does and how to call it
  tests/
    test_*.py      the plugin's tests
```

`plugin.json` is a JSON object holding every one of these keys:

| Key | Holds |
|---|---|
| `name` | The plugin's name, a Python identifier that is not a Python keyword. |
| `title` | The plugin's display title. |
| `version` | The plugin's version, such as `1.0.0`. |
| `summary` | A short description of what the plugin does. |
| `authors` | The plugin's authors, such as `["A. Author"]`. |
| `license` | `"MIT"`. |
| `categories` | The plugin's categories, such as `["finance"]`. |
| `min_app_version` | The oldest Finplicity app version the plugin runs on. |
| `packages` | `[]`: plugins use only the modules listed under [Code](#code). |
| `functions` | The names of the functions `main.py` exposes. |

`main.py` exposes its top-level `def` functions and the functions its top-level
`from <module> import <name>` statements bring in from the plugin's own modules.
A name that starts with two underscores, an `async def` function, and a function
with positional-only parameters are not exposed.

## One plugin per pull request

A pull request changes files in exactly one plugin folder, or changes only
`withdrawn.json`. A pull request that changes anything else, such as two
plugins or a plugin and a repository file, fails the plugin check.

## What the plugin check enforces

The `Plugin check` check runs on every pull request and names each rule a
plugin breaks. It reads the plugin's files as data and never runs them.

### `plugin.json`

- It is a JSON object holding every key listed under
  [Plugin folder format](#plugin-folder-format).
- `name` is a Python identifier and not a Python keyword, and the folder is
  named after it.
- `version` and `min_app_version` are versions in the
  [PEP 440](https://peps.python.org/pep-0440/) format, and `min_app_version`
  is no newer than the current Finplicity app version.
- `packages` is empty.
- `license` is exactly `MIT`.
- `functions` names exactly the functions `main.py` exposes: none missing and
  none extra.

### Code

- `main.py` exists and exposes at least one function.
- Every `.py` file parses as Python.
- Every `.py` file outside `tests/` passes Finplicity's Max security scan.
- Every `.py` file, `tests/` included, passes Finplicity's Blocklist security
  scan. The check names each file that fails a scan.
- Every `.py` file outside `tests/` imports only:
  - the plugin's own modules, imported as [Plugin tests](#plugin-tests)
    describes;
  - modules whose top-level package is one of these standard library modules:
    `bisect`, `collections`, `datetime`, `decimal`, `fractions`, `functools`,
    `heapq`, `itertools`, `json`, `math`, `operator`, `random`, `re`,
    `statistics`, `string`, `typing`;
  - modules whose top-level package is one of these bundled packages:
    `matplotlib`, `numpy`, `pandas`, `pmdarima`, `pulp`, `scipy`, `sklearn`,
    `sqlparse`, `statsmodels`, `thefuzz`.

  [requirements.txt](requirements.txt) pins the bundled packages to the
  versions the Finplicity app ships.
- No `.py` file outside `tests/` uses a library to reach files, programs or the
  network. The check names the refused use and its line. For example, it refuses:
  - functions that read or write files, such as `numpy.loadtxt`,
    `pandas.read_csv`, `DataFrame.to_csv` and `Figure.savefig`;
  - functions that download data, such as `sklearn.datasets.fetch_openml`;
  - system modules reached through a library, such as `matplotlib.subprocess`;
  - `from <package> import *` from a bundled package.

  A plugin takes its data as arguments and returns its result.

### Tests

- The plugin holds at least one `tests/test_*.py` file.

### Versions

- `version` is not a version the catalog has already published for this
  plugin. A published version never changes, so every change to a plugin's
  files carries a new version number.

## Plugin tests

The `test` check runs the tests of the plugin a pull request changes, on
Python 3.12 with the packages in [requirements.txt](requirements.txt). It runs
`python -m pytest tests` with the plugin folder as the working directory, so
tests import `main` and the plugin's other modules by top-level name:

```python
from main import zero_rate
```

Import the plugin's own modules by top-level name in its code as well, such as
`import helpers` or `from helpers import day_count`. An import through
`plugins.<name>` does not resolve when the tests run.

To run the tests locally:

```bash
python -m pip install -r requirements.txt
cd <name>
python -m pytest tests
```

## Review and merge

- The Codex connector reviews each pull request under the
  [review guidelines](AGENTS.md#review-guidelines) and posts its report as a
  review.
- A code owner reads the report and the code, and approves or asks for
  changes.
- A pull request merges once `Plugin check` and `test` pass and a code owner
  has approved it.

## Publishing

Merging a pull request that adds a new version publishes it to the catalog at
`https://finplicity.github.io/finplicity-plugins/`:

- `archives/<name>-<version>.zip` holds the plugin folder;
- `reviews/<name>-<version>.md` holds the pull request's link, the Codex
  review, and each approving review;
- `index.json` lists the version with the archive's SHA-256 and the manifest's
  `title`, `summary`, `authors`, `categories`, `min_app_version` and
  `functions`, which the app lists and searches plugins by.

## Withdrawing a version

A maintainer withdraws a published version by a pull request that changes only
`withdrawn.json`, a JSON list with one object per withdrawn version:

```json
[
  {"name": "<name>", "version": "<version>", "reason": "<why it is withdrawn>"}
]
```

The plugin check requires each entry to name a published version and to give
a non-empty `reason`. Once the pull request is approved and merged, the
catalog's `index.json` marks the version `withdrawn: true` with its `reason`,
which the app shows to anyone who has the version installed, and the plugin's
`latest` becomes its highest version that is not withdrawn. The archive stays
published.
