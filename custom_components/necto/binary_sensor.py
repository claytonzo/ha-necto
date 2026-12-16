from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory

from .const import DOMAIN
from .entity import NectoEntity

# (key, name, class, category, fn(device, report) -> bool)
# NOTE: *_sta == 0 means "ok" in observed data (event "temp_low rst" = reset, sta 0);
# non-zero is assumed to mean alarm active. Verify when an alarm actually fires.
DEFS = [
    ("temp_alarm", "Temperature alarm", BinarySensorDeviceClass.PROBLEM, None, lambda d, r: bool(r.get("temp_sta"))),
    ("humi_alarm", "Humidity alarm", BinarySensorDeviceClass.PROBLEM, None, lambda d, r: bool(r.get("humi_sta"))),
    ("low_battery", "Low battery", BinarySensorDeviceClass.BATTERY, EntityCategory.DIAGNOSTIC, lambda d, r: bool(r.get("batt_sta"))),
    ("power_failure", "Power failure", BinarySensorDeviceClass.PROBLEM, EntityCategory.DIAGNOSTIC, lambda d, r: bool(d.get("is_powered_off"))),
    ("connectivity", "Connected", BinarySensorDeviceClass.CONNECTIVITY, EntityCategory.DIAGNOSTIC, lambda d, r: not d.get("is_offline")),
]


async def async_setup_entry(hass, entry, async_add_entities):
    coord = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(NectoBinary(coord, did, *spec) for did in coord.data for spec in DEFS)


class NectoBinary(NectoEntity, BinarySensorEntity):
    def __init__(self, coord, did, key, name, dclass, category, fn):
        super().__init__(coord, did, key)
        self._attr_name = name
        self._attr_device_class = dclass
        self._attr_entity_category = category
        self._fn = fn

    @property
    def is_on(self):
        return self._fn(self.device, self.report)
