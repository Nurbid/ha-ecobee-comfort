# Ecobee Comfort Modes

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Nurbid&repository=ha-ecobee-comfort&category=integration)

Companion to Home Assistant's official [Ecobee integration](https://www.home-assistant.io/integrations/ecobee/). It adds one select entity per thermostat. The options follow that thermostat's comfort settings, including custom ones, and the selected option follows the thermostat's current preset.

This integration does not replace Ecobee and does not log in to Ecobee on its own.

Minimum Home Assistant version: 2026.11.0.

## Install

Use the badge above, or in Settings > Marketplace add this repository as a custom repository, then install **Ecobee Comfort Modes**:

`https://github.com/Nurbid/ha-ecobee-comfort`

Restart Home Assistant if the Marketplace asks you to. Then go to Settings > Devices & services > Add Integration, choose Ecobee Comfort Modes, and pick a thermostat. Add the integration once for each thermostat.

## What the select does

The options are that thermostat's comfort presets. Home, Away, and Sleep are shown with those names. Any other comfort setting uses the name from the thermostat. Resume is always the last option.

- Choosing a comfort setting calls `climate.set_preset_mode` with that preset.
- Choosing Resume calls `ecobee.resume_program` with `resume_all: true`. Resume does not stay selected. The select moves to the preset the thermostat reports after the schedule resumes.
- When the thermostat changes preset on its own, the select follows.
- A temperature hold, vacation, or indefinite away clears the selection.
- Adding or removing a comfort setting updates this select's options on the next refresh from the official Ecobee integration. The select entity is not recreated.

Renaming a comfort setting in the Ecobee app changes the option text. The select entity itself stays the same.
