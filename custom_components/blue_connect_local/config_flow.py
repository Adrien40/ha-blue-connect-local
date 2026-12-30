# Copyright (c) 2026 Adrien40
# This file is part of Blue Connect Local.

import re
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    selector,
)
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH
from homeassistant.helpers.typing import UNDEFINED

from . import BlueConnectConfigEntry
from .const import (
    CONF_ACCESS_CODE,
    CONF_CALIB_PUSH,
    CONF_CHLORINE_MODEL,
    CONF_CYA,
    CONF_IGNORE_ECHOES,
    CONF_MAC_ADDRESS,
    CONF_ORP_CALIB,
    CONF_ORP_MAX,
    CONF_ORP_MIN,
    CONF_ORP_REF,
    CONF_PASSIVE_MEASURES,
    CONF_PH_CALIB_4,
    CONF_PH_CALIB_7,
    CONF_PH_HR_CALIB_MV_4,
    CONF_PH_HR_CALIB_MV_7,
    CONF_PH_HR_REF_4,
    CONF_PH_HR_REF_7,
    CONF_PH_MAX,
    CONF_PH_MIN,
    CONF_PH_REF_4,
    CONF_PH_REF_7,
    CONF_REFERENCE_TIME,
    CONF_SCAN_INTERVAL,
    CONF_TEMP_MAX,
    CONF_TEMP_MIN,
    CONF_TEMP_OFFSET,
    DEFAULT_ORP_MAX,
    DEFAULT_ORP_MIN,
    DEFAULT_PH_CALIB_4,
    DEFAULT_PH_CALIB_7,
    DEFAULT_PH_MAX,
    DEFAULT_PH_MIN,
    DEFAULT_PH_REF_4,
    DEFAULT_PH_REF_7,
    DEFAULT_TEMP_MAX,
    DEFAULT_TEMP_MIN,
    DEVICE_TYPE_BLUERIIOT,
    DOMAIN,
    MODEL_BLUE_CONNECT_PLUS,
    get_blue_connect_model,
)
from .coordinator import find_device
from .protocol import extract_raw_payload, parse_raw_frame
from .validation import _flatten_sections, validate_calibration

CONF_MANUAL_MAC = "manual_mac_address"
MAC_PATTERN = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")

CHLORINE_MODEL_OPTIONS = ["chlorine", "bromine"]

GENERIC_MODEL_NAME = "Blue Connect"

ACCESS_CODE_SELECTOR = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
)


def _schema(schema: dict[Any, Any]) -> Any:
    """Build a form schema.

    Returns Any on purpose: Home Assistant 2026.10+ types its forms with
    probatio.Schema while older versions use voluptuous.Schema (both work at
    runtime), so no single return type satisfies mypy on every version.
    """
    return vol.Schema(schema)


# Bluetooth name prefixes of the probes this integration can drive: BC3 for
# ZODIAC, B20 for Blueriiot. Keep in sync with manifest.json ("local_name"
# matchers, checked by tests/test_manifest.py).
BLUERIIOT_NAME_PREFIX = "B20"
PROBE_NAME_PREFIXES = ("BC3", BLUERIIOT_NAME_PREFIX)


def _model_from_service_info(
    info: BluetoothServiceInfoBleak,
) -> tuple[str, bool | None]:
    """Infer Blue Connect model name (and has_conductivity) from broadcast frame.

    A Blueriiot probe (B20* name) never advertises a ZODIAC frame and its
    model cannot be read from its advertisement: the B20 name identifies a
    Blue Connect Plus, shown as such rather than as a generic "Blue Connect".
    """
    if (info.name or "").upper().startswith(BLUERIIOT_NAME_PREFIX):
        return MODEL_BLUE_CONNECT_PLUS, None
    payload = extract_raw_payload(info.manufacturer_data, info.service_data)
    if payload:
        parsed = parse_raw_frame(payload)
        if parsed:
            has_conductivity = parsed.get("has_conductivity")
            return get_blue_connect_model(None, has_conductivity), has_conductivity
    return GENERIC_MODEL_NAME, None


# Access-code length per probe family. A ZODIAC Blue Connect uses exactly 9
# characters (e.g. B93XXXXXX, under the USB cap). A Blueriiot-profile probe
# (Blue Connect Plus) shows its "Access key" in the Blueriiot app: 8 characters
# on some units (issue #6), 9 on others (working in 1.2.x), so both are
# accepted. The same goes for a probe whose family is not known yet (a MAC
# typed by hand and never seen over Bluetooth).
FAMILY_ZODIAC = "zodiac"
FAMILY_BLUERIIOT = "blueriiot"
ACCESS_CODE_LENGTH_ZODIAC = 9
ACCESS_CODE_LENGTHS_OTHER = (8, 9)


