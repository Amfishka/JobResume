from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from app.constants import constants as cnst


@dataclass(frozen=True, slots=True)
class PaymentDTO:
    id: int
    driver_id: int
    amount: Decimal
    status: cnst.PaymentStatus
    created_at: datetime

@dataclass(frozen=True, slots=True)
class CreatePaymentDTO:
    driver_id: int
    amount: Decimal
    payment_date: datetime