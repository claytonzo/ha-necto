from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfTemperature, EntityCategory
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .entity import NectoEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coord = hass.data[DOMAIN][entry.entry_id]
    ents = []
    for did, dev in coord.data.items():
        caps = (dev.get("device_model") or {}).get("meta", {}).get("capabilities", {})
        ents += [NectoTemp(coord, did), NectoBattery(coord, did), NectoLastReport(coord, did), NectoSignal(coord, did)]
        if caps.get("humidity", True):
            ents.append(NectoHumidity(coord, did))
    async_add_entities(ents)


class NectoTemp(NectoEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    # The API reports Fahrenheit (alarm limits of 40/100 match °F); HA converts for display.
    _attr_native_unit_of_measurement = UnitOfTemperature.FAHRENHEIT

    def __init__(self, c, d):
        super().__init__(c, d, "temperature")
        self._attr_name = "Temperature"

    @property
    def native_value(self):
        return self.report.get("temp_val")

    @property
    def extra_state_attributes(self):
        r = self.report
        return {"alarm_high": r.get("temp_high"), "alarm_low": r.get("temp_low"), "last_event": r.get("event")}


class NectoHumidity(NectoEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(self, c, d):
        super().__init__(c, d, "humidity")
        self._attr_name = "Humidity"

    @property
    def native_value(self):
        return self.report.get("humi_val")


class NectoBattery(NectoEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, c, d):
        super().__init__(c, d, "battery")
        self._attr_name = "Battery"

    @property
    def native_value(self):
        return self.report.get("batt_val")


class NectoSignal(NectoEntity, SensorEntity):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    def __init__(self, c, d):
        super().__init__(c, d, "signal")
        self._attr_name = "Cellular signal"

    @property
    def native_value(self):
        return self.report.get("rf")

    @property
    def extra_state_attributes(self):
        return {"modem_info": self.report.get("qeng")}


class NectoLastReport(NectoEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, c, d):
        super().__init__(c, d, "last_report")
        self._attr_name = "Last report"

    @property
    def native_value(self):
        return dt_util.parse_datetime(self.device.get("latest_report_at") or "")
