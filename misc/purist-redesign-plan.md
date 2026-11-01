# Purist Mode Redesign: Plan

**Status:** draft for review · **Started:** 2026-09-23 · **Touches:** Diretta.md Appendices 3, 4, 8, 10
(and all seven translations), `scripts/purist-mode`, the Target's `menu` wrapper and aliases in
`~/.bashrc`, `scripts/purist-mode-webui.py`, the Host and Target QA checks,
`scripts/create-golden-image`.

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
| In Purist the Target still reaches the Internet by IP: `ping 1.1.1.1` succeeds (office pair, Nov 1) | Since `7f15ff9` (May 25) Purist adds `blackhole default metric 10` as a "high-priority" route, but the lower metric wins, and the gateway route from `end0.network` has metric 0. DNS is off too, so every by-name test fails and the Target looked isolated; nothing tests by IP |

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
7. **Modes are managed from the Host only.** `purist-mode` on the Target is deprecated: it prints
   a message pointing to the Host and changes nothing. It was designed before everything after
   Appendix 5 and most of the Web UI existed, and it can't see the link profile, so it can't tell
   which preset it would leave you in. Nothing is lost as an escape hatch: the Target reaches the
   Internet through the Host (`172.20.0.1`), so with the Host down, a Target-side switch to
   Internet would have nowhere to go anyway.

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
* **Must be verified on hardware first** (the first step of Phase 3), in particular on RPi4, which may need `ethtool -r`.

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

An explicit choice ends the pending phase. Selecting a preset while `purist-mode-auto.service`
is still activating stops that service before applying the preset, so it cannot switch
Host-only on afterwards, and the panel shows the chosen preset instead of "finishing startup".
Today's guess gets this wrong (seen on host2, 2026-10-14). It is set aside only while a
transition is in flight, so after a successful Standard click the next poll showed "Purist"
again until 150 s of uptime had passed. It also reads the auto-start flag as it is now, not as
it was at boot: auto-start had been switched on after boot, so Purist was never coming.

| Actual state | Panel shows |
|---|---|
| Matches a preset | **Super Purist** |
| `host_only: pending`, and it will match a preset once done | **Super Purist**: Target finishing startup (clock, licence) |
| Anything else | the two settings as they are, e.g. **10 Mb/s · Target: Internet**, plus one-click presets |
| Host link or `setting.inf` differs from the stored link profile | the above plus a drift notice and **Re-apply** |

## 4. Components

### 4.1 Target: small, idempotent tools (Bash), driven from the Host

Explicit "set" commands replace the toggles, so running one twice does no harm and the result
never depends on the state it started from. The logic lives in one sourced Bash library, and each
`/usr/local/bin/pm-*` script is a few lines over it. Bash rather than Python, because the code
being moved is already Bash (102 lines, two functions) and so are the `pm-*` scripts: moving it
is a cut and paste, not a rewrite. None of them is meant to be run on the Target by a person
(Decision 7). The Host runs them over SSH, and the Target's own boot units and `menu`
wrapper call them.

| New | Replaces | Does |
|---|---|---|
| `/usr/local/lib/pm-lib.sh` (from `scripts/pm-lib.sh`) | the body of `purist-mode` | a Bash library, sourced and never executed: `activate_mode()` and `revert_mode()` move here from `purist-mode` as Phase 0 left them, plus a `host_only_state()` that reports `on`/`off`/`pending` for `pm-get-status` |
| `pm-host-only on\|off\|enforce` | `pm-toggle-mode` | sources `pm-lib.sh` and calls into it |
| `pm-host-only-boot on\|off` | `pm-toggle-auto` | enables or disables `purist-mode-auto.service` |
| `pm-get-status` | same | adds `host_only: on/off/pending`, `host_only_at_boot`, `api` (version) |
| `purist-mode` (stub) | `purist-mode` | prints the message below and exits 1, whatever its arguments |
| — | `pm-set-link` | retired |
| — | `purist-mode-auto-enable`, `purist-mode-auto-disable` aliases | removed |

