# AGENTS.md: ovos-stt-plugin-azure

An OpenVoiceOS speech-to-text plugin that sends audio to the Azure AI Speech REST API.

## Map

| Path | Content |
|---|---|
| `ovos_stt_plugin_azure/__init__.py` | The class `OVOSAzureSTT`, the whole plugin. |
| `ovos_stt_plugin_azure/version.py` | The version. The release workflow writes it. |
| `pyproject.toml` | Metadata, dependencies, the `opm.stt` entry point. |
| `readme.md` | The README. `pyproject.toml` names this file, with this case. |
| `docs/` | The documentation pages and `check_examples.py`. |
| `.github/workflows/` | CI. Most jobs call `OpenVoiceOS/gh-automations` at `@dev`. |

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e .
```

A real transcription needs an Azure AI Speech key, a region and network access.
The `__main__` block reads a `jfk.wav` file that the repository does not hold.

## Checks

The repository holds no test files.

| Workflow | What it does on a pull request to `dev` |
|---|---|
| `build_tests.yml` | Builds and installs the package with the `test` extra. It runs no repository tests. |
| `lint.yml` | Runs `ruff check` and `actionlint`. An `actionlint` finding fails the job. A `ruff` finding does not. |
| `opm-check.yml` | Installs the package on Python 3.11 and checks the plugin entry point. |
| `license_check.yml` | Checks the licenses of the dependencies. |
| `pip_audit.yml` | Audits the dependencies for known vulnerabilities. |
| `repo-health.yml` | Checks the repository files. |
| `release-preview.yml` | Shows the next version. |

Local commands:

```bash
ruff check .
python3 docs/check_examples.py
```

No workflow runs `docs/check_examples.py`. Run it after a change to the code or the docs.

## Rules

- Do not edit `version.py`. `release_workflow.yml` publishes an alpha when a pull request merges into `dev`. A merge that changes only documentation publishes no alpha. A `.py` file in `docs/` is not documentation for this rule.
- `publish_stable.yml` publishes the stable release on a push to `master` or `main`.
- `conventional-label.yml` labels each pull request from its title. Use a conventional commit prefix.
- A change to a config key, a default or the request needs the same change in `readme.md` and `docs/`.