def _family_from_service_info(info: BluetoothServiceInfoBleak) -> str | None:
    """Return the probe family seen in an advertisement, None if undetermined."""
    model, has_conductivity = _model_from_service_info(info)
    if model == MODEL_BLUE_CONNECT_PLUS:
        return FAMILY_BLUERIIOT
    if has_conductivity is not None or (info.name or "").upper().startswith("BC3"):
        return FAMILY_ZODIAC
    return None


def _family_from_mac(hass: HomeAssistant, mac: str) -> str | None:
    """Look a MAC up in the Bluetooth discovery cache and return its family."""
    for info in async_discovered_service_info(hass, False):
        if info.address.upper() == mac.upper():
            return _family_from_service_info(info)
    return None


def _family_from_entry(entry: BlueConnectConfigEntry) -> str | None:
    """Return the family of a configured probe, None if not known yet.

    A Blueriiot probe is flagged at discovery (entry data) or when the GATT
    profile is detected on connection (live coordinator data); a ZODIAC one by
    its advertised frame (has_conductivity) or its SKU.
    """
    coordinator = getattr(entry, "runtime_data", None)
    live: dict[str, Any] = coordinator.data if coordinator and coordinator.data else {}
    if DEVICE_TYPE_BLUERIIOT in (
        entry.data.get("device_type"),
        live.get("device_type"),
    ):
        return FAMILY_BLUERIIOT
    if (
        entry.data.get("has_conductivity") is not None
        or live.get("has_conductivity") is not None
        or live.get("sku")
    ):
        return FAMILY_ZODIAC
    return None


def _access_code_error(access_code: str, family: str | None) -> str | None:
    """Return the translation key of an access code error, None when valid."""
    if family == FAMILY_ZODIAC:
        lengths: tuple[int, ...] = (ACCESS_CODE_LENGTH_ZODIAC,)
        error = "invalid_access_code_9"
    else:
        lengths = ACCESS_CODE_LENGTHS_OTHER
        error = "invalid_access_code"
    if (
        len(access_code) not in lengths
        or not access_code.isascii()
        or not access_code.isalnum()
    ):
        return error
    return None


class BlueConnectConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    MINOR_VERSION = 5

    def __init__(self) -> None:
        super().__init__()
        self._mac_address: str | None = None
        self._bt_name: str | None = None
        self._discovered_name: str = GENERIC_MODEL_NAME
        self._detected_model: str = GENERIC_MODEL_NAME
        self._has_conductivity: bool | None = None
        self._family: str | None = None

    def _get_display_name(self, bt_name: str | None, model: str) -> str:
        if (
            bt_name
            and bt_name != "Blue Connect"
            and not bt_name.startswith("Blue Connect")
        ):
            return f"{model} ({bt_name})"
        return model

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        await self.async_set_unique_id(discovery_info.address.upper())
        self._abort_if_unique_id_configured(reload_on_update=False)

        self._mac_address = discovery_info.address.upper()
        self._bt_name = discovery_info.name or ""

        detected_model, self._has_conductivity = _model_from_service_info(
            discovery_info
        )
        self._detected_model = detected_model
        self._family = _family_from_service_info(discovery_info)
        self._discovered_name = self._get_display_name(self._bt_name, detected_model)

        self.context["title_placeholders"] = {"name": self._discovered_name}

        return await self.async_step_user()

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        """Triggered when the stored access code is rejected by the device."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            access_code = user_input[CONF_ACCESS_CODE].strip()
            if error := _access_code_error(
                access_code, _family_from_entry(reauth_entry)
            ):
                errors[CONF_ACCESS_CODE] = error
            else:
                # The options flow stores the access code in `options`, and
                # async_setup_entry gives `options` priority over `data`:
                # update both, otherwise the new code is silently ignored.
                new_options = (
                    {**reauth_entry.options, CONF_ACCESS_CODE: access_code}
                    if CONF_ACCESS_CODE in reauth_entry.options
                    else UNDEFINED
                )
                return self.async_update_reload_and_abort(
                    reauth_entry,
                    data={**reauth_entry.data, CONF_ACCESS_CODE: access_code},
                    options=new_options,
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=_schema({vol.Required(CONF_ACCESS_CODE): ACCESS_CODE_SELECTOR}),
            description_placeholders={"name": reauth_entry.title},
            errors=errors,
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            flat_input: dict[str, Any] = _flatten_sections(user_input)

            dropdown_raw = (user_input.get(CONF_MAC_ADDRESS) or "").strip()
            manual_raw = (flat_input.get(CONF_MANUAL_MAC, "") or "").strip()
            manual_mac = manual_raw.upper() if manual_raw else ""

            if manual_mac and not MAC_PATTERN.match(manual_mac):
                errors[CONF_MANUAL_MAC] = "invalid_mac"

            dropdown_mac = ""
            if dropdown_raw:
                mac_match = re.search(
                    r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", dropdown_raw
                )
                dropdown_mac = (
                    mac_match.group(0).upper() if mac_match else dropdown_raw.upper()
                )

            if (
                not errors
                and dropdown_mac
                and manual_mac
                and dropdown_mac != manual_mac
            ):
                errors["base"] = "mac_conflict"

            access_code = flat_input.get(CONF_ACCESS_CODE, "").strip()
            candidate_mac = dropdown_mac or manual_mac
            if candidate_mac and candidate_mac == self._mac_address:
                family = self._family
            else:
                family = None
            if family is None and candidate_mac:
                family = _family_from_mac(self.hass, candidate_mac)
            if access_code and (error := _access_code_error(access_code, family)):
                errors[CONF_ACCESS_CODE] = error

            if not errors:
                validation = validate_calibration(flat_input)
                if isinstance(validation, tuple):
                    field, error_key = validation
                    errors[field] = error_key
                else:
                    normalized_input = validation

                    final_mac = dropdown_mac or manual_mac

                    if not final_mac or not MAC_PATTERN.match(final_mac):
                        errors["base"] = "no_mac_provided"
                    else:
                        bt_name = (
                            self._bt_name if final_mac == self._mac_address else None
                        )
                        # Same rule as has_conductivity below: reuse what
                        # async_step_bluetooth saw when it is the same probe.
                        detected_model = (
                            self._detected_model
                            if final_mac == self._mac_address
                            else GENERIC_MODEL_NAME
                        )
                        # Prefer the value captured in async_step_bluetooth:
                        # it was read directly off the advertisement HA had
                        # in hand at that exact moment, with no dependency
                        # on the discovery cache still holding it later.
                        # Only fall back to a fresh cache lookup below when
                        # that's unavailable (manually-entered MAC that
                        # differs from the discovered one, or a flow
                        # started straight at the "user" step without ever
                        # going through "bluetooth").
                        has_conductivity: bool | None = (
                            self._has_conductivity
                            if final_mac == self._mac_address
                            else None
                        )

                        if final_mac != self._mac_address:
                            await self.async_set_unique_id(
                                final_mac, raise_on_progress=False
                            )
                            self._abort_if_unique_id_configured(reload_on_update=False)

                        for info in async_discovered_service_info(self.hass, False):
                            if info.address.upper() == final_mac:
                                if not bt_name and info.name:
                                    bt_name = info.name
                                detected_model, cache_has_conductivity = (
                                    _model_from_service_info(info)
                                )
                                if has_conductivity is None:
                                    has_conductivity = cache_has_conductivity
                                break

                        title = self._get_display_name(bt_name, detected_model)

                        final_access_code = normalized_input.pop(CONF_ACCESS_CODE, "")
                        if not final_access_code:
                            # No access code: the passive frames are the only
                            # source of measurements.
                            normalized_input[CONF_PASSIVE_MEASURES] = True

                        entry_data = {
                            CONF_MAC_ADDRESS: final_mac,
                            CONF_ACCESS_CODE: final_access_code,
                        }
                        # has_conductivity is a fixed hardware trait (Gold vs
                        # Silver), known here whenever HA has seen at least
                        # one advertisement from the device - which covers
                        # the common auto-discovery path. Persisting it lets
                        # the coordinator seed conductivity/salinity's
                        # enabled_default correctly on first entity
                        # registration instead of only correcting it
                        # retroactively once a BLE frame arrives (see
                        # BlueConnectCoordinator._correct_stale_enabled_entities,
                        # which remains the fallback for manually-entered
                        # MACs the discovery scanner never saw).
                        if has_conductivity is not None:
                            entry_data["has_conductivity"] = has_conductivity
                        # The B20* name identifies a Blueriiot-profile probe
                        # (Blue Connect Plus): persist it so the device is
                        # created with the right model and manufacturer.
                        if detected_model == MODEL_BLUE_CONNECT_PLUS:
                            entry_data["device_type"] = DEVICE_TYPE_BLUERIIOT
                        normalized_input.pop(CONF_MAC_ADDRESS, None)
                        normalized_input.pop(CONF_MANUAL_MAC, None)
                        normalized_input.pop("model", None)

                        return self.async_create_entry(
                            title=title, data=entry_data, options=normalized_input
                        )

        device_entries: list[str] = []
        mac_to_display: dict[str, str] = {}
        for info in async_discovered_service_info(self.hass, False):
            if info.name:
                name_up = info.name.upper()
                if name_up.startswith(PROBE_NAME_PREFIXES):
                    model, _ = _model_from_service_info(info)
                    display = self._get_display_name(info.name, model)
                    entry = f"{display} ({info.address.upper()})"
                    device_entries.append(entry)
                    mac_to_display[info.address.upper()] = entry

        default_selection: str | None = None
        if self._mac_address:
            if self._mac_address in mac_to_display:
                default_selection = mac_to_display[self._mac_address]
            else:
                auto_entry = f"{self._discovered_name} ({self._mac_address})"
                device_entries.insert(0, auto_entry)
                mac_to_display[self._mac_address] = auto_entry
                default_selection = auto_entry

        schema: dict[Any, Any] = {}
        if device_entries:
            mac_key = (
                vol.Optional(CONF_MAC_ADDRESS, default=default_selection)
                if default_selection
                else vol.Optional(CONF_MAC_ADDRESS)
            )
            schema[mac_key] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=device_entries,
                    mode=selector.SelectSelectorMode.LIST,
                    sort=False,
                )
            )

        schema[vol.Optional(CONF_MANUAL_MAC, default="")] = selector.TextSelector()

        schema.update(
            {
                vol.Optional(CONF_ACCESS_CODE, default=""): ACCESS_CODE_SELECTOR,
                vol.Required("general"): section(
                    _schema(
                        {
                            vol.Required(
                                CONF_CHLORINE_MODEL, default="chlorine"
                            ): selector.SelectSelector(
                                selector.SelectSelectorConfig(
                                    options=CHLORINE_MODEL_OPTIONS,
                                    mode=selector.SelectSelectorMode.LIST,
                                    translation_key="chlorine_model",
                                    sort=False,
                                )
                            ),
                            vol.Required(CONF_CYA, default=40): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=150,
                                    step=1,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                        }
                    ),
                    {"collapsed": False},
                ),
                vol.Required("synchronization"): section(
                    _schema(
                        {
                            vol.Required(
                                CONF_SCAN_INTERVAL, default=60
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=5,
                                    max=1440,
                                    step=1,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                            vol.Required(
                                CONF_REFERENCE_TIME, default="08:00"
                            ): selector.TimeSelector(),
                            # Off by default: with an access code, the frames
                            # the probe broadcasts on its own would replace the
                            # high-resolution pH after every analysis. Without
                            # an access code they are forced on (see below).
                            vol.Optional(
                                CONF_PASSIVE_MEASURES, default=False
                            ): selector.BooleanSelector(),
                            vol.Optional(
                                CONF_IGNORE_ECHOES, default=True
                            ): selector.BooleanSelector(),
                        }
                    ),
                    {"collapsed": True},
                ),
                vol.Required("probes_calibration"): section(
                    _schema(
                        {
                            vol.Optional(
                                CONF_PH_HR_CALIB_MV_7
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=-1000,
                                    max=1000,
                                    step=0.1,
                                    mode=selector.NumberSelectorMode.BOX,
                                    unit_of_measurement="mV",
                                )
                            ),
                            vol.Required(
                                CONF_PH_HR_REF_7, default=DEFAULT_PH_REF_7
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=14,
                                    step=0.01,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                            vol.Optional(
                                CONF_PH_HR_CALIB_MV_4
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=-1000,
                                    max=1000,
                                    step=0.1,
                                    mode=selector.NumberSelectorMode.BOX,
                                    unit_of_measurement="mV",
                                )
                            ),
                            vol.Required(
                                CONF_PH_HR_REF_4, default=float(DEFAULT_PH_REF_4)
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=14,
                                    step=0.01,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                            vol.Optional(CONF_ORP_CALIB): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=-1000,
                                    max=1000,
                                    step=1,
                                    mode=selector.NumberSelectorMode.BOX,
                                    unit_of_measurement="mV",
                                )
                            ),
                            vol.Optional(CONF_ORP_REF): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=-1000,
                                    max=1000,
                                    step=1,
                                    mode=selector.NumberSelectorMode.BOX,
                                    unit_of_measurement="mV",
                                )
                            ),
                            vol.Required(
                                CONF_TEMP_OFFSET, default=0.0
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=-5.0,
                                    max=5.0,
                                    step=0.1,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                        }
                    ),
                    {"collapsed": True},
                ),
                vol.Required("ph_value_calibration"): section(
                    _schema(
                        {
                            vol.Required(
                                CONF_PH_CALIB_7, default=DEFAULT_PH_CALIB_7
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=14,
                                    step=0.01,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                            vol.Required(
                                CONF_PH_REF_7, default=DEFAULT_PH_REF_7
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=14,
                                    step=0.01,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                            vol.Required(
                                CONF_PH_CALIB_4, default=DEFAULT_PH_CALIB_4
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=14,
                                    step=0.01,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                            vol.Required(
                                CONF_PH_REF_4, default=float(DEFAULT_PH_REF_4)
                            ): selector.NumberSelector(
                                selector.NumberSelectorConfig(
                                    min=0,
                                    max=14,
                                    step=0.01,
                                    mode=selector.NumberSelectorMode.BOX,
                                )
                            ),
                        }
                    ),
                    {"collapsed": True},
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(schema),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Point this entry at a different physical Blue Connect (e.g.
        after replacing the device), without losing its options,
        automations, or entity history. Also lets the user correct the
        access code in the same step, without waiting for a rejected-code
        reauth to be triggered.
        """
        errors: dict[str, str] = {}
        reconfigure_entry = self._get_reconfigure_entry()

        if user_input is not None:
            mac_raw = user_input[CONF_MAC_ADDRESS].strip()
            access_code = user_input.get(CONF_ACCESS_CODE, "").strip()

            if not MAC_PATTERN.match(mac_raw):
                errors[CONF_MAC_ADDRESS] = "invalid_mac"
            elif access_code and (
                error := _access_code_error(
                    access_code,
                    _family_from_entry(reconfigure_entry)
                    if mac_raw.upper() == reconfigure_entry.data.get(CONF_MAC_ADDRESS)
                    else _family_from_mac(self.hass, mac_raw),
                )
            ):
                errors[CONF_ACCESS_CODE] = error
            else:
                old_mac = str(reconfigure_entry.data.get(CONF_MAC_ADDRESS, "")).upper()
                final_mac = mac_raw.upper()
                if final_mac != old_mac:
                    await self.async_set_unique_id(final_mac, raise_on_progress=False)
                    self._abort_if_unique_id_configured(reload_on_update=False)

                    old_prefix = f"{old_mac}_"

                    @callback
                    def _migrate_entity(
                        entity_entry: er.RegistryEntry,
                    ) -> dict[str, Any] | None:
                        if entity_entry.unique_id.startswith(old_prefix):
                            suffix = entity_entry.unique_id[len(old_prefix) :]
                            return {"new_unique_id": f"{final_mac}_{suffix}"}
                        return None

                    await er.async_migrate_entries(
                        self.hass, reconfigure_entry.entry_id, _migrate_entity
                    )

                    device_reg = dr.async_get(self.hass)
                    device_entry = find_device(
                        device_reg, (DOMAIN, old_mac), reconfigure_entry.entry_id
                    )
                    if device_entry is not None:
                        device_reg.async_update_device(
                            device_entry.id,
                            new_identifiers={(DOMAIN, final_mac)},
                            new_connections={(CONNECTION_BLUETOOTH, final_mac)},
                        )

                    new_data: dict[str, Any] = {
                        k: v
                        for k, v in reconfigure_entry.data.items()
                        if k not in ("device_type", "has_conductivity")
                    }
                    new_data[CONF_MAC_ADDRESS] = final_mac
                    new_data[CONF_ACCESS_CODE] = access_code
                    for info in async_discovered_service_info(self.hass, False):
                        if info.address.upper() == final_mac:
                            detected_model, has_conductivity = _model_from_service_info(
                                info
                            )
                            if has_conductivity is not None:
                                new_data["has_conductivity"] = has_conductivity
                            if detected_model == MODEL_BLUE_CONNECT_PLUS:
                                new_data["device_type"] = DEVICE_TYPE_BLUERIIOT
                            break
                else:
                    new_data = {
                        **reconfigure_entry.data,
                        CONF_MAC_ADDRESS: final_mac,
                        CONF_ACCESS_CODE: access_code,
                    }

                new_options = (
                    {**reconfigure_entry.options, CONF_ACCESS_CODE: access_code}
                    if CONF_ACCESS_CODE in reconfigure_entry.options
                    else UNDEFINED
                )
                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    unique_id=final_mac,
                    data=new_data,
                    options=new_options,
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_schema(
                {
                    vol.Required(
                        CONF_MAC_ADDRESS,
                        default=reconfigure_entry.data.get(CONF_MAC_ADDRESS, ""),
                    ): str,
                    vol.Optional(
                        CONF_ACCESS_CODE,
                        default=reconfigure_entry.data.get(CONF_ACCESS_CODE, ""),
                    ): ACCESS_CODE_SELECTOR,
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: BlueConnectConfigEntry,
    ) -> BlueConnectOptionsFlowHandler:
        return BlueConnectOptionsFlowHandler()


class BlueConnectOptionsFlowHandler(config_entries.OptionsFlow):
    def __init__(self) -> None:
        super().__init__()
        self._pending_data: dict[str, Any] | None = None

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self.config_entry

        current_access_code = entry.options.get(
            CONF_ACCESS_CODE, entry.data.get(CONF_ACCESS_CODE, "")
        )

        if user_input is not None:
            flat_input: dict[str, Any] = _flatten_sections(user_input)

            access_code = flat_input.get(CONF_ACCESS_CODE, "").strip()
            if access_code and (
                error := _access_code_error(access_code, _family_from_entry(entry))
            ):
                errors[CONF_ACCESS_CODE] = error

            # One-shot action, not a setting: never stored.
            push_calibration = bool(flat_input.pop(CONF_CALIB_PUSH, False))
            # Something to send: the pH (both potentials) and/or the ORP (both
            # values) filled in. Each one is sent on its own, and only if it
            # changed since the last successful push.
            has_ph_calibration = flat_input.get(CONF_PH_HR_CALIB_MV_4) not in (
                None,
                "",
            ) and flat_input.get(CONF_PH_HR_CALIB_MV_7) not in (
                None,
                "",
            )
            has_orp_calibration = flat_input.get(CONF_ORP_CALIB) not in (
                None,
                "",
            ) and flat_input.get(CONF_ORP_REF) not in (None, "")
            if (
                push_calibration
                and not errors
                and (
                    not (has_ph_calibration or has_orp_calibration)
                    or not access_code
                    or _family_from_entry(entry) == FAMILY_BLUERIIOT
                )
            ):
                errors[CONF_CALIB_PUSH] = "calib_push_unavailable"

            if not errors:
                validation = validate_calibration(flat_input)
                if isinstance(validation, tuple):
                    field, error_key = validation
                    errors[field] = error_key
                else:
                    normalized_input = validation
                    normalized_input[CONF_ACCESS_CODE] = access_code
                    if not access_code:
                        normalized_input[CONF_PASSIVE_MEASURES] = True

                    coordinator = getattr(entry, "runtime_data", None)
                    if coordinator:
                        coordinator.update_local_state(normalized_input)
                        coordinator.request_deferred_recompute()

                        if (
                            push_calibration and coordinator.request_calibration_push()
                        ) or (access_code and access_code != current_access_code):
                            coordinator.request_one_shot_analysis()
                            entry.async_create_background_task(
                                self.hass,
                                coordinator.async_request_refresh(),
                                "blue_connect_manual_refresh",
                            )

                    return self.async_create_entry(title="", data=normalized_input)

        coordinator = getattr(entry, "runtime_data", None)

        cya_coord = (
            coordinator.data.get(CONF_CYA) if coordinator and coordinator.data else None
        )
        current_cya = (
            cya_coord
            if cya_coord is not None
            else entry.options.get(CONF_CYA, entry.data.get(CONF_CYA, 40))
        )

        current_model = (
            coordinator.data.get(CONF_CHLORINE_MODEL)
            if coordinator and coordinator.data
            else None
        )
        if current_model is None:
            current_model = entry.options.get(
                CONF_CHLORINE_MODEL, entry.data.get(CONF_CHLORINE_MODEL, "chlorine")
            )

        scan_interval = (
            coordinator.data.get(CONF_SCAN_INTERVAL)
            if coordinator and coordinator.data
            else None
        )
        if scan_interval is None:
            scan_interval = entry.options.get(
                CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, 60)
            )

        current_reference_time = (
            coordinator.data.get(CONF_REFERENCE_TIME)
            if coordinator and coordinator.data
            else None
        )
        if current_reference_time is None:
            current_reference_time = entry.options.get(
                CONF_REFERENCE_TIME, entry.data.get(CONF_REFERENCE_TIME, "08:00")
            )

        passive_measures = (
            coordinator.data.get(CONF_PASSIVE_MEASURES)
            if coordinator and coordinator.data
            else None
        )
        if passive_measures is None:
            passive_measures = entry.options.get(
                CONF_PASSIVE_MEASURES, entry.data.get(CONF_PASSIVE_MEASURES, True)
            )

        ignore_echoes = (
            coordinator.data.get(CONF_IGNORE_ECHOES)
            if coordinator and coordinator.data
            else None
        )
        if ignore_echoes is None:
            ignore_echoes = entry.options.get(
                CONF_IGNORE_ECHOES, entry.data.get(CONF_IGNORE_ECHOES, True)
            )

        _c7_opt = entry.options.get(CONF_PH_CALIB_7)
        c7 = (
            _c7_opt
            if _c7_opt is not None
            else entry.data.get(CONF_PH_CALIB_7, DEFAULT_PH_CALIB_7)
        )

        _c4_opt = entry.options.get(CONF_PH_CALIB_4)
        c4 = (
            _c4_opt
            if _c4_opt is not None
            else entry.data.get(CONF_PH_CALIB_4, DEFAULT_PH_CALIB_4)
        )

        ph_ref_7 = entry.options.get(
            CONF_PH_REF_7, entry.data.get(CONF_PH_REF_7, DEFAULT_PH_REF_7)
        )
        ph_ref_4 = entry.options.get(
            CONF_PH_REF_4, entry.data.get(CONF_PH_REF_4, DEFAULT_PH_REF_4)
        )
        ph_hr_ref_7 = entry.options.get(
            CONF_PH_HR_REF_7, entry.data.get(CONF_PH_HR_REF_7, DEFAULT_PH_REF_7)
        )
        ph_hr_ref_4 = entry.options.get(
            CONF_PH_HR_REF_4, entry.data.get(CONF_PH_HR_REF_4, DEFAULT_PH_REF_4)
        )
        # The mV calibration is empty unless the person filled it in.
        ph_hr_calib_mv_4 = entry.options.get(
            CONF_PH_HR_CALIB_MV_4, entry.data.get(CONF_PH_HR_CALIB_MV_4)
        )
        ph_hr_calib_mv_7 = entry.options.get(
            CONF_PH_HR_CALIB_MV_7, entry.data.get(CONF_PH_HR_CALIB_MV_7)
        )
        # The ORP calibration is empty unless the person filled it in.
        orp_target = entry.options.get(CONF_ORP_REF, entry.data.get(CONF_ORP_REF))
        orp_measured = entry.options.get(CONF_ORP_CALIB, entry.data.get(CONF_ORP_CALIB))
        temp_offset = entry.options.get(
            CONF_TEMP_OFFSET, entry.data.get(CONF_TEMP_OFFSET, 0.0)
        )

        ph_min = entry.options.get(CONF_PH_MIN, DEFAULT_PH_MIN)
        ph_max = entry.options.get(CONF_PH_MAX, DEFAULT_PH_MAX)
        orp_min = entry.options.get(CONF_ORP_MIN, DEFAULT_ORP_MIN)
        orp_max = entry.options.get(CONF_ORP_MAX, DEFAULT_ORP_MAX)
        temp_min = entry.options.get(CONF_TEMP_MIN, DEFAULT_TEMP_MIN)
        temp_max = entry.options.get(CONF_TEMP_MAX, DEFAULT_TEMP_MAX)

        return self.async_show_form(
            step_id="init",
            data_schema=_schema(
                {
                    vol.Required("general"): section(
                        _schema(
                            {
                                vol.Optional(
                                    CONF_ACCESS_CODE,
                                    description={
                                        "suggested_value": current_access_code
                                    },
                                ): ACCESS_CODE_SELECTOR,
                                vol.Required(
                                    CONF_CHLORINE_MODEL, default=current_model
                                ): selector.SelectSelector(
                                    selector.SelectSelectorConfig(
                                        options=CHLORINE_MODEL_OPTIONS,
                                        mode=selector.SelectSelectorMode.LIST,
                                        translation_key="chlorine_model",
                                        sort=False,
                                    )
                                ),
                                vol.Required(
                                    CONF_CYA, default=int(current_cya)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=150,
                                        step=1,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                            }
                        ),
                        {"collapsed": False},
                    ),
                    vol.Required("synchronization"): section(
                        _schema(
                            {
                                vol.Required(
                                    CONF_SCAN_INTERVAL, default=int(scan_interval)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=5,
                                        max=1440,
                                        step=1,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_REFERENCE_TIME, default=current_reference_time
                                ): selector.TimeSelector(),
                                vol.Optional(
                                    CONF_PASSIVE_MEASURES,
                                    default=bool(passive_measures),
                                ): selector.BooleanSelector(),
                                vol.Optional(
                                    CONF_IGNORE_ECHOES, default=bool(ignore_echoes)
                                ): selector.BooleanSelector(),
                            }
                        ),
                        {"collapsed": True},
                    ),
                    vol.Required("probes_calibration"): section(
                        _schema(
                            {
                                vol.Optional(
                                    CONF_PH_HR_CALIB_MV_7,
                                    description={"suggested_value": ph_hr_calib_mv_7},
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=-1000,
                                        max=1000,
                                        step=0.1,
                                        mode=selector.NumberSelectorMode.BOX,
                                        unit_of_measurement="mV",
                                    )
                                ),
                                vol.Required(
                                    CONF_PH_HR_REF_7, default=float(ph_hr_ref_7)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Optional(
                                    CONF_PH_HR_CALIB_MV_4,
                                    description={"suggested_value": ph_hr_calib_mv_4},
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=-1000,
                                        max=1000,
                                        step=0.1,
                                        mode=selector.NumberSelectorMode.BOX,
                                        unit_of_measurement="mV",
                                    )
                                ),
                                vol.Required(
                                    CONF_PH_HR_REF_4, default=float(ph_hr_ref_4)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Optional(
                                    CONF_ORP_CALIB,
                                    description={"suggested_value": orp_measured},
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=-1000,
                                        max=1000,
                                        step=1,
                                        mode=selector.NumberSelectorMode.BOX,
                                        unit_of_measurement="mV",
                                    )
                                ),
                                vol.Optional(
                                    CONF_ORP_REF,
                                    description={"suggested_value": orp_target},
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=-1000,
                                        max=1000,
                                        step=1,
                                        mode=selector.NumberSelectorMode.BOX,
                                        unit_of_measurement="mV",
                                    )
                                ),
                                vol.Optional(
                                    CONF_CALIB_PUSH, default=False
                                ): selector.BooleanSelector(),
                                vol.Required(
                                    CONF_TEMP_OFFSET, default=float(temp_offset)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=-5.0,
                                        max=5.0,
                                        step=0.1,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                            }
                        ),
                        {"collapsed": True},
                    ),
                    vol.Required("ph_value_calibration"): section(
                        _schema(
                            {
                                vol.Required(
                                    CONF_PH_CALIB_7, default=float(c7)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_PH_REF_7, default=float(ph_ref_7)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_PH_CALIB_4, default=float(c4)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_PH_REF_4, default=float(ph_ref_4)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                            }
                        ),
                        {"collapsed": True},
                    ),
                    vol.Required("alert_thresholds"): section(
                        _schema(
                            {
                                vol.Required(
                                    CONF_PH_MIN, default=float(ph_min)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_PH_MAX, default=float(ph_max)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=14,
                                        step=0.01,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_ORP_MIN, default=int(orp_min)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=1200,
                                        step=1,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_ORP_MAX, default=int(orp_max)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=1200,
                                        step=1,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_TEMP_MIN, default=float(temp_min)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=50,
                                        step=0.5,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                                vol.Required(
                                    CONF_TEMP_MAX, default=float(temp_max)
                                ): selector.NumberSelector(
                                    selector.NumberSelectorConfig(
                                        min=0,
                                        max=50,
                                        step=0.5,
                                        mode=selector.NumberSelectorMode.BOX,
                                    )
                                ),
                            }
                        ),
                        {"collapsed": True},
                    ),
                }
            ),
            errors=errors,
        )
