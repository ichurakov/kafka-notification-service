import enum


class ChannelEnum(str, enum.Enum):
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"
    IN_APP = "IN_APP"


class PriorityEnum(str, enum.Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class NotificationStatusEnum(str, enum.Enum):
    PENDING = "PENDING"
    QUEUED = "QUEUED"
    SENDING = "SENDING"
    SENT = "SENT"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"
    BOUNCED = "BOUNCED"
    CANCELLED = "CANCELLED"


class DigestTypeEnum(str, enum.Enum):
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"


class DigestChannelEnum(str, enum.Enum):
    EMAIL = "EMAIL"


class NotificationEventTypeEnum(str, enum.Enum):
    STUDENT_ENROLLED = "StudentEnrolled"
    CONTRACT_CREATED = "ContractCreated"
    INVOICE_ISSUED = "InvoiceIssued"
    PAYMENT_RECEIVED = "PaymentReceived"
    INVOICE_OVERDUE = "InvoiceOverdue"
    SCHEDULE_PUBLISHED = "SchedulePublished"
    SCHEDULE_CHANGED = "ScheduleChanged"
    LESSON_REMINDER = "LessonReminder"
    ASSIGNMENT_CREATED = "AssignmentCreated"
    ASSIGNMENT_GRADED = "AssignmentGraded"
    PROGRAM_APPROVED = "ProgramApproved"
    PROGRAM_REJECTED = "ProgramRejected"
    DOCUMENT_READY = "DocumentReady"
    ACT_SIGNED = "ActSigned"
    CONTRACT_TERMINATED = "ContractTerminated"


class NotificationProducerEventTypeEnum:
    SENT = "NotificationSent"
    FAILED = "NotificationFailed"
    DELIVERED = "NotificationDelivered"
    READ = "NotificationRead"
    BROADCAST_COMPLETED = "BroadcastCompleted"
