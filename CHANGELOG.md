# Blue Connect Local - Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.4.1] — 2026-12-30

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- **Access code masked**: the access code input now uses a password selector (`TextSelectorType.PASSWORD`) in setup, re-authentication, reconfiguration, and options forms instead of plain text.
- **Reconfigure device replacement**: changing the MAC address now migrates the entry's entity `unique_id`s and the device's Bluetooth identifiers/connections (preserving entity IDs, history, and automations), and updates or clears the old probe's `device_type` and `has_conductivity` traits.
- **Bluetooth discovery conflict**: adding or reconfiguring to a probe with a pending Bluetooth discovery flow no longer aborts with `already_in_progress`.

### 🧰 Maintenance
- Added `reconfigure_successful` abort message in `strings.json` and all 19 translations.
- Added `categories` and `connectivity` metadata to `manifest.json`.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.4.0] — 2026-11-14

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

High-resolution pH (the official app shows 0.1), ORP calibration, and calibrations you can send to the probe from Home Assistant.

### ⚠️ Before updating
- **ORP options are cleared.** The integration's ORP calibration used to be added on top of an ORP the probe had already corrected. It is now empty by default and applied to the raw potential, so **values saved by a previous version are removed**: enter them again if needed.
- **Raw ORP and raw pH change meaning.** `orp_raw` becomes **Probe-Calibrated ORP** (`orp_probe_calibrated`, same history and entity_id); the real electrode potential is the new **Raw ORP (mV)**. `ph_raw` is now the electrode potential read as a pH (pH 7 at 0 mV, 59.16 mV per pH unit) and its former value moves to **Probe-Calibrated pH**, so the history of `ph_raw` mixes both meanings up to this version.
- **Access code needed for the electrode potential** (ZODIAC, Active Mode). Without it, Raw pH is unavailable (on a Blue Connect Plus, the former value is in *Probe-Calibrated pH*) and the probe's ORP is shown.

