"""Verify the device or run the fixed commissioning sequence once."""

import argparse
import asyncio
import os

from aioesphomeapi import APIClient, ButtonInfo, TextSensorInfo


SEQUENCE = (
    ("collauda_potenza", "potenza", "potenza", 3),
    ("collauda_setpoint", "gradi", "setpoint", 24),
    ("collauda_setpoint", "gradi", "setpoint", 23),
    ("collauda_potenza", "potenza", "potenza", 2),
)


class Observation:
    def __init__(self):
        self.started = False
        self.stopping = False
        self.outcome = asyncio.get_running_loop().create_future()
        self.disarmed = asyncio.Event()


async def commission(args):
    client = APIClient(args.host, 6053, None, noise_psk=os.environ["MICRONOVA_API_KEY"])
    try:
        await asyncio.wait_for(client.connect(login=True), 8)
        info = await client.device_info()
        if info.name != "stufa-micronova" or info.mac_address.replace(":", "").lower() != args.mac:
            raise RuntimeError("Il dispositivo non corrisponde al Pill previsto")
        if args.build not in info.compilation_time:
            raise RuntimeError(f"Build inattesa: {info.compilation_time}")

        entities, services = await client.list_entities_services()
        services = {service.name: service for service in services}
        for action, *_ in SEQUENCE:
            if action not in services:
                raise RuntimeError(f"Azione di collaudo assente: {action}")
        entities = {entity.name: entity for entity in entities}
        link = entities["Collegamento seriale"]
        result = entities["Esito prova impostazioni"]
        stop = entities["Ferma diagnostica"]
        assert isinstance(link, TextSensorInfo) and isinstance(result, TextSensorInfo)
        assert isinstance(stop, ButtonInfo)

        initial = asyncio.get_running_loop().create_future()
        observation = None

        def update(item):
            if getattr(item, "missing_state", False):
                return
            if item.key == link.key:
                if not initial.done():
                    initial.set_result(item.state)
                if observation and (observation.started or observation.stopping) and item.state == "Diagnostica disarmata":
                    observation.disarmed.set()
            elif observation and item.key == result.key and item.state:
                if item.state.startswith("In verifica"):
                    observation.started = True
                if observation.started:
                    print(item.state, flush=True)
                    terminal = ("Confermata", "Annullata", "Esito ", "Prova interrotta", "Anomalia")
                    if item.state.startswith(terminal) and not observation.outcome.done():
                        observation.outcome.set_result(item.state)

        client.subscribe_states(update)
        before = await asyncio.wait_for(initial, 6)
        if before != "Diagnostica disarmata":
            raise RuntimeError(f"Diagnostica non disarmata: {before}")
        print(f"Pill connesso | Build {info.compilation_time} | {before}", flush=True)
        if not args.run:
            return

        for action, argument, setting, target in SEQUENCE:
            print(f"Prova {setting} a {target}", flush=True)
            observation = Observation()
            try:
                await client.execute_service(services[action], {argument: target})
                outcome = await asyncio.wait_for(observation.outcome, 6)
                await asyncio.wait_for(observation.disarmed.wait(), 2)
            finally:
                if not observation.disarmed.is_set():
                    observation.stopping = True
                    client.button_command(stop.key)
                    try:
                        await asyncio.wait_for(observation.disarmed.wait(), 4)
                    except TimeoutError:
                        print("Disarmo richiesto, conferma API assente", flush=True)
            expected = f"Confermata: {setting} {target}, stufa spenta"
            if outcome != expected:
                raise RuntimeError(f"Sequenza interrotta: {outcome}")
        print("Sequenza conclusa | Potenza 2 | Setpoint 23 °C | Diagnostica disarmata", flush=True)
    finally:
        await client.disconnect()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True)
    parser.add_argument("--mac", required=True, type=lambda s: s.replace(":", "").lower())
    parser.add_argument("--build", required=True, help="Build attesa, come riportata da ESPHome")
    parser.add_argument("--run", action="store_true", help="Invia la sequenza in presenza con la stufa in OFF")
    asyncio.run(commission(parser.parse_args()))


if __name__ == "__main__":
    main()
