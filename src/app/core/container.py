from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from app.core.config import AppConfig
from app.core.database import init_db_engine, init_session_factory
from app.core.kafka.consumer import NotificationConsumerRunner
from app.core.kafka.producer import NotificationMessageProducer
from app.repository.notification_repository import NotificationRepository
from app.repository.notification_template_repository import NotificationTemplateRepository
from app.repository.user_notification_preference_repository import UserNotificationPreferenceRepository
from app.service.message.notification_message_handler import NotificationMessageHandler
from app.service.message.notification_message_processor import NotificationMessageProcessor
from app.service.notification_service import NotificationService
from app.service.notification_template_service import NotificationTemplateService
from app.service.provider.email_notificaiton_provider import EmailNotificationProvider
from app.service.provider.in_app_notificaiton_provider import InAppNotificationProvider
from app.service.provider.notification_provider_factory import NotificationProviderFactory
from app.service.provider.push_notificaiton_provider import PushNotificationProvider
from app.service.provider.sms_notificaiton_provider import SmsNotificationProvider
from app.service.recipient_resolver import RecipientResolver
from app.service.user_notification_preference_service import UserNotificationPreferenceService


class Container(containers.DeclarativeContainer):
    config: AppConfig = providers.Singleton(AppConfig)

    db_engine: providers.Resource[AsyncEngine] = providers.Resource(
        init_db_engine,
        host=config.provided.db_host,
        port=config.provided.db_port,
        user=config.provided.db_user,
        password=config.provided.db_password,
        db_name=config.provided.db_name,
    )

    db_session_factory: providers.Resource[async_sessionmaker] = providers.Resource(
        init_session_factory,
        engine=db_engine,
    )

    notification_repository_factory = providers.Factory(NotificationRepository, session=providers.Dependency())

    kafka_producer = providers.Resource(
        AIOKafkaProducer,
        bootstrap_servers=config.provided.kafka_broker
    )

    kafka_consumer = providers.Resource(
        AIOKafkaConsumer,
        config.provided.kafka_notification_topic,
        bootstrap_servers=config.provided.kafka_broker,
        auto_offset_reset="earliest",
        group_id="notification-service",
        enable_auto_commit=False,
    )

    notification_message_producer = providers.Singleton(
        NotificationMessageProducer,
        producer=kafka_producer,
        topic=config.provided.kafka_notification_producer_topic,
    )

    notification_service = providers.Singleton(
        NotificationService,
        notification_repository_factory=notification_repository_factory.provider,
        notification_message_producer=notification_message_producer,
    )

    user_notification_preference_repository_factory = providers.Factory(UserNotificationPreferenceRepository,
                                                                        session=providers.Dependency())

    notification_template_repository_factory = providers.Factory(NotificationTemplateRepository,
                                                                 session=providers.Dependency())

    user_notification_preference_service = providers.Singleton(
        UserNotificationPreferenceService,
        user_notification_preference_repository_factory=user_notification_preference_repository_factory.provider,
    )

    notification_template_service = providers.Singleton(
        NotificationTemplateService,
        notification_template_repository_factory=notification_template_repository_factory.provider,
    )

    recipient_resolver = providers.Singleton(
        RecipientResolver,
        user_notification_preference_service=user_notification_preference_service,
    )

    email_notification_provider = providers.Singleton(EmailNotificationProvider)
    sms_notification_provider = providers.Singleton(SmsNotificationProvider)
    push_notification_provider = providers.Singleton(PushNotificationProvider)
    in_app_notification_provider = providers.Singleton(InAppNotificationProvider)

    notification_provider_factory = providers.Singleton(
        NotificationProviderFactory,
        email_provider=email_notification_provider,
        sms_provider=sms_notification_provider,
        push_provider=push_notification_provider,
        in_app_provider=in_app_notification_provider,
    )

    notification_message_processor = providers.Singleton(
        NotificationMessageProcessor,
        recipient_resolver=recipient_resolver,
        notification_service=notification_service,
        notification_template_service=notification_template_service,
        session_factory=db_session_factory,
        notification_provider_factory=notification_provider_factory,
    )

    notification_message_handler = providers.Singleton(
        NotificationMessageHandler,
        notification_message_processor=notification_message_processor,
    )

    notification_consumer_runner = providers.Factory(
        NotificationConsumerRunner,
        consumer=kafka_consumer,
        message_handler=notification_message_handler,
    )
