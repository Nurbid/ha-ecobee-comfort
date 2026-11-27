"""Map Ecobee preset modes to select options, without Home Assistant imports."""

from dataclasses import dataclass

RESUME_OPTION = "Resume"

DISPLAY_BY_PRESET = {
    "home": "Home",
    "away": "Away",
    "sleep": "Sleep",
}

PRESET_BY_DISPLAY = {display: preset for preset, display in DISPLAY_BY_PRESET.items()}

BUILTIN_PRESETS = ("home", "away", "sleep")

SYNTHETIC_PRESETS = frozenset(
    {
        "away_indefinitely",
        "temp",
        "vacation",
        "next_transition",
        "indefinite",
    }
)


@dataclass(frozen=True)
class SelectAction:
    """Service call represented by a select option."""

    domain: str
    service: str
    data: dict[str, str | bool]


def comfort_options(preset_modes: list[str] | None) -> list[str]:
    """Return select options for the thermostat's current comfort presets."""
    modes = [
        mode
        for mode in (preset_modes or [])
        if mode and mode not in SYNTHETIC_PRESETS
    ]
    ordered: list[str] = [mode for mode in BUILTIN_PRESETS if mode in modes]
    seen = set(ordered)
    for mode in modes:
        if mode in seen or mode in BUILTIN_PRESETS:
            continue
        ordered.append(mode)
        seen.add(mode)
    options: list[str] = []
    seen_options: set[str] = set()
    for mode in ordered:
        option = DISPLAY_BY_PRESET.get(mode, mode)
        if option in seen_options or option == RESUME_OPTION:
            continue
        options.append(option)
        seen_options.add(option)
    options.append(RESUME_OPTION)
    return options


def option_for_preset(preset_mode: str | None, options: list[str]) -> str | None:
    """Return the select option for a preset, or None when nothing should be on."""
    if preset_mode is None or preset_mode in SYNTHETIC_PRESETS:
        return None
    option = DISPLAY_BY_PRESET.get(preset_mode, preset_mode)
    if option not in options:
        return None
    return option


def action_for_option(option: str) -> SelectAction:
    """Return the service call for a selected option."""
    if option == RESUME_OPTION:
        return SelectAction("ecobee", "resume_program", {"resume_all": True})
    preset = PRESET_BY_DISPLAY.get(option, option)
    return SelectAction("climate", "set_preset_mode", {"preset_mode": preset})