### ✨ New features
- **High-resolution pH (2 decimals)**, not available in the official app (which shows 0.1), on ZODIAC probes in Active Mode: each analysis also reads the electrode potential and converts it with a two-point calibration (the probe's or yours), without the probe's rounding to 0.1. Falls back to 0.1 when the last frame is passive, unusable or outside 0-14. New `source`, `resolution` and `calibration_source` attributes.
- **ORP calibration, like the pH** (ZODIAC, access code): the *ORP* is the raw potential plus the calibration in use. New `calibration_source` attribute.
- **Your own calibrations** (*Options > Probes Calibration*), empty by default and taking priority over the probe's: pH from the mV read by **Raw pH (mV)** in pH 4 and pH 7 buffers; ORP from the mV read by **Raw ORP (mV)** in a reference solution and that solution's mV. Both values, or none.
- **Calibrate the probe from Home Assistant**: the **Send the calibrations to the Blue Connect** tick box (access code, not on Blueriiot probes) writes your pH and/or ORP points and their date into the probe, like the official app, but only what is filled in and changed since the last successful sending. It also changes what the probe's own alert thresholds refer to.
- **Abnormal calibration warning** (*Settings > Repairs*, never blocking): ORP gap above 100 mV, pH slope outside 50-63 mV/pH or offset at pH 7 beyond ±60 mV. Generic rules of thumb, not a Blue Connect specification.
- **Repair suggestion** to ignore the probe's passive analyses, which replace the 2-decimal pH with a 0.1 one.
- **Five diagnostic sensors**, disabled by default (ZODIAC, access code): **Raw pH (mV)**, **Blue Connect pH calibration**, **Raw ORP (mV)**, **Blue Connect ORP calibration**, **Last ORP Calibration**.

### 🔄 Changes
- Technical diagnostic sensors (*Calculated Frame*, *Electric Frame*, *Battery ADC*, *Cloud ID / SN*, *Accelerometer*, *Calculated Frame Type*) are disabled by default on new installations.
- Setup: with an access code, passive analyses are off by default (existing installations unchanged).
- Options: removing the access code turns the passive analyses back on, as during setup (without a code they are the only source of measurements).
- Probes Calibration form reorganized (mV calibration first, by pH value in a collapsed section); the tick box is now *Send the calibrations to the Blue Connect* (`calib_push`, never stored).
- With an access code, each ZODIAC analysis also reads the probe's pH calibration date (skipped with your own mV calibration and the *Blue Connect pH calibration* sensor off).
- The *pH* sensor no longer forces 2 decimals: 7.20 now shows as 7.2.
- Translations updated in every language.

### 📚 Documentation
- Calibration Guide (EN/FR) rewritten; README (EN/FR): *High-resolution pH* section and installation via the Home Assistant 2026.11 Marketplace (HACS steps kept, folded). In French, ORP is now the only term used (Redox only in parentheses).

### 🧰 Maintenance
- Tests: 786 (565 before), 100 % coverage, on Home Assistant 2026.10.4 with Python 3.14.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.3.1] — 2026-11-05

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- **Blue Connect Plus: an 8-character access key is now accepted** ([#6](https://github.com/Adrien40/ha-blue-connect-local/issues/6)). Version 1.3.0 required exactly 9 characters. On a Plus, the key is the *Access key* shown in the Blueriiot app.

### ✨ Improvements
- Access code length checked per probe family: 9 characters for ZODIAC, 8 or 9 for Blueriiot (Blue Connect Plus), either one when the family is unknown. Applies to the setup, re-authentication, reconfiguration and options forms.
- Shorter, more precise form hints and error messages, in all supported languages.

### 📚 Documentation
- New **dashboard example** page ([EN](docs/dashboard_example.md) / [FR](docs/dashboard_example.fr.md)): the YAML of the dashboard shown in the README.

### 🧰 Maintenance
- Tests: 565 (514 before), 100 % coverage, run on Home Assistant 2026.10.2 with Python 3.14.

### 🙏 Acknowledgements
- Thanks to [@tomvleminckx-cmd](https://github.com/tomvleminckx-cmd) for his report ([#6](https://github.com/Adrien40/ha-blue-connect-local/issues/6)) and for testing on his Blue Connect Plus.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.3.0] — 2026-10-16

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- **Blueriiot support (Blue Connect Plus)**: the profile is detected on each connection and the probe is decoded like a ZODIAC one (temperature, pH, ORP, conductivity, salinity, battery). Active Mode only (access code required).
- **Automatic discovery** of Blueriiot probes whose Bluetooth name starts with `B20`, shown as *Blue Connect Plus* by Blueriiot.
- **Hardware and firmware versions** in the device card, and **4 new diagnostic sensors**, disabled by default (ZODIAC): *Probe Serial Number*, *First Connection*, *Probe Replacement Date* and *Last pH Calibration*.
- Translations in all supported languages.

### 🛡️ ZODIAC safety
- ZODIAC probes keep the same Bluetooth sequence as in 1.2.0 up to the measurement. After it, up to 7 diagnostic reads are added (2 on every analysis, the others only once), so the connection lasts slightly longer. The ZODIAC-only sensors are *unavailable* on Blueriiot probes.

### 🐛 Bug fixes
- The *Battery ADC* sensor no longer shows `0` after the derived values are recomputed.

### ⚠️ Known limits
- I could not validate Blueriiot support on real hardware (tested by a contributor on a Blue Connect Plus, firmware 2.3.0). No serial number, SKU or floating status, and a wrong access code ends with a timeout.
- Behind an **ESPHome Bluetooth proxy**, the new diagnostic sensors stay *unknown* unless the proxy is set up (`CONFIG_BT_GATTC_MAX_CACHE_CHAR: "200"` and `cache_services: false`): see the README.

### 🧰 Maintenance
- Diagnostics also redact the probe serial number, like the device serial number.
- Typing: `mypy --strict` passes again with Home Assistant 2026.10 (forms now typed with `probatio`), with no change in behaviour.
- The GATT table received from the probe is logged at debug level. Tests added for Blueriiot and for the diagnostic reads.

### 🙏 Acknowledgements
- Thanks to [@vinzgithub](https://github.com/vinzgithub), contributor, for his pull request [#5](https://github.com/Adrien40/ha-blue-connect-local/pull/5) (leads on the Blueriiot protocol) and for testing on his Blue Connect Plus.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.2.0] — 2026-09-29

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

This release is all about robustness: Bluetooth retry, shutdown and re-authentication issues are fixed, a **Raw ORP** diagnostic sensor joins the raw pH one, and the test suite grew from 40 to ~400 tests.

### 🚨 Breaking changes
- **Home Assistant 2026.3.0 or newer** (`hacs.json`), the first release shipped with Python 3.14. Tests pass on 2026.3.0 and 2026.9.4.

### ✨ New features
- **Raw ORP** diagnostic sensor (mV), next to the existing raw pH: the probe value *before* any
  offset, to calibrate on a reference solution.

### 🧂 Note on chlorine
- No chlorine estimate, on purpose: ORP is an oxidising strength, not a concentration, so a chlorine value derived from it would look precise but be wrong. The **CyA** entity and the **treatment type** are kept, but no calculated value depends on them yet.

### 🐛 Bug fixes
- **Re-authentication and reconfiguration ignored the new access code**: the options (which take priority) and a copy in local storage kept the old one, so the repair prompt came back. The new code is now used, is no longer stored in local storage, and re-authentication validates its format (9 alphanumeric characters).
- The **Analysis Interval** and **CyA (Stabilizer)** entities kept showing their old value after a change in **Configure**, although the new value was already in use; they now follow the value actually used.
- Invalid BLE frames were retried forever: the retry counter was reset before decoding, so the "unreachable" state was never reached.
- Coordinator shutdown: `async_shutdown` now calls the parent implementation and is idempotent, and the first analysis timer (2 s after startup) is cancelled on unload.
- `validate_calibration` no longer raises on a non-numeric ORP, offset, CyA or interval value.
- A degenerate pH calibration (points too close together) no longer returns a silently wrong value: the pH falls back to the raw pH with a logged warning.
- A device seen only by a scanner that cannot connect to it (`connectable=False`) is no longer treated as missing.
- The **New Analysis** button handles any unexpected error cleanly instead of leaving an unhandled background-task traceback.
- Dropped notifications (queue full) are now logged at debug level.
- The BLE signal lost / found events are now logged once per transition at info level (previously not logged), so an outage is visible in the log without being repeated on every retry.

### 🛡️ Hardening
- **Diagnostics** now also redact the serial number, the Cloud ID and the entry title (built from the BLE name, which may include part of the MAC address), so a downloaded diagnostics file can be attached to a public issue safely. The SKU stays visible for support. The reported options are now the values actually in use (a value changed from an entity used to be missing there).
- A computed pH outside 0-14 becomes *unknown* instead of being displayed.
- Langelier index and equilibrium pH reject NaN/inf inputs.

### 🧰 Maintenance
- Field descriptions (`data_description`) added to the re-authentication, reconfiguration, setup and options forms (MAC address, calibration, synchronization, treatment, CyA), in all 19 languages.
- The coordinator receives its `config_entry` explicitly; BLE pauses are named constants; a compatibility helper replaces the deprecated `device_registry.async_get_device`, so the code works on both 2026.3.0 and 2026.9.4.
- Test suite grown from 40 to ~400 tests, with 100 % coverage: simulated Bluetooth, coordinator, config/options flow, migration chain 1.1 → 1.4, entities, translations, property-based tests.
- CI: pytest + coverage workflow (Python 3.14, 95 % minimum), `mypy --strict` as its own *Typing* workflow, explicit ruff / pytest configuration in `pyproject.toml`, `requirements_test.txt`.
- Code style (ruff) and Python 3.14 syntax: `TimeoutError`, `except A, B:`.
- The manifest declares the `platinum` quality scale, with tests keeping it consistent.

### 📚 Documentation
- `README.md` / `README.fr.md`: minimum Home Assistant version, raw ORP, new *Scheduled Analyses* section, missing entities in the table, and license / CI / quality scale badges.
- `calibration_help.md` / `calibration_help.fr.md`: proper English version of the guide, language links, and link from the README.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.1.1] — 2026-08-27

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- **Instant invalid access code detection**: the auth status is read directly from the probe, so *Invalid access code* is reported within seconds instead of after the ~2×60 s timeout (with a 0.5 s confirmation re-read to avoid false positives on high-latency BLE proxies). New `auth_failed` state on the Bluetooth Status sensor.
- **Blue Connect Silver**: the Conductivity/Salinity entities are automatically disabled (once) when the Silver model is detected, instead of staying enabled and showing *Unknown*.
- Model detection as early as Bluetooth discovery: conductivity detected during discovery is persisted, so the Conductivity/Salinity entities get the right enabled-by-default state from their creation.

### 🐛 Bug fixes
- Editing an existing access code in the Options menu (e.g. fixing a typo) now triggers an immediate analysis; before, only going from an empty field to a code did.
- The legacy `hw_version` is explicitly cleared from the device registry when upgrading from 1.1.0, which removes the redundant "Hardware: WA000100" line from the device page.

### 🧰 Maintenance
- Device registry: the SKU is now exposed as `model_id` (*Model ID*) instead of `hw_version`; the `sw_version` diagnostic sensor, which reported the device's Cloud ID and not a firmware version, is renamed `cloud_id` (registry migration keeps the entity history).
- Orphaned *Serial Number* / *Model (SKU)* sensor entities (already folded into the device header in 1.1.0) are cleaned up from the entity registry (config entry migration 2 → 4).
- English strings harmonised to the singular (*Automatic Analysis*, *Analysis paused*).
- Removed 3 dead constants and an unused import.

### 🙏 Acknowledgements
- Thanks to @alexdelprete for his help, suggestions and testing.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.1.0] — 2026-08-24

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- Automatic model detection (Blue Connect **Gold** or **Silver**): in active mode from the hardware SKU and in fully passive mode by analysing the BLE frame. The detected model is shown from the setup screen, right at Bluetooth discovery.
- Conductivity and Salinity entities are disabled by default on Blue Connect Silver.
- Enriched device info in the device header: detected model, model number (SKU), serial number and Bluetooth MAC address.

### 🐛 Bug fixes
- Serial number and SKU restored from local storage are injected as soon as the entities are created, with no wait for the first BLE reading.
- The `0xFFFF` hardware marker is now handled when decoding frames, which removes wrong salinity values on devices without a conductivity probe.

### 🧰 Maintenance
- Centralised raw BLE frame extraction (`extract_raw_payload`), removed the redundant *Model Number (SKU)* and *Serial Number* sensors and dead code, and strengthened the unit tests.

### 📋 Upgrade notes
- After updating from 1.0.3, the former *Model Number (SKU)* and *Serial Number* sensors appear as unavailable: open the entity > gear icon > **Delete** (1.1.1 cleans them up automatically).
- Blue Connect Silver: a Conductivity entity that was already active stays visible and shows *Unknown*; disable or hide it under **Settings** > **Devices & Services** > **Entities** (1.1.1 does it automatically).

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.0.3] — 2026-07-16

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- Automatic **Blue Connect Silver** detection, based on the BLE name prefix `BC3-QX25001952`.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.0.2] — 2026-07-13

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🐛 Bug fixes
- Hotfix: the version number in `manifest.json` had been overlooked in 1.0.1; HACS and Home Assistant now display the right version. No other code change.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.0.1] — 2026-07-13

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### 🧰 Maintenance
- Under-the-hood release, no visible feature.
- Architecture refactoring: pure logic extracted from the coordinator into dedicated modules (`protocol.py`, `model.py`, `validation.py`).
- Added a pytest suite with no Home Assistant dependency: water chemistry (LSI, equilibrium pH), BLE frame decoding (18 and 19 bytes) and config flow validation.
- CI: a GitHub Actions workflow (`tests.yaml`) runs the tests on every change.
- Removed dead code (unreachable conditions) in the calibration validation.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

## [1.0.0] — 2026-07-12

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬

### ✨ New features
- First stable release.

# 🐬🐬🐬🐬🐬🐬🐬🐬🐬🐬
