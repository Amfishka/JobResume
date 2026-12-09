from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.dto.payment import CreatePaymentDTO, PaymentDTO
from app.repository.intarfaces.payment_rep import PaymentRepository
from app.constants import constants as cnst
from app.database.models.models_database import Payment

class SqlAlchemyPaymentRepository(PaymentRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    # Добавление платежа
    async def add_payment(self, payment_dto: CreatePaymentDTO) -> int:
        payment = Payment(
            driver_id=payment_dto.driver_id,
            amount=payment_dto.amount,
            status=cnst.PaymentStatus.Pending,
            payment_date=payment_dto.payment_date
        )
        self.session.add(payment)
        await self.session.flush()
        return payment.id

    # Получить платёж по id
    async def get_payment_by_id(self, payment_id: int) -> PaymentDTO | None:
        statement = select(Payment).where(Payment.id == payment_id)
        result = await self.session.execute(statement)
        payment_model = result.scalar_one_or_none()

        if payment_model is None:
            return None

        return PaymentDTO(
            id=payment_model.id,
            driver_id=payment_model.driver_id,
            amount=payment_model.amount,
            status=payment_model.status,
            created_at=payment_model.created_at
        )

    # Проверить платёж
    async def review_payment(
        self,
        payment_id: int,
        admin_id: int,
        status: cnst.PaymentStatus
    ) -> None:
        statement = select(Payment).where(Payment.id == payment_id)
        result = await self.session.execute(statement)
        payment_model = result.scalar_one_or_none()

        if payment_model is None:
            return

        payment_model.reviewed_by = admin_id
        payment_model.status = status
        payment_model.reviewed_at = datetime.now(timezone.utc)

