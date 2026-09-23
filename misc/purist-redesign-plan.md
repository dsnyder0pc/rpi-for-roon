# Purist Mode Redesign: Plan

**Status:** draft for review · **Started:** 2026-09-23 · **Touches:** Diretta.md Appendices 3, 4, 8
(and all seven translations), `scripts/purist-mode`, `scripts/purist-mode-webui.py`, the Host
and Target QA checks, `scripts/create-golden-image`.

## 1. Why

Today a "mode" is spread across seven pieces of state on two machines, and only the Web UI
sees all of them. It works out the mode after the fact from the Target's state, which produces
behaviour nobody can predict:

| Observed | Cause |
|---|---|
| `purist-mode --revert` on the Target leaves the link at 10 Mb/s for days (office pair, Sep 21 → 23) | Only the Web UI enforces "10 Mb/s ⇔ Super Purist", and only while a Purist tab is open and idle |
| The same revert with a Purist tab open drops the link to 100 Mb/s and **deletes** the Super Purist selection | The reconciler can't tell a temporary revert from a deliberate one, so it rewrites the intent |
| After a clean shutdown, the Host boots clamped to 10 Mb/s while the UI reads Standard (Sep 8, theater) | `super_purist.flag` is both the UI's selection and the boot policy |
| Standard + "Activate on Boot" reboots into **Purist** | The toggle is one bit on the Target ("go Host-only after boot"), not "keep the current level" as its caption promises |
| A beta user read green **Disable** as "disabled" | The button's colour shows the state but its label shows the action |
| A user wants to switch modes without installing the Web UI | The Super Purist flag, the Host link mask and CycleTime are Web UI-only |
| A user asked why Standard isn't 1 Gb/s, since it's for maintenance | Standard's speed is tied to Purist's through Appendix 8 |

The logic has grown to cover these cases one at a time: `_pending_boot_state()`, a 30-second
settling window, stale-flag reconciliation, and clamps on both ends of the link. The goal is a
model where these cases can't arise, not more code to handle each of them.

## 2. Decisions

1. **Two independent settings**, not one mode:
   * **Link profile**: 10 / 100 / 1000 Mb/s. **Owned by the Host.** It sets the Host's advertise
     mask and, from that, CycleTime and InfoCycle.
   * **Target network**: **Host-only** or **Internet**. **Owned by the Target.** Host-only means
     the Target cannot start any connection to a destination beyond the Host: no DNS, a blackhole
     default route, chronyd stopped. This is the original meaning of "Purist Mode".
2. **Three presets** name the three useful combinations. A preset **includes its boot behaviour**:
   the system always comes back in the preset you last selected.

   | Preset | Link | Target network | Host-only at boot |
   |---|---|---|---|
   | Standard | 1000 | Internet | off |
   | Purist | 100 | Host-only | on |
   | Super Purist | 10 | Host-only | on |

3. **The Activate-on-Boot toggle is removed.** The only reason for it was to make a preset survive
   a reboot, and presets now do that themselves.
4. **The boot window is a phase, not a state.** The link comes up at the preset's speed and never
   moves at boot. The Target uses its Internet access to sync the clock and fetch its licence, then
   goes Host-only. That change only touches nsswitch, a route and chronyd: no link flap, no
   service restart.
5. **Drift is reported, never turned into a new intent.** Only a person selecting a preset or a
   setting changes what is intended.
6. **UI controls are switches and a segmented preset control**, never buttons labelled with the
   action they perform. Colour only reinforces text: every state can be read without it.

## 3. Model

### 3.1 CycleTime depends only on Host facts

| Link | Condition (installation fact) | CycleTime / InfoCycle |
|---|---|---|
| 10 | always | 1800 / 180000 |
| 100 or 1000 | MTU ≥ 9000 (Appendix 9) | 1500 / 150000 |
| 100 or 1000 | MTU 3824 | 1300 / 130000 |
| 100 or 1000 | MTU 2032 | 700 / 70000 |
| 100 or 1000 | MTU 1500, Appendix 6 core isolation configured | 514 / 51400 |
| 100 or 1000 | MTU 1500, Steps 1–8 only | 800 / 80000 |

Inputs are the Host's `end0` MTU and `core_isolation_configured()`. The current fallback,
`_get_current_cycletime() == 514`, reads the function's own earlier output back as an input.
It goes.

### 3.2 Only the Host clamps the link

The Target always advertises every mode (0x03f, as `disable-eee.service` already sets at boot).
The Host advertises 0x002 (10), 0x00a (100) or 0x03f (1000). Autonegotiation settles on the
fastest mode both ends advertise, so the link follows the Host's link profile alone.

Consequences:
* Changing the link profile never touches the Target. `pm-set-link` is retired.
* A Target reboot or a manual command on the Target can't move the link.
* **Must be verified on hardware first** (Phase 0), in particular on RPi4, which may need `ethtool -r`.

