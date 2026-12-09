from types import TracebackType
from typing import Protocol, Self

from app.repository.intarfaces.payment_rep import PaymentRepository

class UnitOfWork(Protocol):
    @property
    def payments(self) -> PaymentRepository:
        ...

    async def commit(self) -> None:
        ...

    async def rollback(self) -> None:
        ...

    async def __aenter__(self) -> Self:
        ...

    async def __aexit__(self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None
    ) -> None:
        ...