The stub:

```
Purist Mode is now managed from the Diretta Host, not the Target.
  Log in to the Host and run the same command there:
    purist-mode status
    purist-mode preset standard|purist|super-purist
  Or use the Purist Mode tab in the Web UI (Appendix 4).
```

It exits 1 so that a script still calling it fails loudly instead of carrying on in the wrong
state. It stays at `/usr/local/bin/purist-mode` because both Appendix 3 detectors test that path
(`diretta-target-checks.sh`, and `create-golden-image`'s `apdx3` stage), so they keep working
unchanged.

What else on the Target changes:
* **Boot units.** `purist-mode-revert-on-boot.service` runs `pm-host-only off` and
  `purist-mode-auto.service` runs `pm-host-only on`, replacing the two `purist-mode` calls.
  Unit names are unchanged.
* **The `menu` wrapper stays.** AudioLinux's `menu` needs the Internet, and the wrapper lifts
  Host-only only while `menu` is open, then restores it. It calls `sudo pm-host-only off/on`
  instead of `purist-mode`. This is the one time the Target changes its own network, and it
  always puts it back.
* **`.bashrc` upgrade.** The existing block is skipped if `menu_wrapper` is already present, so
  re-running Appendix 3 would leave the old wrapper and aliases in place. The new step deletes the
  old block (between marker comments, or up to its closing alias line on existing installs) and
  writes the new one, so re-running the whole appendix is still the upgrade.

### 4.2 Host: `purist-mode`, the only thing that changes modes

It keeps the familiar name: the docs, the Web UI's "Purist Mode" tab and people's habits all
carry over, and the Target's stub only has to say "run it on the Host". In the repo it is
`scripts/purist-mode-host`, installed on the Host as `/usr/local/bin/purist-mode`.
`scripts/purist-mode` stays the Target's file (now the stub), so the URL that the Target QA
check hashes against doesn't change.

A single command used by CLI users and the Web UI alike. The Web UI calls it through one
sudoers entry and never reimplements it.

```
purist-mode status [--json]
purist-mode preset standard|purist|super-purist
purist-mode link 10|100|1000
purist-mode target host-only|internet
purist-mode apply          # re-applies the stored link profile (drift repair; used at boot)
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
* Every action is `purist-mode …`; the status comes from `purist-mode status --json`.
* **Deleted:** `check_and_enforce_host_profile`, `_enforcement_settled`, `_record_state_hold`,
  `_pending_boot_state`, `reconcile_super_purist_flag` and the stale-flag helpers,
  `_sync/_async_hardware_transition`, `get_target_speed`/`get_target_profile`/`get_baseline_link_speed`,
  `/toggle-auto`, and the Activate-on-Boot block.
* **Kept:** the Purist tab is the only page that makes automatic SSH connections to the Target,
  and never while music is playing. An unknown Target MTU counts as agreement. Home renders from
  the in-memory cache.
* **The mode, read-only, while music plays.** Today "Shhhh... Music in Progress" replaces the
  whole Purist tab, so during playback there is no way to check the current mode. A small
  read-only panel above that message shows it, without contacting the Target:
  * **Link profile**: live, from `purist-mode status --json` with the Host's side only
    (`/etc/diretta/link` and the Host link).
  * **Target network**: the last `host_only` the Target reported, from the in-memory cache,
    with the time it was read ("Host-only, as of 19:42"). An empty cache reads "not yet known".
  * **Preset**: worked out from those two by the §3.4 rules. Drift is shown but gets no
    **Re-apply** button: nothing changes while music plays.

  Home stays as it is. Its link panel already shows the speed, and the mode belongs on the
  Purist tab.
* **Don't cache a `pending` answer.** The startup probe asks the Target once, during its boot
  window, which is exactly when `host_only` reads `pending`. Nothing else refreshes that copy
  until someone opens the Purist tab while nothing is playing. Without a fix, the read-only
  panel would say "finishing startup" all evening. So `_answer_is_complete()` also requires
  `host_only` to be `on` or `off`, and the probe keeps its backoff until it is (seconds after
  chronyd syncs). After that, with Decision 7 in place, the saved copy goes stale only while
  AudioLinux's `menu` is open on the Target, or if someone calls `pm-host-only` there directly.
  The "as of" time shows how old it is.

### 4.4 Web UI: the link panel as JSON

Suggested in beta feedback: `GET /api/link` returns the Point-to-Point Link panel's data as
JSON, so people can build their own long-running displays of it, such as a Home Assistant
dashboard covering one or more endpoints.

* **Host-local, like the panel.** It is built from `get_link_info(measure=True)` and never opens
  an SSH connection. Target-sourced fields (`target_mtu`, `target_ether_mtu`) come from the
  Purist tab's cache and are `null` until that tab has been opened since boot. `null` means
  "not known", never zero, and a mismatch flag is false while its input is `null`, as on the panel.
* **Its own schema, not the template's dict.** The panel's dict holds display strings
  (`"42.3"`, `"~151"`, `"96 kHz"`), and publishing it would freeze the template. The API
  returns numbers in named units, flat so that Home Assistant's `json_attributes` can read it
  directly:

  ```json
  {"api": 1, "measured_at": "2026-09-26T14:03:12Z", "age_s": 12,
   "up": true, "speed_mbps": 100, "mtu": 9000, "target_mtu": 9000, "mtu_mismatch": false,
   "target_ether_mtu": 9000, "ether_mtu_split": false,
   "cycle_time_us": 1500, "elected_cycle_us": 1500, "frames_per_cycle": 1,
   "frame_bytes": 8012, "cycle_mismatch": false,
   "info_cycle_ms": 150, "info_measured_ms": 151, "info_rough": false,
   "info_measuring": false, "info_mismatch": false,
   "sent_mbps": 42.3, "sent_percent": 42, "sent_tight": false,
   "dacs_streaming": 1, "playing": "96 kHz", "playing_is_dsd": false,
   "max_dsd": "DSD256", "max_pcm_khz": 384, "pcm_width": 32,
   "playing_over_budget": false, "playing_trial_limited": false}
  ```

  `api` goes up only when a field changes meaning or is removed; adding a field doesn't
  change it. The activation URL is not included: it carries the Target's hardware hash.
* **The mode, as the read-only panel shows it (§4.3), from the same sources:** `link_profile_mbps`
  (live), `host_only` (`"on"`, `"off"`, `"pending"` or `null`), `host_only_as_of` (ISO time, or
  `null`), `preset` (`"standard"`, `"purist"`, `"super-purist"`, or `null` when the two settings
  match no preset) and `link_drift` (bool). Phase 1 ships without them; Phase 2 adds `preset`,
  `host_only` and `host_only_as_of`, and Phase 3 adds `link_profile_mbps` and `link_drift`.
* **One cache shared by all clients: 30 s.** A request within 30 s of the last measurement gets
  that measurement back, with `age_s` and `Cache-Control: max-age=<30 − age>`. Only one
  measurement runs at a time: a request that arrives while one is running waits for its result
  instead of starting a second one. The elected cycle's 5 s memo already covers overlap with the
  panel.
* **Rate limit per client IP: 5 s.** A request less than 5 s after that IP's last *served*
  request gets `429` with `Retry-After` (whole seconds, rounded up) and
  `{"error": "rate_limited", "retry_after_s": N}`. Rejected requests don't restart the clock, so
  a client that honours `Retry-After` always gets through. The table only needs entries from the
  last 5 s, so each request drops the older ones and it stays small.
* **The bargain changes slightly.** Today the Host does no measuring when no browser is open.
  A dashboard polling every 30 s arms the Info Cycle sampler and takes one elected-cycle bracket
  per poll. That costs one measurement per 30 s however many clients there are, and only because
  someone asked for it.
* **Known gaps, reported rather than hidden.** The first measurement after a Web UI restart has
  `info_measured_ms: null`, because the sampler has no baseline yet. It fills in on the next
  measurement 30 s later. Playback starting or stopping can take up to 30 s to show; `age_s` says so.
* No authentication and no CORS, the same as the rest of the Web UI. Home Assistant's `rest`
  integration fetches from the server, so it doesn't need CORS.

## 5. Phases

Each phase is a vertical slice: it changes something a user can see or rely on, compared with
both the current release and the phases before it, and it has its own tests. Any phase can be
merged to `main` on its own. Whether to merge each one or batch several is the author's call.

**Every phase includes** its docs (all seven translations, line-aligned, code comments included),
its QA checks, and any `create-golden-image` and `misc/hspc.sh`/`misc/tspc.sh` changes it needs.
Diretta.md installs scripts from `refs/heads/main`, so a merged script goes live the next time
anyone re-runs an appendix. Docs and QA that lag behind the code are a broken release, not a
later phase. Re-running a whole appendix stays the upgrade path.

**Mixed versions.** Hosts and Targets are upgraded separately, so each phase says what happens
when only one end has been upgraded.

### Phase 0: Host-only blocks the route again
* **Value:** fixes the last row of §1, a regression that is live on `main`: Purist and Super
  Purist promise a Target that cannot reach beyond the Host, and since `7f15ff9` it can. It
  stands alone and needs none of the redesign, so it can go to `main` ahead of Phase 1.
* **First, on hardware** (an hour, no code): find which fix survives what the Target actually
  does. On a Target in Purist, after each of a link-speed change (100 ↔ 10), `networkctl
  reload`, and a cable pull and replug, does `ip route` still send `1.1.1.1` to the blackhole?
  The candidates, in order of preference:
  1. `ip route replace blackhole default` with no metric. It replaces the metric-0 gateway route
     in place. The risk is `systemd-networkd` writing its gateway back over it when the link
     returns. The `--enforce` path the Web UI runs after its own link changes would restore the
     blackhole, but a cable replug has no such hook.
  2. Give the gateway a metric in `end0.network` (`[Route]` with `Gateway=172.20.0.1` and
     `Metric=1024`), so the existing metric-10 blackhole wins without a race. It holds whatever
     networkd does, but it edits every Target's network file: §5 of the guide, Appendix 9's
     rewrite of `end0.network`, and a QA check.
  3. Delete the default route, as before `7f15ff9`. Rejected: that commit left it because
     networkd brought the route back after a link-speed change.
* **Scope:** `scripts/purist-mode`: activate, `--enforce` and revert, with revert deleting the
  blackhole whatever its metric, so a Target moving from the old script to the new one can still
  leave Purist. The "high-priority blackhole route" message and its example in Appendix 3 (and
  the translations) say what the route actually does. A Target QA check that fails if Purist is
  active and `ip route get 1.1.1.1` is not a blackhole. That is the test by IP that would have
  caught this.
* **Depends on:** nothing. The Target alone; the Host and the Web UI are untouched.
* **Mixed versions:** none. Only the Target changes, and its `pm-*` interface stays the same.
* **Tests:** §6.3 #17, on both Target boards, after each of the hardware steps above.

### Phase 1: Link data as JSON
* **Value:** Home Assistant and other long-running dashboards can show the Point-to-Point Link
  panel's data (beta feedback). Nothing today offers this.
* **Scope:** `/api/link` as in §4.4, without the mode fields. Appendix 4 gets a "Link data as
  JSON" subsection with a Home Assistant `rest` example (`scan_interval: 30`). For more than one
  endpoint, address each Host by IP or by a unique hostname: same-image Hosts fight over
  `diretta-host.local`.
* **Depends on:** nothing. Web UI only; the Target is untouched.
* **Tests:** §6.4. A Home Assistant sensor polling every 30 s for a full album on both Host
  boards never gets a 429, and matches the panel in an open browser tab.

### Phase 2: The mode, visible while music plays
* **Value:** during playback the Purist tab shows the current mode instead of only "Shhhh...
  Music in Progress", and `/api/link` reports it. Also fixes a latent fault: a Web UI started
  during the Target's boot window saves the Target's state *before* Host-only switches on, and
  keeps it.
* **Scope:**
  * Target, Appendix 4: `pm-get-status` gains `host_only: on/off/pending` (§3.4). Pending
    means `purist-mode-auto.service` is *activating*. This is an added field, so older Hosts
    ignore it.
  * Web UI: the read-only panel (§4.3), and `_answer_is_complete()` doesn't accept `pending`.
    The mode name is today's, worked out by today's code from the saved status.
    `_pending_boot_state()`'s uptime guess is replaced by `host_only: pending`, and deleted.
  * Web UI: any mode selection while `host_only` is `pending` stops
    `purist-mode-auto.service` first, so the boot cannot override the choice (§3.4).
  * `/api/link` gains `preset`, `host_only` and `host_only_as_of`.
* **Depends on:** Phase 1 for the JSON fields only.
* **Mixed versions:** new Web UI with an old Target (no `host_only`): the answer is saved as
  today, the panel shows it with its "as of" time, and "finishing startup" is never shown.
* **Tests:** §6.3 #10, #12, #16. Unit tests for `_answer_is_complete()` with each `host_only` value.

### Phase 3: The Host owns the link speed
* **Value:** fixes the first three rows of §1. The link can no longer be left at the wrong speed
  by a Target command, a reboot or an open tab, and the Super Purist selection can't be deleted.
  Standard runs at 1 Gb/s. CLI users can set the link speed without the Web UI.
* **First, on hardware** (half a day, no code): the Host alone clamps the link with the Target
  at 0x03f, in both directions, on all four board pairs (5→5, 5→4, 4→5, 4→4), noting whether
  RPi4 needs `ethtool -r`. A Target booting at 10 Mb/s syncs its clock and fetches its licence
  without help. 1 Gb/s with EEE off is stable on both Host boards, and the link panel and Info
  Cycle still read correctly. Any failure reshapes §3.2 before code is written.
* **Scope:**
  * Host: `/etc/diretta/link`, and the link unit reads it and makes `setting.inf` match (§3.3).
    `purist-mode status|link|apply` with `derive()`/`plan()`/`execute()` (§4.2). CycleTime from
    Host facts only (§3.1).
  * Migration (one-time, idempotent): `super_purist.flag` → `10`; otherwise the Target's
    on-boot state → `100`; otherwise `1000`. Then delete the flag.
  * Target, Appendix 8: stop clamping. Re-running it removes `/etc/diretta-100m` and leaves the
    Target advertising 0x03f. `pm-set-link` is retired.
  * Web UI: the three existing buttons call `purist-mode link` for the speed and the existing
    Target tools for Host-only. Delete `check_and_enforce_host_profile`,
    `_enforcement_settled`, `_record_state_hold`, `reconcile_super_purist_flag` and the stale-flag
    helpers, `_sync/_async_hardware_transition`, and
    `get_target_speed`/`get_target_profile`/`get_baseline_link_speed`. Activate-on-Boot stays
    for now: it still controls only the Target's Host-only at boot.
  * `/api/link` gains `link_profile_mbps` and `link_drift`.
  * QA: the Host checks the link file and that the live link matches it, and stops checking the
    flag. The Target's `apdx8` detector (`/etc/diretta-100m`) follows what the hardware check
    decides.
  * Decide open questions 2, 3 and 4 before starting.
* **Mixed versions:** new Host, Target not yet re-run through Appendix 8: the Target still
  clamps, so Standard reads 100 Mb/s. The Host can see this locally in the link partner's
  advertised modes, and `status` reports drift naming the Target and the appendix to re-run.
  Old Host, new Target: the old Host still clamps its own end, which is enough.
* **Tests:** §6.1 (link half). §6.3 #1 and #2 with `purist-mode --revert` on the Target (the
  original office bug), #13, #14. The hardware matrix (§6.2) for link changes and a reboot at each
  speed.

### Phase 4: Presets from the Host, CLI included
* **Value:** a preset includes its boot behaviour, so Standard + Activate-on-Boot no longer
  reboots into Purist (§1 row 4). A CLI-only user can switch between all three presets with no
  Web UI installed (§1 row 6).
* **Scope:**
  * Target, Appendix 3: `pm-lib.sh`, `pm-host-only`, `pm-host-only-boot`, `pm-get-status`'s
    `host_only_at_boot` and `api` (§4.1). The boot units and the `menu` wrapper call
    `pm-host-only`. `purist-mode` on the Target still works, as a thin wrapper over the
    library. Its changes now show up on the Host as drift (Decision 5).
  * The `purist-app` user, its key and the sudoers entries move from Appendix 4 to Appendix 3.
    Appendix 4 needs a new marker for `create-golden-image`'s `apdx4` detector, since
    `purist-app:` in `/etc/passwd` no longer means Appendix 4.
  * Host: `purist-mode preset|target`, the §3.4 status rules, and the refusal while music plays.
  * Web UI: the buttons call `purist-mode preset`. The Activate-on-Boot block and `/toggle-auto`
    are deleted.
  * `pm-toggle-mode` and `pm-toggle-auto` stay as wrappers (open question 5).
* **Depends on:** Phase 3.
* **Mixed versions:** new Host, old Target (no `api` in `pm-get-status`): `preset` and `target`
  refuse, naming Appendix 3 to re-run on the Target; `link` still works. Old Host, new Target: the
  wrappers keep the old Web UI working.
* **Tests:** §6.1 (full). §6.3 #1–#9. The hardware matrix, with a reboot into each preset on each
  board pair.

### Phase 5: Controls that say what they are
* **Value:** fixes §1 row 5. The Purist tab shows state, not verbs: the segmented preset
  control, the Host-only/Internet switch, and the link selector showing each speed's CycleTime
  (Decision 6, §4.3).
* **Depends on:** Phase 4. Web UI only.
* **Tests:** every §6.3 scenario gives the same result from the Web UI as from the CLI. Each
  state reads correctly in greyscale.

### Phase 6: One place to manage modes
* **Value:** the Target can no longer be switched behind the Host's back by the command the old
  docs taught. Mode management lives on the Host alone (Decision 7), and a guide build no longer
  needs the undocumented `purist-mode-auto-disable` step.
* **Scope:**
  * `purist-mode` on the Target becomes the stub (§4.1). The two aliases go, and the Appendix 3
    `.bashrc` step replaces the old block instead of skipping it.
  * Appendix 3 leaves the system in Standard, and choosing a preset becomes the last step of the
    build (open question 6). Appendix 3's manual-control section moves to the Host, and its
    "only on the Target" warning goes. Appendix 10's checkpoint uses the Host command.
  * QA: each machine hashes its `/usr/local/bin/purist-mode` against its own source
    (`scripts/purist-mode-host` or `scripts/purist-mode`). That catches the wrong file installed
    on the wrong machine. The Target check fails if `~/.bashrc` still holds the old aliases.
* **Depends on:** Phase 4, since the stub points to a Host command that must already exist.
* **Tests:** §6.3 #3a, #3b, #15.

### Delivery image
Built from whatever phases are on `main`, after the full test matrix on both Host boards.
Image recipients upgrade by reflashing.

## 6. Tests

### 6.1 Unit tests (`derive`, `plan`)
Every link profile × MTU tier × Appendix 6 state → the expected mask, CycleTime and InfoCycle.
Every intended setting × observed state → the expected ordered steps, including "nothing to do".

### 6.2 Hardware matrix
Phase 3's hardware checks, repeated at the end of Phases 3 and 4 and before a delivery image,
plus a reboot into each preset on each board pair.

### 6.3 Scenario regressions
The Phase column says which phase first has to pass the scenario. Every later phase must still pass it.

| # | Phase | Scenario | Expected |
|---|---|---|---|
| 1 | 3 | Super Purist; the Target leaves Host-only from outside the Host (`purist-mode --revert` until Phase 6, then `sudo pm-host-only off`); no tab open | 10 Mb/s · Target: Internet, shown accurately; the link profile is untouched |
| 2 | 3 | Same with a Purist tab open for > 60 s | identical to #1; nothing is rewritten |
| 3 | 4 | #1, then `purist-mode target host-only` on the Host | Super Purist |
| 3a | 6 | `purist-mode`, `purist-mode --revert` and `purist-mode on` on the Target | each prints the Host message and exits 1; `pm-get-status` is unchanged |
| 3b | 4 | Super Purist; AudioLinux `menu` on the Target, then exit it | Internet while the menu is open, Host-only again after; the link profile is untouched |
| 4 | 4 | Clean shutdown in Super Purist; boot | Super Purist; the link is at 10 Mb/s from the start; "finishing startup" during the window |
| 5 | 4 | Select Standard; reboot | Standard (1000, Internet) |
| 6 | 4 | Select Purist; reboot | Purist |
| 7 | 4 | CLI-only install (no Web UI): each preset, then a reboot | same results as #4–6 |
| 8 | 4 | A change while music is playing | refused unless `--force` |
| 9 | 4 | The Target unreachable during `preset` | clear error; the stored link profile and the live link are unchanged |
| 10 | 2 | Boot in Super Purist; start music before opening any page; open the Purist tab | the read-only panel shows **Super Purist**, Host-only as of a time after the boot window (not "finishing startup"); no SSH to the Target during playback |
| 11 | 4 | #10, then `sudo pm-host-only off` on the Target | the panel still shows the earlier reading, with its "as of" time; after the music stops, the tab shows **10 Mb/s · Target: Internet** |
| 12 | 2 | Web UI restarted while music is playing | the read-only panel shows the live link speed and "Target network: not yet known" |
| 13 | 3 | Upgraded Host, Target not yet re-run through Appendix 8; select Standard | link at 100; drift reported, naming the Target and Appendix 8; re-running Appendix 8 on the Target brings the link to 1000 without touching the Host |
| 14 | 3 | Upgrade a Host that has `super_purist.flag`; then run the migration again | `/etc/diretta/link` reads `10`, the flag is gone, the link stays at 10 Mb/s through a reboot; the second run changes nothing |
| 15 | 6 | Follow the guide from Appendix 3 to Appendix 9 with no extra steps | the Target stays on the Internet throughout, and every QA script passes |
| 16 | 2 | Boot in Purist; select Standard while the Target is still finishing startup | **Standard** at once and on every later poll; Host-only never switches on afterwards |
| 17 | 0 | Purist, then Super Purist (a link-speed change), then a cable pull and replug; from the Target each time, `ping -c1 -W2 1.1.1.1` and `ping -c1 172.20.0.1` | 1.1.1.1 unreachable and the Host reachable in every state, and music keeps playing; after Standard, 1.1.1.1 is reachable again |

### 6.4 Link endpoint (`/api/link`)
Written against an injected clock and a stubbed `get_link_info`, so no timing runs for real:
* First request → a fresh measurement, `age_s: 0`.
* Same IP at +4.9 s → 429, `Retry-After: 1`; at +5 s → 200, cached, `age_s: 5`.
* Same IP at +1 s, +2 s, +3 s (all rejected), then +5 s → 200 (rejections don't restart the clock).
* Another IP at +1 s → 200, the same cached measurement.
* +30 s → a fresh measurement.
* Two requests while a measurement is running → one call to `get_link_info`.
* Target cache empty → `target_mtu: null`, `mtu_mismatch: false`.
* No SSH: `get_status_from_target` is patched to fail the test if it is called.

## 7. What gets simpler

* One copy of each setting; no flag that doubles as the boot policy.
* No settling window, no guessing from boot-time uptime, no enforcement cooldown, no stale-flag
  reconciliation.
* Link changes need no SSH; only switching the Target between Host-only and Internet does.
* One implementation for the CLI and the Web UI.

## 8. Open questions

0. **Which blackhole fix (Phase 0).** Settled by Phase 0's hardware check, not by argument:
   whichever candidate keeps #17 passing through a cable replug without the Web UI.

1. ~~**Host command name.**~~ Decided 2026-09-26: `purist-mode` on the Host (§4.2).
2. **Store location.** `/etc/diretta/link`, or next to the Web UI's files? It has to exist without
   the Web UI.
3. **Link profiles without Appendix 8.** Offer 1000 only, as today, or make the link profiles part
   of the core and demote Appendix 8 to "why lower speeds help"?
4. **Unit name.** Keep `limit-speed-100m.service` (no churn) or rename it (clearer), with a
   migration step?
5. **The wrappers.** One release, or until the next delivery image?
6. **Where a guide build leaves you after Appendix 3.** Appendix 3 enables `purist-mode-auto`
   (Diretta.md Step 2), so a Target built by following the guide boots into Purist from then on.
   The rest of the build needs the Internet (later appendices, the QA scripts), which is why the
   author runs `purist-mode-auto-disable` straight after Appendix 3. That step isn't documented.
   Delivery images are unaffected: `prepare_system` disables the unit for shipping, so they boot
   into Standard. Proposal: Appendix 3 leaves the system in **Standard**, and choosing a preset
   becomes the last step of the build (after Appendix 9). That makes the author's habit the
   documented path and matches the images.
7. **Hosts that don't use the ALSA bridge.** Raised 2026-11-01 while testing slim2diretta (a
   Slimproto player that links the Diretta Host SDK and replaces Roon Bridge + `syncAlsa`) on the
   office pair. The author has not decided to support it; the question is whether the Point-to-
   Point Link panel and `/api/link` should still read correctly for such a Host. What broke:
   * **No current PCM rate.** The live format comes from the Host's ALSA bridge card, which
     slim2diretta never opens. Home never contacts the Target (only the Purist tab may SSH to it),
     so the Target's `hw_params` is out. The link itself can answer: the audio byte rate maps to
     a format (the table `analyze_benchmark.py` uses), but only once sample width is known, since
     Roon sends Squeezebox players 24-bit and RAAT 32-bit, and some 24- and 32-bit rates collide.
     DoP arrives as 24-bit PCM at 176.4 kHz and would read as PCM.
   * **Elected cycle read 1829 µs against 1800.** The raw counters gave 1799.2 µs; the panel's
     remembered clean frame had latched about 1956 B against a true 1924.5 B, apparently from the
     larger frames at stream start, and only falls on a large drop. Same family as the deferred
     elected-cycle false red after a track-change burst; any fix there should cover this too.
   * Frame size and link use read correctly.
   If supported, it also needs slim2diretta's options derived from `setting.inf` (CycleTime,
   InfoCycle, FlexCycle→`fixauto`, ThredMode, CpuSend, CpuOther) and its real-time priority at
   10, not the menu's 80: at FIFO 80 it starved core 2 and deadlocked the Host when TCP crossed
   the link during playback. Study data: `~/slim2diretta-study/`.
