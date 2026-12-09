from typing import Protocol

from app.dto.payment import PaymentDTO, CreatePaymentDTO
from app.constants import constants as cnst

class PaymentRepository(Protocol):

    # Добавление платежа возвращает id созданного платежа
    async def add_payment(self, payment_dto: CreatePaymentDTO) -> int:
        ...

    # Получить платёж по id
    async def get_payment_by_id(self, payment_id: int) -> PaymentDTO | None:
        ...

    # Проверить платёж
    async def review_payment(
        self,
        payment_id: int,
        admin_id: int,
        status: cnst.PaymentStatus
    ) -> None:
        ...