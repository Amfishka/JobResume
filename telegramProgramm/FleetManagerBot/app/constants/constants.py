from enum import Enum

class PaymentStatus(Enum):
    Pending = "pending"
    Approved = "approved"
    Rejected = "rejected"

class UserRole(Enum):
    Owner = "owner"
    Admin = "admin"
    Driver = "driver"

class VehicleStatus(Enum):
    Available = "available"
    Repair = "repair"

class IncidentStatus(Enum):
    New = "new"
    In_progress = "in_progress"
    Resolved = "resolved"
    Rejected = "rejected"

class NotificationStatus(Enum):
    Pending = "pending"
    Sent = "sent"
    Failed = "failed"