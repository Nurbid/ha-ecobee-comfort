"""Tests for comfort-preset to select-option mapping."""

from custom_components.ecobee_comfort.mapping import (
    action_for_option,
    comfort_options,
    option_for_preset,
)

LIVE_PRESETS = [
    "away",
    "home",
    "Pre Wake",
    "sleep",
    "Pre Sleep",
    "away_indefinitely",
]


def test_orders_builtins_then_custom_presets_and_resume() -> None:
    """Built-in presets use display names, then custom names, then Resume."""
    assert comfort_options(LIVE_PRESETS) == [
        "Home",
        "Away",
        "Sleep",
        "Pre Wake",
        "Pre Sleep",
        "Resume",
    ]


def test_omits_synthetic_presets() -> None:
    """Holds and vacations are not comfort-mode options."""
    options = comfort_options(
        [
            "home",
            "temp",
            "vacation",
            "next_transition",
            "indefinite",
            "away_indefinitely",
        ]
    )
    assert options == ["Home", "Resume"]


def test_keeps_builtin_display_order_when_the_list_is_not() -> None:
    """Home, Away, and Sleep stay in that order regardless of preset_modes order."""
    assert comfort_options(["sleep", "away", "home"]) == [
        "Home",
        "Away",
        "Sleep",
        "Resume",
    ]


def test_appends_a_new_custom_preset() -> None:
    """A comfort setting added on the thermostat appears before Resume."""
    assert comfort_options(LIVE_PRESETS + ["Movie"]) == [
        "Home",
        "Away",
        "Sleep",
        "Pre Wake",
        "Pre Sleep",
        "Movie",
        "Resume",
    ]


def test_does_not_repeat_an_option_name() -> None:
    """A custom preset that displays the same as a builtin is not listed twice."""
    assert comfort_options(["home", "Home"]) == ["Home", "Resume"]


def test_drops_a_removed_custom_preset() -> None:
    """A comfort setting removed on the thermostat leaves the options."""
    without_pre_wake = [mode for mode in LIVE_PRESETS if mode != "Pre Wake"]
    assert comfort_options(without_pre_wake) == [
        "Home",
        "Away",
        "Sleep",
        "Pre Sleep",
        "Resume",
    ]


def test_selects_the_display_name_for_the_current_preset() -> None:
    """The select follows builtin and custom preset names."""
    options = comfort_options(LIVE_PRESETS)
    assert option_for_preset("sleep", options) == "Sleep"
    assert option_for_preset("Pre Sleep", options) == "Pre Sleep"


def test_clears_the_selection_for_holds() -> None:
    """A temperature hold, vacation, or indefinite away leaves nothing selected."""
    options = comfort_options(LIVE_PRESETS)
    assert option_for_preset("temp", options) is None
    assert option_for_preset("vacation", options) is None
    assert option_for_preset("away_indefinitely", options) is None
    assert option_for_preset(None, options) is None


def test_clears_the_selection_when_the_preset_is_no_longer_an_option() -> None:
    """A preset that is not in the current option list is not shown as selected."""
    options = comfort_options(["home", "away", "sleep"])
    assert option_for_preset("Pre Sleep", options) is None


def test_custom_option_sets_that_preset() -> None:
    """Choosing a custom comfort name sends that exact preset string."""
    action = action_for_option("Pre Sleep")
    assert action.domain == "climate"
    assert action.service == "set_preset_mode"
    assert action.data == {"preset_mode": "Pre Sleep"}


def test_builtin_option_sets_the_normalized_preset() -> None:
    """Home, Away, and Sleep map back to the official preset strings."""
    assert action_for_option("Home").data == {"preset_mode": "home"}
    assert action_for_option("Away").data == {"preset_mode": "away"}
    assert action_for_option("Sleep").data == {"preset_mode": "sleep"}


def test_resume_option_resumes_the_program() -> None:
    """Resume is an action, not a comfort preset."""
    action = action_for_option("Resume")
    assert action.domain == "ecobee"
    assert action.service == "resume_program"
    assert action.data == {"resume_all": True}
