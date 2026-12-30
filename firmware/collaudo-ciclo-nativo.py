"""Verifica il Pill oppure avvia una sola fase del collaudo seriale in presenza."""

import argparse
import asyncio
import os

from aioesphomeapi import APIClient, APIConnectionError, ButtonInfo, TextSensorInfo


ACTIONS = {"on": "collauda_on_nativo", "off": "collauda_off_nativo"}
DISARMED = "Diagnostica disarmata"
TERMINAL = ("Osservata:", "Annullata", "Anomalia", "Esito indeterminato", "Verifica interrotta")


async def commission(args):
    client = APIClient(args.host, 6053, None, noise_psk=os.environ["MICRONOVA_API_KEY"])
    loop = asyncio.get_running_loop()
    initial = loop.create_future()
    outcome = loop.create_future()
    disarmed = asyncio.Event()
    requested = False

    async def disconnected(expected):
        if not expected and requested and not outcome.done():
            message = "Esito indeterminato: connessione persa durante il collaudo"
            print(message, flush=True)
            outcome.set_result(message)

    try:
        await asyncio.wait_for(client.connect(login=True, on_stop=disconnected), 8)
        info = await client.device_info()
        if info.name != "stufa-micronova" or info.mac_address.replace(":", "").lower() != args.mac:
            raise RuntimeError("Il dispositivo non corrisponde al Pill previsto")
        if args.build not in info.compilation_time:
            raise RuntimeError(f"Build inattesa: {info.compilation_time}")

        entities, services = await client.list_entities_services()
        services = {service.name: service for service in services}
        if not set(ACTIONS.values()).issubset(services) or "prova_off_nativo" in services:
            raise RuntimeError("Azioni API inattese per il profilo ciclo nativo")
        entities = {entity.name: entity for entity in entities}
        link = entities["Collegamento seriale"]
        result = entities["Esito ciclo nativo"]
        stop = entities["Ferma diagnostica"]
        if not all((isinstance(link, TextSensorInfo), isinstance(result, TextSensorInfo), isinstance(stop, ButtonInfo))):
            raise RuntimeError("Entita di diagnosi inattese")

        def update(item):
            if getattr(item, "missing_state", False):
                return
            if item.key == link.key:
                if not initial.done():
                    initial.set_result(item.state)
                elif requested and item.state == DISARMED:
                    disarmed.set()
            elif requested and item.key == result.key and item.state:
                print(item.state, flush=True)
                if item.state.startswith(TERMINAL) and not outcome.done():
                    outcome.set_result(item.state)

        client.subscribe_states(update)
        before = await asyncio.wait_for(initial, 6)
        if before != DISARMED:
            raise RuntimeError(f"Pill gia impegnato: {before}")
        print(f"Pill connesso | ESPHome {info.esphome_version} | Build {info.compilation_time} | {before}", flush=True)
        if args.action == "verifica":
            return 0

        requested = True
        try:
            await client.execute_service(services[ACTIONS[args.action]], {})
            result_text = await asyncio.wait_for(outcome, 2715)
        finally:
            if not disarmed.is_set():
                try:
                    client.button_command(stop.key)
                    await asyncio.wait_for(disarmed.wait(), 4)
                except (APIConnectionError, TimeoutError):
                    print("Conferma di disarmo non ricevuta", flush=True)
            if disarmed.is_set():
                print(DISARMED, flush=True)
        return 0 if result_text.startswith("Osservata:") else 2
    finally:
        await client.disconnect()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True)
    parser.add_argument("--mac", required=True, type=lambda s: s.replace(":", "").lower())
    parser.add_argument("--build", required=True, help="Build attesa come riportata da ESPHome")
    parser.add_argument("--action", choices=("verifica", "on", "off"), default="verifica")
    return asyncio.run(commission(parser.parse_args()))


if __name__ == "__main__":
    raise SystemExit(main())
