"""
====================================================
ai_engine.py — Rule-Based AI Automation Engine
====================================================
This module implements the "AI" brain of the system.
It reads sensor data and applies predefined rules to
automatically control devices — similar to how a real
IoT automation platform works.

Rules implemented:
  R1: HIGH TEMP → Turn ON fans and AC
  R2: MOTION AT NIGHT → Turn ON lights
  R3: NO MOTION (long) → Turn OFF non-essential lights
  R4: COOL TEMP → Turn OFF AC / reduce fan
  R5: ALL DEVICES CHECK → Energy saving mode
====================================================
"""

from database import (
    get_sensor_value, get_devices_by_type, get_all_devices,
    update_device_state, add_log, count_active_devices
)
from datetime import datetime


class AIEngine:
    """
    Rule-based automation engine.
    Reads sensor values from DB and makes decisions.
    """

    # ---- Configurable thresholds ----
    TEMP_HIGH       = 30.0   # °C — trigger fans/AC
    TEMP_VERY_HIGH  = 35.0   # °C — trigger AC
    TEMP_COOL       = 22.0   # °C — turn off AC
    NIGHT_START     = 19     # 7 PM
    NIGHT_END       = 6      # 6 AM

    def __init__(self):
        self.last_motion_time = None   # Track when motion was last seen
        self.no_motion_timeout = 300   # 5 minutes (seconds) of no motion → auto-off

    # --------------------------------------------------
    # Main Automation Loop — called every 10 seconds
    # --------------------------------------------------
    def run_automation(self):
        """
        Execute all automation rules.
        Returns a list of action strings taken this cycle.
        """
        actions = []

        temp   = get_sensor_value("temperature") or 25.0
        motion = get_sensor_value("motion") or 0
        hour   = datetime.now().hour
        is_night = (hour >= self.NIGHT_START) or (hour < self.NIGHT_END)

        # Track motion time
        if motion == 1:
            self.last_motion_time = datetime.now()

        # ---- Apply each rule ----
        actions += self._rule_temperature(temp)
        actions += self._rule_motion_lights(motion, is_night)
        actions += self._rule_no_motion_timeout()
        actions += self._rule_cool_temperature(temp)
        actions += self._rule_energy_check()

        return actions

    # --------------------------------------------------
    # Rule R1: High Temperature → Fans & AC
    # --------------------------------------------------
    def _rule_temperature(self, temp):
        actions = []

        if temp >= self.TEMP_HIGH:
            # Turn ON all fans
            fans = get_devices_by_type("fan")
            for fan in fans:
                if fan["state"] == 0 and fan["mode"] == "auto":
                    update_device_state(fan["id"], 1)
                    msg = f"[AI] R1: Turned ON '{fan['name']}' — Temp={temp}°C (≥{self.TEMP_HIGH}°C)"
                    add_log(msg)
                    actions.append(msg)

        if temp >= self.TEMP_VERY_HIGH:
            # Turn ON AC
            acs = get_devices_by_type("ac")
            for ac in acs:
                if ac["state"] == 0 and ac["mode"] == "auto":
                    update_device_state(ac["id"], 1)
                    msg = f"[AI] R1: Turned ON '{ac['name']}' — Temp={temp}°C (≥{self.TEMP_VERY_HIGH}°C)"
                    add_log(msg)
                    actions.append(msg)

        return actions

    # --------------------------------------------------
    # Rule R2: Motion Detected at Night → Lights ON
    # --------------------------------------------------
    def _rule_motion_lights(self, motion, is_night):
        actions = []

        if motion == 1 and is_night:
            lights = get_devices_by_type("light")
            for light in lights:
                if light["state"] == 0 and light["mode"] == "auto":
                    update_device_state(light["id"], 1)
                    msg = f"[AI] R2: Turned ON '{light['name']}' — Motion detected at night"
                    add_log(msg)
                    actions.append(msg)

        return actions

    # --------------------------------------------------
    # Rule R3: No Motion for 5+ Minutes → Lights OFF
    # --------------------------------------------------
    def _rule_no_motion_timeout(self):
        actions = []

        if self.last_motion_time is None:
            return actions

        elapsed = (datetime.now() - self.last_motion_time).total_seconds()

        if elapsed > self.no_motion_timeout:
            lights = get_devices_by_type("light")
            for light in lights:
                if light["state"] == 1 and light["mode"] == "auto":
                    update_device_state(light["id"], 0)
                    msg = f"[AI] R3: Turned OFF '{light['name']}' — No motion for {int(elapsed)}s"
                    add_log(msg)
                    actions.append(msg)

        return actions

    # --------------------------------------------------
    # Rule R4: Cool Temperature → Turn OFF AC/Fans
    # --------------------------------------------------
    def _rule_cool_temperature(self, temp):
        actions = []

        if temp <= self.TEMP_COOL:
            # Turn OFF AC
            acs = get_devices_by_type("ac")
            for ac in acs:
                if ac["state"] == 1 and ac["mode"] == "auto":
                    update_device_state(ac["id"], 0)
                    msg = f"[AI] R4: Turned OFF '{ac['name']}' — Temp={temp}°C (≤{self.TEMP_COOL}°C)"
                    add_log(msg)
                    actions.append(msg)

            # Turn OFF fans (at cool temperatures)
            fans = get_devices_by_type("fan")
            for fan in fans:
                if fan["state"] == 1 and fan["mode"] == "auto":
                    update_device_state(fan["id"], 0)
                    msg = f"[AI] R4: Turned OFF '{fan['name']}' — Temp={temp}°C is cool"
                    add_log(msg)
                    actions.append(msg)

        return actions

    # --------------------------------------------------
    # Rule R5: Energy Saving Check
    # --------------------------------------------------
    def _rule_energy_check(self):
        """
        If more than 7 devices are ON simultaneously,
        recommend or trigger energy-saving mode.
        """
        actions = []
        active = count_active_devices()

        if active >= 7:
            msg = f"[AI] R5: HIGH ENERGY ALERT — {active} devices ON simultaneously"
            add_log(msg)
            actions.append(msg)

        return actions

    # --------------------------------------------------
    # Energy Saving Recommendations
    # --------------------------------------------------
    def get_recommendations(self):
        """
        Analyze current state and return human-readable
        energy-saving tips.
        """
        recommendations = []
        devices  = get_all_devices()
        temp     = get_sensor_value("temperature") or 25.0
        motion   = get_sensor_value("motion") or 0
        hour     = datetime.now().hour
        is_night = (hour >= self.NIGHT_START) or (hour < self.NIGHT_END)

        on_devices = [d for d in devices if d["state"] == 1]

        # Tip: AC running with cool temperature
        ac_on = [d for d in on_devices if d["type"] == "ac"]
        if ac_on and temp < 26:
            recommendations.append(
                f"❄️  AC is running but temperature is only {temp}°C. "
                "Consider turning it OFF to save energy."
            )

        # Tip: Multiple lights on during daytime
        lights_on = [d for d in on_devices if d["type"] == "light"]
        if lights_on and not is_night:
            recommendations.append(
                f"💡 {len(lights_on)} light(s) are ON during the day. "
                "Open curtains and use natural light instead."
            )

        # Tip: Fan on when AC is also on
        fans_on = [d for d in on_devices if d["type"] == "fan"]
        if fans_on and ac_on:
            recommendations.append(
                "🌀 Both fan and AC are running together. "
                "Use just the fan at moderate temperatures to save ~85% energy."
            )

        # Tip: Many devices on with no motion
        if len(on_devices) >= 5 and motion == 0:
            recommendations.append(
                f"⚡ {len(on_devices)} devices ON but no motion detected. "
                "Consider enabling auto-mode to turn off idle devices."
            )

        # Tip: TV on at unusual time
        tv_on = [d for d in on_devices if d["type"] == "appliance"]
        if tv_on and (hour >= 1 and hour <= 5):
            recommendations.append(
                "📺 Smart TV is ON between 1 AM–5 AM. "
                "Did you forget to turn it off before bed?"
            )

        # Default tip if nothing to warn about
        if not recommendations:
            recommendations.append(
                "✅ System is running efficiently! All devices are in optimal state."
            )

        return recommendations
