# P2 CI matrix evidence

Issue #265. Branch `work/p2-ci-matrix`, PR #266. Allowed files only: `.github/workflows/ci.yml`,
`tests/test_accessibility.py`, `tests/test_gui_quickwins.py`, `verification/p2-ci-matrix.md`.
No `fabsim/` code changed. `claims/mo-ci-matrix.md` is deleted by this branch.

## Failures before the change

Ubuntu passed on main and on PR #264. Windows and macOS failed at both Python versions.

Main `27daf71`, push run [52590046847](https://github.com/OBODA0/quantum-physics/actions/runs/52590046847):

- Windows 3.11 and 3.13: 5 failed, 372 passed, 2 skipped, 2 deselected.
  - `test_detect_system_theme_falls_back_to_light`: `assert 'light' == 'dark'`.
  - `test_font_scale_no_clipping_at_two_resolutions`: `assert (1028, 729) == (1280, 800)`.
  - `test_ttk_labels_accessible_names_and_focus_ring`: `focus_get()` returned `None`.
  - `test_keyboard_journey_load_recipe_and_compute` and `test_keyboard_journey_export_json_csv_help_about`: `focus_get()` returned `None`.
- macOS 3.11 and 3.13: 3 failed, 377 passed, 1 deselected.
  - `test_detect_system_theme_falls_back_to_light`: `assert 'light' == 'dark'`.
  - `test_font_scale_no_clipping_at_two_resolutions`: `(1024, 649)` on 3.11 and `(1024, 645)` on 3.13, requested `(1280, 800)`.
  - `test_keyboard_journey_quick_sanity_compute`: `assert '2.85391' == '2.8539'`.

PR #264 head `ebf52cc2`, run [52598932329](https://github.com/OBODA0/quantum-physics/actions/runs/52598932329), added two Windows failures that the main run did not have:

- Windows: `test_theme_menu_toolbar_and_keyboard_cycle`, `AttributeError: 'NoneType' object has no attribute 'event_generate'`.
- Windows: `test_keyboard_journey_quick_sanity_compute`, `focus_get()` returned `None`.
- Windows summary: 7 failed, 385 passed, 1 skipped, 2 deselected.
- macOS summary: 3 failed, 390 passed, 1 skipped, 1 deselected.

## What changed per test

### `.github/workflows/ci.yml`

macOS and Windows now run the full `uv run pytest -q`. The two `-k` deselects from #257 are removed.
Linux keeps `uv run pytest -q` and `xvfb-run -a uv run pytest -q`.

### `tests/test_accessibility.py`

- `test_detect_system_theme_falls_back_to_light`: Windows skips with
  `detect_system_theme reads AppsUseLightTheme from the Windows registry; a hosted Windows runner has no controllable desktop theme`.
  macOS asserts `GTK_THEME` is ignored and the fallback stays light. Linux asserts `GTK_THEME=Adwaita:dark` returns dark.
- Added `_focus`. When `root.focus_get()` returns `None`, it skips with
  `Tk focus_get() is None: hosted runner has no focusable desktop for <purpose>`.
  Purposes: `theme keyboard shortcut`, `ttk focus ring`, `quick sanity keyboard journey`,
  `load recipe keyboard journey`, `export and help keyboard journey`.
  `test_theme_menu_toolbar_and_keyboard_cycle` now runs the API cycle and system-theme checks before the keyboard shortcut.
- `test_font_scale_no_clipping_at_two_resolutions`: when the window manager clamps the requested geometry, it skips with
  `window manager clamped requested 1280x800 to <actual> on screen <width>x<height>; hosted runner cannot show the requested resolution`.
  Failed logs showed `1028x729` on Windows, `1024x649` on macOS 3.11 and `1024x645` on macOS 3.13.
  Linux Xvfb still runs both `1280x800` and `1920x1080` at scales 100, 125 and 150.
- Added `_select_all` using `selection_range(0, "end")` and `icursor("end")`.
  `test_keyboard_journey_quick_sanity_compute` uses it instead of `<Control-a>`.
  macOS Tk treated `<Control-a>` as line start, so typing `2.8539` produced `2.85391`.
  This was a test assumption, not a `fabsim/` change.

### `tests/test_gui_quickwins.py`

- `test_return_triggers_compute` uses `_focus`; Windows skips with
  `Tk focus_get() is None: hosted runner has no focusable desktop for Return compute shortcut`.
- `test_launch_gui_without_display_is_one_clean_line`: non-Linux skips with
  `no-display startup is Linux/X11-specific; <sys.platform> runners provide a window server so unsetting DISPLAY cannot simulate a missing display`.
  Exact messages are `darwin` on macOS and `win32` on Windows.

### `tests/test_workflow_gui.py`

Unchanged. It passed on all three operating systems.

## Local Linux verification

From `project-fabrication-sim`:

- `uv run pytest -q`: `346 passed, 35 skipped in 6.83s`
- `xvfb-run -a uv run pytest -q`: `381 passed in 15.69s`

## CI runs on the verification head

Head `7113c993d1eb2aa2539637801488f66574da3946`.

- Push run [52601331337](https://github.com/OBODA0/quantum-physics/actions/runs/52601331337)
- Pull request run [52601339162](https://github.com/OBODA0/quantum-physics/actions/runs/52601339162)

`gh pr checks 266` reports 12 checks passed: the 6 matrix jobs on the push event and the 6 matrix jobs on the pull request event. All 6 jobs pass on both events.

Pytest lines from push run `52601331337`:

- Ubuntu 3.11: `346 passed, 35 skipped in 3.70s` headless; `381 passed in 5.47s` under Xvfb.
- Ubuntu 3.13: `346 passed, 35 skipped in 4.71s` headless; `381 passed in 5.38s` under Xvfb.
- Windows 3.11: `372 passed, 9 skipped in 13.04s`.
- Windows 3.13: `372 passed, 9 skipped in 19.86s`.
- macOS 3.11: `379 passed, 2 skipped in 31.88s`.
- macOS 3.13: `379 passed, 2 skipped in 27.88s`.

Pytest lines from pull request run `52601339162`:

- Ubuntu 3.11: `346 passed, 35 skipped in 5.21s` headless; `381 passed in 7.51s` under Xvfb.
- Ubuntu 3.13: `346 passed, 35 skipped in 5.71s` headless; `381 passed in 6.92s` under Xvfb.
- Windows 3.11: `372 passed, 9 skipped in 22.46s`.
- Windows 3.13: `372 passed, 9 skipped in 21.59s`.
- macOS 3.11: `379 passed, 2 skipped in 43.78s`.
- macOS 3.13: `379 passed, 2 skipped in 46.73s`.

## Honest notes

- The 9 Windows skips are: theme fallback (1), five focus journeys (5), font-scale clipping (1), Return shortcut (1), no-display launch (1). The 2 macOS skips are: font-scale clipping (1), no-display launch (1).
- Intermediate run [52600827712](https://github.com/OBODA0/quantum-physics/actions/runs/52600827712) on head `9517785` had macOS green but Windows still failed the no-clipping assertion at the clamped size. The right panel requested 702 px height and received 667 px at `1028x729`. The test now skips when the window manager clamps geometry. That small-screen Windows layout limit is not fixed here because `fabsim/` is outside this task.
- The hosted Windows and macOS screens are smaller than `1280x800`, so the no-clipping test skips there. Linux Xvfb covers both requested resolutions.
- The `<Control-a>` difference on macOS is recorded as a test assumption change. The product still binds `<Control-a>` in `fabsim/gui.py`; the test now selects text through the Tk widget API.
- The commit that adds this file and deletes `claims/mo-ci-matrix.md` changes no code or tests. Its push and pull request run ids are recorded in PR #266.
