from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class NectoEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, device_id: str, key: str) -> None:
        super().__init__(coordinator)
        self._device_id = device_id
        self._attr_unique_id = f"{device_id}_{key}"
        d = self.device
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=d.get("name") or device_id,
            manufacturer="Necto",
            model=(d.get("device_model") or {}).get("name"),
            sw_version=(d.get("latest_report") or {}).get("ver"),
            serial_number=device_id,
        )

    @property
    def device(self) -> dict:
        return self.coordinator.data.get(self._device_id, {})

    @property
    def report(self) -> dict:
        return self.device.get("latest_report") or {}

    @property
    def available(self) -> bool:
        return super().available and self._device_id in self.coordinator.data
