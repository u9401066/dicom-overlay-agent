# Verification record — 2026-11-30

This record covers a fresh Windows checkout of `65797b6`: installation, package
updates, packaging, and runs on real public chest X-rays. **It is not evidence of
clinical accuracy.** No vision model was available, so no run measured how well a
model reads images.

Raw results stay in the gitignored `data/eval/` folder. This file leaves out
private endpoint addresses, model paths, and the dataset's signed image URLs.

## Summary

| Area | Before | After |
| --- | --- | --- |
| Install with npm 6 | Failed with an unrelated-looking error | Stops early and says what to install |
| Install after one file lock during pruning | Every later run failed | Retries, then resumes |
| Runtime staging in this checkout | Failed: path was 260 characters (limit 259) | Passed |
| `run-eval.py --mock --require-perfect` | Always failed (exit 4) | Passed |
| OpenAI-compatible endpoint setting | OpenClaw rejected the config | Config is valid |
| Model without declared image input | **Invented readings, no error** | **Gateway refuses to start** |
| Known Python package advisories | 92 (60 in Pillow, which ships in the app) | 0 |
| Automated tests (Windows, Python 3.13) | 1309 passed, 5 failed, 7 skipped | 1351 passed, 0 failed, 5 skipped |

The five failures before the changes happened because OpenClaw was not installed
yet. They passed once it was installed, with no change to the plugin they test.

## Clinical-safety finding: text-only models invented readings

OpenClaw drops the screenshot, without reporting an error, when a model's config
entry does not include `image` in `input`. Leaving `input` out has the same
effect. The model then writes a report about an image it never received.

This was reproduced with the app-managed Gateway, a real text-only model, and two
real X-rays from the dataset below:

| Reference label | Reading produced without seeing the image | Flags |
| --- | --- | --- |
| Normal | `warning`: invented right lower lobe opacity and a possible small effusion | `review_required=true`, `incomplete=true` |
| Pneumonia | `normal`: **missed, and reported that no consolidation was seen** | `review_required=false`, `incomplete=false` |

The run recorded zero errors, and neither saved result said that the image was
missing. Both also invented an image-quality assessment; the missed pneumonia was
described as "diagnostic for routine interpretation". The app's **vision test also reported success** for both unsafe configs.
It sends a 1×1 image and accepts any parsed answer.

What changed:

- `GatewayManager` refuses to start if the config declares the primary model or a
  fallback model without image input. It names the model and explains the fix.
- The OpenAI-compatible profile declares `text` and `image` input. The image then
  reaches the endpoint, and an endpoint that cannot read images returns an error.

The same endpoint was checked again after the change:

| Config | Result |
| --- | --- |
| `input: ["text"]` | Refused to start |
| `input` missing | Refused to start |
| `input: ["text", "image"]` | Started; the endpoint rejected the image and the vision test failed, as it should |

With image input declared, a two-case evaluation recorded both cases as errors
and produced no readings.

**Remaining risk:** the check covers only models that have an entry in the config.
Built-in providers that rely on OpenClaw's own catalogue, such as the default
OpenRouter and Anthropic profiles, are not checked. An endpoint could also accept
an image and ignore it. The vision test should ask the model to read a random
value from the image. Until it does, do not treat "Vision OK" as proof.

## Real dataset example

| Item | Value |
| --- | --- |
| Source | Hugging Face `hf-vision/chest-xray-pneumonia`, `test` split |
| Rows | 0–9 (normal) and 400–409 (pneumonia) |
| Cases | 20 unique images, all decoded with Pillow 13.0.0 |

The split is sorted by label, so `--limit` alone would select only normal images.
This set is small and public, so it cannot support a claim about accuracy. The
Hugging Face dataset API returned an empty licence field, so check the licence
before redistributing anything. No images are included in this repository.

| Run | Cases | Result | What it shows |
| --- | --- | --- | --- |
| Mock, single pass | 20 | 20/20 strict pass | Image loading, schema checks, and scoring work |
| Mock, multi-pass | 20 | 20/20 strict pass; 60 analysis calls, 20 crops | The coarse read and crop steps work |
| Real Gateway, image input declared | 2 | 2 recorded errors, no readings | The image reaches the endpoint and failures are visible |
| Real Gateway, text-only (before the safety check) | 2 | 2 invented readings | The safety problem described above |