### 3.3 Where the settings live

| Setting | Store | Applied at boot by |
|---|---|---|
| Link profile | Host: `/etc/diretta/link` (`10`, `100` or `1000`) | the Host's link unit (today's `set-link-speed.sh`), which also makes sure `setting.inf` matches, before `diretta_alsa` starts |
| Host-only at boot | Target: `purist-mode-auto.service` enabled or disabled | the Target itself, as today |
| Host-only now | Target: `nsswitch.conf.purist-bak` present or absent | — |

`super_purist.flag` goes away. There is no preset file: which preset you're in is worked out
from the two settings, so the two can't disagree with a third copy.

### 3.4 How the status reads

`pm-get-status` reports `host_only` as `on`, `off` or `pending`. Pending means
`purist-mode-auto.service` is still *activating*: it is waiting for the Host and for chronyd.
This replaces the uptime guess in `_pending_boot_state()`.

| Actual state | Panel shows |
|---|---|
| Matches a preset | **Super Purist** |
| `host_only: pending`, and it will match a preset once done | **Super Purist**: Target finishing startup (clock, licence) |
| Anything else | the two settings as they are, e.g. **10 Mb/s · Target: Internet**, plus one-click presets |
| Host link or `setting.inf` differs from the stored link profile | the above plus a drift notice and **Re-apply** |

## 4. Components

### 4.1 Target: small, idempotent tools (Bash)

Explicit "set" commands replace the toggles, so running one twice does no harm and the result
never depends on the state it started from.

| New | Replaces | Does |
|---|---|---|
| `purist-mode on\|off\|status` (the bare call and `--revert` stay as aliases) | `purist-mode` | switches Host-only on or off (renaming the command is an open question, §8) |
| `pm-host-only on\|off\|enforce` | `pm-toggle-mode` | wrapper for the Host's use, allowed by sudoers |
| `pm-host-only-boot on\|off` | `pm-toggle-auto` | enables or disables `purist-mode-auto.service` |
| `pm-get-status` | same | adds `host_only: on/off/pending`, `host_only_at_boot`, `api` (version) |
| — | `pm-set-link` | retired |

When run interactively, `purist-mode` prints one line saying which preset the change leaves the
system in, e.g. "Target network: Internet. The Host's link profile is unchanged (10 Mb/s)." It
informs rather than warns: the state it produces is a legitimate one.

### 4.2 Host: `diretta-mode`, the only thing that changes modes

A single command used by CLI users and the Web UI alike. The Web UI calls it through one
sudoers entry and never reimplements it.

```
diretta-mode status [--json]
diretta-mode preset standard|purist|super-purist
diretta-mode link 10|100|1000
diretta-mode target host-only|internet
diretta-mode apply          # re-applies the stored link profile (drift repair; used at boot)
```

* Changes made with `preset`, `link` or `target` refuse to run while music is playing, unless
  given `--force`.
* `preset` and `target` reach the Target over the existing `purist-app` SSH key. `status` and
  `apply` reach it only if asked for the Target's side. The Web UI's Home page never calls
  anything that reaches the Target.
* Structure: `derive()` (settings + facts → expected link mask, CycleTime and InfoCycle, and the
  preset name), `plan()` (intended vs observed → ordered steps) and `execute()` (runs the steps).
  `derive()` and `plan()` do no I/O and are unit-tested.
* **Language:** Python standard library only, in one file. Python 3 is a base dependency on
  AudioLinux (`python` 3.14.7 is required by gdb, libgpiod and more), so a CLI-only user doesn't
  need the Web UI's virtualenv.

### 4.3 Web UI: a thin client

* The Purist tab gets:
  * a segmented preset control: **[ Standard | Purist | ▣ Super Purist ]**
  * a Target network switch: **Host-only ●○ Internet**
  * a link selector: 10 / 100 / 1000, each showing its CycleTime; 10 notes that it caps playback
    at DSD64 and 32/96
* Every action is `diretta-mode …`; the status comes from `diretta-mode status --json`.
* **Deleted:** `check_and_enforce_host_profile`, `_enforcement_settled`, `_record_state_hold`,
  `_pending_boot_state`, `reconcile_super_purist_flag` and the stale-flag helpers,
  `_sync/_async_hardware_transition`, `get_target_speed`/`get_target_profile`/`get_baseline_link_speed`,
  `/toggle-auto`, and the Activate-on-Boot block.
* **Kept:** the Purist tab is the only page that makes automatic SSH connections to the Target,
  and never while music is playing. An unknown Target MTU counts as agreement. Home renders from
  the in-memory cache.

## 5. Phases

Each phase ends in a working system and can be merged on its own.

