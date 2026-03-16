from abc import ABC, abstractmethod

from app.model.domain import Notification


class NotificationProvider(ABC):

    @abstractmethod
    async def send(self, notification: Notification) -> None:
        pass