**Mock scores are not accuracy.** The mock builds its answers from the reference
labels, so a perfect score is expected.

### Run the example again

```powershell
# Save the rows to a JSON file first. Each row needs image_url, label and row_idx.
# The image URLs expire, so download the images soon after fetching the rows.
uv run python scripts\build-public-cxr-eval.py --rows-from rows.json `
    --min-cases 20 --output data\eval-datasets\public-cxr-balanced20
uv run python scripts\run-eval.py --mock --require-perfect `
    --dataset public-cxr-balanced20
uv run python scripts\run-eval.py --mock --require-perfect `
    --dataset public-cxr-balanced20 --multi-pass --multi-pass-max-targets 2
```

To measure real readings, connect a model that can read images. A llama.cpp server
must load the model's matching `mmproj` file.

## Package updates

- **Python:** every package in `uv.lock` was updated. The minimum Pillow version is
  now 13.0.0 because pip installs, including CI, do not use `uv.lock`. Of the 60
  Pillow advisories, 42 are fixed only in 13.0.0. A repeat `pip-audit` found none.
- **mypy:** the count rose from 47 errors to 90, with either mypy 1.19.1 or 2.4.1.
  Of the new errors, 38 report a missing `arguments` value for `pyqtSignal`. They
  come from the PyQt6 6.12 type stubs; signals worked in a runtime check. CI does
  not run mypy.
- **OpenClaw:** not updated; it stays on 2026.7.1-2. Its vulnerable dependencies are
  pinned by its own `npm-shrinkwrap.json`. `npm audit fix` without `--force` did not
  change the lockfile.

`npm audit --omit=dev` results, using lockfiles only (no packages installed):

| OpenClaw version | Critical | High | Moderate |
| --- | ---: | ---: | ---: |
| 2026.7.1-2 (current) | 1 | 11 | 6 |
| 2026.9.3 | 0 | 5 | 2 |
| 2026.10.34 | – | – | – |
| 2026.11.12 | 0 | 1 | 18 |

No lockfile could be created for 2026.10.34 because of a dependency conflict. No
version tested was free of advisories. An update also needs the Gateway protocol,
image attachment, sign-in, and packaging checks listed in `AGENTS.md`. The binary
release block in [`SECURITY.md`](../SECURITY.md) therefore still applies.

## Packaging

`scripts\build-exe.bat` and its package verifier passed with Python 3.13.12, portable
Node.js 24.18.0, and no UPX compression:

| Part | Size | Limit |
| --- | ---: | ---: |
| Launcher | 4.64 MiB | 50 MiB |
| App, Python, and Qt | 74.39 MiB | 100 MiB |
| OpenClaw runtime | 164.60 MiB | 500 MiB |
| Full package | 327.24 MiB | 650 MiB |

This build used uncommitted changes. It was made before the mock, OpenAI-compatible
profile, and image-input changes, so it is a size and packaging check, not a release
candidate. It does not replace the sizes recorded in `AGENTS.md`, which need a build
from a clean worktree. The opt-in packaged-app tests were not run.

uv 0.9.7 could not find the Python 3.13.12 that the build requires. uv 0.13.10
could.

## Automated tests

After all changes, the CI test command was run locally on Windows with Python 3.13:

**1351 passed, 0 failed, 5 skipped.** The skipped tests need private data, the
opt-in packaged app checks, or the opt-in screen-capture check.

Ruff reported no errors. The three new staging-recovery tests fail with the old
staging script and pass with the new one.

## Known issues not changed here

- The `azure-openai` and `github-copilot-byok` profiles also create configs that
  OpenClaw rejects. They were not changed because neither service was available to
  test.
- Running the Gateway deletes `openclaw-home/memory/main.sqlite`. This empty
  database is tracked by Git even though `.gitignore` covers it.
- No real reading accuracy, real viewer or desktop workflow, or MEETI ECG cases
  were tested.
