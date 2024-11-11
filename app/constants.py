import enum

# Running Environment
TESTING_ENVIRONMENT = "testing"
PRODUCTION_ENVIRONMENT = "production"
UAT_ENVIRONMENT = "uat"
DEVELOPMENT_ENVIRONMENT = "development"


class SmsDeliveryStatusEnum(enum.Enum):
    sent_to_provider = "sent_to_provider"
    part_sent_to_provider = "part_sent_to_provider"
    not_sent_to_provider = "not_sent_to_provider"


class SenderIdStatusEnum(enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class SmsTypeEnum(enum.Enum):
    single = "single"
    bulk = "bulk"


class RegularExpression(enum.Enum):
    phone_number = r"(((02)[034567]|(05)[0345679])\d{7}$)|((\+233)((2)[034567]|(5)[0345679])\d{7}$)"  # noqa
    placeholder = r"^(\d|\w)+$"


class SortOrderEnum(enum.Enum):
    asc = "asc"
    desc = "desc"


class SmsProviderEnum(enum.Enum):
    vodafone = "vodafone"
    mtn = "mtn"
    airtel_tigo = "airtel_tigo"


class SmsRouteEnum(enum.Enum):
    vodafone = "vodafone"
    airtel_tigo = "airtel_tigo"
    sms_eagle = "sms_eagle"
    wire_pick = "wire_pick"
    npontu = "npontu"


class PlanTypeEnum(enum.Enum):
    is_daily = "is_daily"
    is_monthly = "is_monthly"
    is_yearly = "is_yearly"


SMPP_RESPONSE_STATUSES = {
    1: "enroute",
    2: "delivered",
    3: "expired",
    4: "deleted",
    5: "undeliverable",
    6: "accepted",
    7: "unknown",
    8: "rejected",
    "DELIVRD": "delivered",
    "EXPIRED": "expired",
    "DELETED": "deleted",
    "UNDELIV": "undeliverable",
    "ACCEPTD": "accepted",
    "UNKNOWN": "unknown",
    "REJECTD": "rejected",
    "SERVER_ERROR": "server_error",
}


WIRE_PICK_RESPONSE_STATUSES = {
    "ABS": "absent_subscriber",
    "ACT": "accepted",
    "BLO": "destination_number_blocked",
    "DLG": "delivered_to_upstream_gateway",
    "DLV": "delivered_to_recipient",
    "DUP": "duplicate_message",
    "ERD": "error_delivering_message",
    "EXP": "message_expired",
    "INF": "invalid_affiliate",
    "IPR": "in_process",
    "LEN": "message_too_long",
    "MAX": "daily_limit_reached",
    "NSF": "out_of_credit",
    "PDLV": "delivered_to_recipient_handset",
    "PERR": "error_sending_to_smartphone",
    "PXP": "password_expired",
    "SND": "sender_id_unregistered",
    "USD": "unknown_subscriber",
}

NPONTU_RESPONSE_STATUSES = {
    0: "successful",
    401: "invalid_credentials",
    402: "missing_required_fields",
    403: "insufficient_balance",
    404: "not_routable",
    500: "others",
}

GATEWAY_SUCCESS_STATUS = [
    "accepted",
    "enroute",
    "successful",
    "delivered_to_recipient",
    "delivered",
]

SINGLE_SMS_TRACKER = "tracked_sms_records"
BULK_SMS_TRACKER = "tracked_bulk_sms_records"
DELIVERY_TRACKER = "tracked_delivery_records"
PROVIDER_TRACKER = "tracked_provider_records"

SMS_CHARACTER_LIMIT = 160 * 4
SMS_BATCH_SIZE = 10000


class OdooSmsStatusEnum(enum.Enum):
    wrong_number_format = "wrong_number_format"
    delivered = "delivered"
    server_error = "server_error"
    not_delivered = "not_delivered"
    sent = "sent"


class MessageTypeEnum(enum.Enum):
    otp = "otp"
    password = "password"
    order = "order"
    delivery = "delivery"
    marketing = "marketing"
    generic = "generic"


class ProviderReportStatusEnum(enum.Enum):
    successful = "successful"
    failed = "failed"
