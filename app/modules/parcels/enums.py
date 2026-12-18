from enum import StrEnum


class ParcelStatus(StrEnum):
    CREATED = "created"
    COLLECTED = "collected"
    IN_STOCK = "in_stock"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"


class ParcelPriority(StrEnum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
