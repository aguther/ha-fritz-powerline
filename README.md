# FRITZ!Powerline Local

Local Home Assistant integration for the FRITZ!Powerline 1220E (Qualcomm QCA7500). Reads firmware and management reachability every 30 seconds. The restart button interrupts traffic and sends a single targeted VS_RS_DEV after checking the device. It does not erase pairing settings.

## Installation

1. In Home Assistant Marketplace, add https://github.com/aguther/ha-fritz-powerline as a custom repository of type Integration. Download FRITZ!Powerline Local and restart Home Assistant Core.
2. In Settings → Devices & services, add FRITZ!Powerline Local. Enter the adapter's Powerline MAC and choose the Linux LAN interface on the Home Assistant host. Setup reads the firmware without restarting the adapter.
3. Check that the firmware and connectivity entities report valid values. Linux AF_PACKET, CAP_NET_RAW and a network path passing EtherType 0x88E1 are required. Routed IP connectivity alone is insufficient.

## Optional ping watchdog

Add [Ping (ICMP)](https://www.home-assistant.io/integrations/ping/) for a normally responsive fixed IP. To detect a forwarding failure, choose an always-on device beyond the adapter. An upstream control ping is optional.

[Import the automation blueprint](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Faguther%2Fha-fritz-powerline%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffritzplc%2Fwatchdog.yaml) separately. Alternatively paste the [blueprint URL](https://github.com/aguther/ha-fritz-powerline/blob/main/blueprints/automation/fritzplc/watchdog.yaml) into Settings → Automations & scenes → Blueprints → Import blueprint. Create an automation and select the ping sensor, management sensor and matching restart button.

After an on-to-off transition lasting three minutes, the automation attempts one restart if management and all control targets respond. Defaults include a 30-minute cooldown and a notification if the ping is still down after two minutes. No retries during continuous downtime. Reloading automations cancels pending timers. Running actions manually can bypass conditions and interrupt connectivity.

Experimental community integration. The protocol was tested on a 1220E from Windows. The Home Assistant implementation still needs live validation. Protocol reference: [open-plc-utils](https://github.com/qca/open-plc-utils).
