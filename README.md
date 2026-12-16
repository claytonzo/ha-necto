# Necto Sensor for Home Assistant

Unofficial Home Assistant custom integration for Necto cellular temperature/humidity sensors
(e.g. ZU-201TH). It polls the same cloud API the Necto Sensor mobile app uses, with your own
account, every 5 minutes. Read-only.

**Not affiliated with Necto. The API is undocumented and may change without notice.**

## Install (HACS)
1. HACS → ⋮ → Custom repositories → add `https://github.com/claytonzo/ha-necto`, category **Integration**.
2. Download "Necto Sensor", restart Home Assistant.
3. Settings → Devices & Services → Add Integration → **Necto Sensor**, sign in with your Necto app email/password.

## Manual install
Copy `custom_components/necto` into your HA `config/custom_components/` and restart.

## Entities (per device)
- Sensors: temperature, humidity, battery, last report, cellular signal (disabled by default)
- Binary sensors: temperature alarm, humidity alarm, low battery, power failure, connected

Alarm sensors assume a non-zero `*_sta` status means an active alarm (unverified until an alarm fires).
Temperature is assumed to be reported in °F.
