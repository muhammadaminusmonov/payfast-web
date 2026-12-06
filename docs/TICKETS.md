# Week 7 ticket log: GitHub Actions and the CI pipeline

Unit 4 (DevOps), Practical Tasks A and B. Each line: the run link, then what I saw.

## Practical A: GitHub Actions basics (`hello.yml`)

| Ticket | Run | What I saw |
|---|---|---|
| PF-701 First workflow | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640271243) | Green. Log: `Hello from muhammadaminusmonov`, `nproc` = 4, `Mem: 15Gi`. |
| PF-702 Triggers | [manual](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640351666), [PR #1](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640364720) | Manual run printed `On call: Muhammadamin`; PR run printed `started by: pull_request` and appeared on the PR's Checks tab. Schedule `17 6 * * 1-5` = 06:17 UTC = 11:17 Tashkent. |
| PF-703 Jobs that depend on each other | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640490891) | Graph: `greet` → `report`. Summary said `Files: 0` (`fatal: not a git repository`): the `report` job had no checkout, and every job starts on an empty machine. |
| PF-704 Marketplace actions | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640560809) | With `actions/checkout` and `actions/setup-python`: CPython 3.12.16, summary shows the Python line and `Files: 14`. |
| PF-705 Conditions and safe expressions | [main](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640812384), [PR with exit 1](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640829957), [PR without](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640919334) | On main both PR-only steps were skipped. With `exit 1` the `failure()` step ran. On the PR the title `x"; echo injected; echo "` was printed as plain text through `env:`; the injected command did not run. |
| INC-706 Red run at 17:50 | [red 1](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641026167), [red 2](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641072955), [green](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641142439) | Error 1: `Unable to resolve action actions/setup-python@v77`. Error 2: `The version '3.1' with architecture 'x64' was not found`. Debug re-run of red 2 shows `Semantic version spec of 3.1 is 3.1`. Quoting `"3.10"` fixed it; then back to `"3.12"`. |
| SEC-707 Trust in other people's code | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641259127) | `permissions: contents: read`; actions pinned to full commit SHAs (checkout v7.0.1, setup-python v7.1.0, upload-artifact v7.0.2); `.github/dependabot.yml` for github-actions and pip; Dependabot alerts on. |

Side note: one of my own pushes ([run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47640689086)) was *Invalid workflow file*: an unquoted `echo "PR title: $TITLE"` has a colon that YAML reads as a key. Fixed by using a `run: |` block.

### Checkpoint A
1. **b**: the job has no checkout; each job starts empty.
2. **b**: `env: BRANCH: ${{ github.head_ref }}`, then `echo "$BRANCH"`.
3. **b**: a tag can be moved to other code; a SHA cannot.

## Practical B: the CI pipeline (`ci.yml`)

| Ticket | Run | What I saw |
|---|---|---|
| PF-711 Tests on my machine | local | `pytest -m "not integration"`: 2 passed, 2 deselected. Throwaway PostgreSQL 16, then `pytest -m integration`: 2 passed, 2 deselected. (Port 5433 was already used on my machine, so I used 55433.) |
| PF-712 Lint job, first red | [red](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641324124), [green](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641372294) | `F401 \`pytest\` imported but unused` in `tests/test_app.py`; fixed with `ruff check --fix .`. |
| PF-713 Unit tests and a report | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641443072) | `lint` → `test`. Downloaded `unit-report`; `unit.xml` has one `<testcase>` per test. |
| PF-714 A real database in CI | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641532433) | *Initialize containers*: waits until `postgres service is healthy`, then `2 passed, 2 deselected`. `DB_HOST` is `localhost` because the service port is mapped onto the runner; in Compose the app reaches the database by its service name `db`. |
| BUG-715 Negative payments | [PR #3](https://github.com/muhammadaminusmonov/payfast-web/pull/3): [red](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641705656), [green](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641796777) | Test first: `10 failed, 2 passed` (no `parse_amount` yet; the -500 request went straight to the database). After the fix: 12 passed, merged. By hand: `-500` → 400 `amount must be greater than 0`, `"abc"` → 400 `amount must be a number`, `150000` → 201. |
| PF-716 Matrix and cache | [before](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47641951706), [cache filled](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47642173786), [warm cache](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47642320521) | Tests on 3.12, 3.13, 3.14, one report per version. pip install time, see below. |
| PF-717 Build once | [run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47642535021) | All six jobs green. Artifact `payfast-web-image` (49.8 MB). |
| INC-718 Protect main | [PR #4](https://github.com/muhammadaminusmonov/payfast-web/pull/4) ([red run](https://github.com/muhammadaminusmonov/payfast-web/actions/runs/47662328632)) | Rule added. Direct push rejected (\`GH006\`, *Changes must be made through a pull request*, *6 of 6 required status checks are expected*). PR #4 with a failing test: merge refused, *the base branch policy prohibits the merge*. The CI badge was added through a PR. |

### PF-716: pip install time before and after the cache

Measured from the log timestamps of the *pip install* step.

| Job | Before cache | With warm cache |
|---|---|---|
| lint | 8.4 s | 2.2 s |
| test (3.12) | 6.7 s | 4.5 s |
| integration | 6.3 s | 4.3 s |

The warm run log shows `Cache restored successfully` in all five jobs.

## Incident notes

**INC-706: red run at 17:50**
- What broke: the `hello` workflow on `main` went red after a teammate changed `setup-python` "to test an older Python" and pushed straight to `main`.
- Root cause: `actions/setup-python@v77` does not exist, and unquoted `3.10` in YAML is the number 3.1.
- Prevention: always quote versions, pin actions to a commit SHA, and never push straight to `main` (protection rule, INC-718).

**INC-718: protect main**
- What happened: a "small fix" was pushed straight to `main` on Friday 17:55; `main` went red and Monday's release was blocked.
- Root cause: `main` had no protection rule and no required checks, so anyone could push untested code.
- Prevention: a protection rule on `main`: pull request required; checks `lint`, `test (3.12)`, `test (3.13)`, `test (3.14)`, `integration`, `build` must pass; no bypass, admins included. A direct push now fails with `GH006: Protected branch update failed`.

## Exit questions
1. Every job runs on a new, empty machine, so it has no code until it checks it out.
2. Unquoted `3.10` is read by YAML as the number 3.1, which is a different (non-existent) Python.
3. So the exact file we tested is the file we ship; rebuilding later could give a different image.
4. The protection rule: `main` only accepts a pull request whose six required checks are green.
