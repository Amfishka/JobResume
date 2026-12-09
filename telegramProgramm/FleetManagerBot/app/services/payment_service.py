from app.dto.payment import CreatePaymentDTO
from app.unitOfWork.interfaces.uow import UnitOfWork
from app.constants import constants as cnst
from app.me_exception.payment_exc import InvalidPaymentStatusError, PaymentAlreadyReviewedError, PaymentNotFoundError

class PaymentService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_payment(self, payment_dto: CreatePaymentDTO) -> int:
        async with self.uow:
            payment_id = await self.uow.payments.add_payment(payment_dto)
            await self.uow.commit()
        return payment_id

    async def review_payment(
            self,
            payment_id: int,
            admin_id: int,
            status: cnst.PaymentStatus
    ) -> None:
        if status not in (
            cnst.PaymentStatus.Approved,
            cnst.PaymentStatus.Rejected
        ):
            raise InvalidPaymentStatusError()
        async with self.uow:
            payment = await self.uow.payments.get_payment_by_id(payment_id)
            if payment is None:
                raise PaymentNotFoundError()
            if payment.status is not cnst.PaymentStatus.Pending:
                raise PaymentAlreadyReviewedError()

            await self.uow.payments.review_payment(
                payment_id=payment_id,
                admin_id=admin_id,
                status=status
            )
            await self.uow.commit()


