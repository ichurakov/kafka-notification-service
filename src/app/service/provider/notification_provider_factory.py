from app.model.enum import ChannelEnum
from app.service.provider.notification_provider import NotificationProvider


class NotificationProviderFactory:

    def __init__(
            self,
            email_provider: NotificationProvider,
            sms_provider: NotificationProvider,
            push_provider: NotificationProvider,
            in_app_provider: NotificationProvider,
    ):
        self._providers: dict[ChannelEnum, NotificationProvider] = {
            ChannelEnum.EMAIL: email_provider,
            ChannelEnum.SMS: sms_provider,
            ChannelEnum.PUSH: push_provider,
            ChannelEnum.IN_APP: in_app_provider,
        }

    def get_provider(self, channel: ChannelEnum) -> NotificationProvider:
        provider = self._providers.get(channel)
        if provider is None:
            raise ValueError(f"Unsupported notification channel: {channel}")
        return provider