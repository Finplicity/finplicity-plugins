# AGENTS.md

This repository holds Finplicity UDF plugins, one folder per plugin, in the
format [CONTRIBUTING.md](CONTRIBUTING.md) describes. Each pull request changes
one plugin folder or only `withdrawn.json`.

## Review guidelines

These guide the Codex pull-request reviewer. The `Plugin check` check already
enforces the manifest, scan and test rules in `CONTRIBUTING.md`; this review
looks for what those rules cannot see. Read every file the pull request
changes, `tests/` included, and report each of these as a finding:

- Unsafe behaviour: code that could harm the user's machine or data, run
  without end, use excessive memory or time, or evade the security scans,
  such as through dynamic attribute access, `eval`-like constructs or encoded
  strings.
- Network, file, process or environment access, whether written plainly or
  hidden, such as through an indirect import, a reflected call or a name built
  at run time.
- Code that does something the plugin's `plugin.json` `summary`, its
  `README.md` or its docstrings do not describe.
- Descriptions that promise what the code does not do: a `summary`,
  `README.md` or docstring claiming behaviour, inputs or results the code
  does not deliver.

For a pull request that changes only `withdrawn.json`, check that each entry's
`reason` states why the version is withdrawn.
