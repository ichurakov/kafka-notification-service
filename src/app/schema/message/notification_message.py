import enum
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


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


class NotificationMessage(BaseModel):
    event_type: NotificationEventTypeEnum
    timestamp: datetime
    data: dict[str, Any] = Field(default_factory=dict)
