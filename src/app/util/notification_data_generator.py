import random
import string

from app.model.enum import ChannelEnum
from app.schema.recipient import RecipientPersonalData


class NotificationDataGenerator:

    @staticmethod
    def generate_subject() -> str:
        return "Subject ".join(random.choices(string.ascii_letters, k=10))

    @staticmethod
    def generate_body(recipient_personal_data: RecipientPersonalData, channel: ChannelEnum) -> str:
        name = f"{recipient_personal_data.name} {recipient_personal_data.surname}"
        if channel == ChannelEnum.EMAIL:
            return f"Dear <b>{name}</b><br>".join(random.choices(string.ascii_letters, k=20))
        else:
            return f"Dear {name}\n".join(random.choices(string.ascii_letters, k=10))
