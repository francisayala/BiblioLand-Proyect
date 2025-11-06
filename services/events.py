# Observer: bus de eventos simple y notificador
from abc import ABC, abstractmethod
from typing import Callable, Dict, List, Any

class Notifier(ABC):
    @abstractmethod
    def update(self, event: str, payload: dict) -> None: ...

class EmailNotifier(Notifier):
    def update(self, event: str, payload: dict) -> None:
        # Simulación: en producción, integrarías SMTP/API
        print(f"[EMAIL] {event}: {payload}")

class DomainEvents:
    def __init__(self) -> None:
        self._subs: Dict[str, List[Notifier]] = {}

    def subscribe(self, event: str, obs: Notifier) -> None:
        self._subs.setdefault(event, []).append(obs)

    def publish(self, event: str, payload: dict) -> None:
        for obs in self._subs.get(event, []):
            obs.update(event, payload)

# instancia global simple
events = DomainEvents()
