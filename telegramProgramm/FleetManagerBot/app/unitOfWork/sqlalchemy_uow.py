from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession
from app.repository.sqlalchemy.payment_rep import SqlAlchemyPaymentRepository

class SqlAlchemyUnitOfWork:
    def __init__(self, session: AsyncSession):
        self.session = session
        self._payments: SqlAlchemyPaymentRepository | None = None
        self._committed: bool = False

    @property
    def payments(self) -> SqlAlchemyPaymentRepository:
        if self._payments is None:
            self._payments = SqlAlchemyPaymentRepository(self.session)

        return self._payments

    async def commit(self) -> None:
        await self.session.commit()
        self._committed = True

    async def rollback(self) -> None:
        await self.session.rollback()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self,
                    exc_type: type[BaseException] | None,
                    exc: BaseException | None,
                    tb: TracebackType | None
    ) -> None:
        if exc_type is not None or not self._committed:
            await self.rollback()