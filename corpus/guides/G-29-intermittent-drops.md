---
id: G-29
titulo: Intermittent internet drops every few hours
idioma: en
tipo: guia
origen: written for this project, no company data
estado: borrador, pendiente de revisión
---

# Intermittent internet drops

## First: characterize the drop
An outage that happens "sometimes" is hard to fix until it is described well. Ask:
- How often does it happen and how long does it last? Always at the same time?
- Does everything drop (wired and Wi-Fi) or only Wi-Fi?
- Does it affect all devices or just one?
- Do the device lights change when it drops?

## How to read the answers
- **Only Wi-Fi drops and wired stays up:** a radio, interference or device problem (see G-16).
- **Wi-Fi and wired both drop, and the provider signal lights change:** an access or fiber problem.
- **Everything drops but the lights look normal:** possible overheating, a router overloaded with devices, or an upstream issue that should be escalated.
- **Always at the same time of day:** look for something scheduled or a usage pattern, such as automatic reboots or another device saturating the network.

## Device checks
- **Temperature:** the device must not be covered or sitting on another heat source.
- **Power adapter:** a faulty adapter causes random reboots. If the device restarts by itself, suspect the adapter and the outlet.
- **Loose or damaged cables.**
- **Uptime:** a very low uptime in the settings page means the device keeps restarting.

## Gathering evidence
Ask the customer to write down the time of each drop for a couple of days, and leave `ping -t 8.8.8.8` running on a wired computer to see when packets are lost.

## When to escalate
When drops repeat, affect everything, and you have already ruled out the power adapter, cables and temperature. Attach the times of the drops.