### Phase 0: Check the hardware assumptions (no code changes)
* Host-only clamp: with the Target at 0x03f, the Host switches between 0x002, 0x00a and 0x03f in
  both directions, on all four Host→Target board pairs (5→5, 5→4, 4→5, 4→4). Record whether RPi4
  needs `ethtool -r` on either end.
* Boot at 10 Mb/s: the Target syncs its clock and fetches its licence
  (`license_needs_activation: false`) with no help.
* 1 Gb/s Standard with EEE off: stable on both Host boards; the link panel and Info Cycle still
  read correctly.
* **Exit:** a table of results. Any failure reshapes §3.2 before any code is written.

### Phase 1: Target tools
* The new tools from §4.1, installed with the rest of Appendix 3. The `purist-app` user, its key,
  and the sudoers entries **move from Appendix 4 to Appendix 3**, so a CLI-only user gets them
  without installing the Web UI.
* The old tools stay as thin wrappers for one release, so an updated Target still works with an
  older Host.
* **Exit:** the Target QA checks cover the new tools; the old Web UI still works against the new Target.

### Phase 2: Host core
* `diretta-mode` with `derive()`/`plan()`/`execute()` and unit tests (§6.1).
* The Host's link unit reads `/etc/diretta/link` and checks `setting.inf`. It keeps its unit name
  (`limit-speed-100m.service`) so the QA checks and existing installs keep working.
* **Migration** (one-time, idempotent): `super_purist.flag` → `10`; otherwise the Target's
  on-boot state → `100`; otherwise `1000`. Then delete the flag.
* **Exit:** every scenario in §6.3 passes from the CLI alone, with no Web UI installed.

### Phase 3: Web UI
* Rewire the Purist tab to call `diretta-mode` (§4.3). Delete the reconciler and related code.
* The new controls follow Decision 6.
* **Exit:** every scenario in §6.3 passes from the Web UI, and gives the same results as from the CLI.

### Phase 4: QA and image tooling
* `diretta-host-checks.sh` and `diretta-target-checks.sh`: stop checking the flag, check the link
  file and the new tools, and check that the stored profile matches the live link.
* `create-golden-image`: stage detection (`apdx8`) still works.
* `misc/hspc.sh` and `misc/tspc.sh`: show the link profile and `host_only`.

### Phase 5: Docs
* Appendix 3 becomes "Host-only Target network and presets", with the CLI.
* Appendix 4 covers the Web UI only.
* Appendix 8 becomes "Link profiles".
* Re-running each appendix as a whole section is the upgrade path.
* All seven translations change in line-aligned steps, code comments included.

### Phase 6: Release
* The full test matrix on both Host boards, then the next delivery image. Image recipients
  upgrade by reflashing.

## 6. Tests

### 6.1 Unit tests (`derive`, `plan`)
Every link profile × MTU tier × Appendix 6 state → the expected mask, CycleTime and InfoCycle.
Every intended setting × observed state → the expected ordered steps, including "nothing to do".

### 6.2 Hardware matrix
The Phase 0 matrix, repeated with the finished code, plus a reboot into each preset on each
board pair.

### 6.3 Scenario regressions
| # | Scenario | Expected |
|---|---|---|
| 1 | Super Purist; `purist-mode off` on the Target; no tab open | 10 Mb/s · Target: Internet, shown accurately; the link profile is untouched |
| 2 | Same with a Purist tab open for > 60 s | identical to #1 |
| 3 | #1, then `purist-mode on` | Super Purist |
| 4 | Clean shutdown in Super Purist; boot | Super Purist; the link is at 10 Mb/s from the start; "finishing startup" during the window |
| 5 | Select Standard; reboot | Standard (1000, Internet) |
| 6 | Select Purist; reboot | Purist |
| 7 | CLI-only install (no Web UI): each preset, then a reboot | same results as #4–6 |
| 8 | A change while music is playing | refused unless `--force` |
| 9 | The Target unreachable during `preset` | clear error; the stored link profile and the live link are unchanged |

## 7. What gets simpler

* One copy of each setting; no flag that doubles as the boot policy.
* No settling window, no guessing from boot-time uptime, no enforcement cooldown, no stale-flag
  reconciliation.
* Link changes need no SSH; only switching the Target between Host-only and Internet does.
* One implementation for the CLI and the Web UI.

## 8. Open questions

1. **Command names.** Keep `purist-mode` on the Target (familiar, used in the docs), or rename it to
   `host-only`? `diretta-mode` on the Host, or something else?
2. **Store location.** `/etc/diretta/link`, or next to the Web UI's files? It has to exist without
   the Web UI.
3. **Link profiles without Appendix 8.** Offer 1000 only, as today, or make the link profiles part
   of the core and demote Appendix 8 to "why lower speeds help"?
4. **Unit name.** Keep `limit-speed-100m.service` (no churn) or rename it (clearer), with a
   migration step?
5. **The wrappers.** One release, or until the next delivery image?
