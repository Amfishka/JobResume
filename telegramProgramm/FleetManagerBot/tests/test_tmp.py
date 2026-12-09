from datetime import datetime, timezone

import pytest
from sqlalchemy import select, text

from app.database.models.models_database import Driver, Payment
from setting.config import settings
from app.database.session import get_session
from app.unitOfWork.sqlalchemy_uow import SqlAlchemyUnitOfWork
from app.services.payment_service import PaymentService
from app.constants import constants as cnst
from app.me_exception.payment_exc import InvalidPaymentStatusError, PaymentNotFoundError, PaymentAlreadyReviewedError

def test_env():
    assert settings.db_host == "localhost"
    assert settings.db_port == 5432
    assert settings.db_name == "fleet_manager_test"
    assert settings.db_user == "fleet_user"

def test_database_url():
    assert settings.database_url.drivername == "postgresql+psycopg"
    assert settings.database_url.host == "localhost"
    assert settings.database_url.port == 5432
    assert settings.database_url.database == "fleet_manager_test"
    assert settings.database_url.username == "fleet_user"


async def test_db_connect_async(session):
    result = await session.execute(text("SELECT 1"))
    assert result.scalar_one_or_none() == 1

async def test_sqlalchemy_uow(session):
    uow = SqlAlchemyUnitOfWork(session)
    assert uow.payments is uow.payments
    assert uow.payments.session is session

async def test_add_payments_uow_sqlalchemy(session, test_session_factory, driver, create_payment_dto):
    uow = SqlAlchemyUnitOfWork(session)
    payment_service = PaymentService(uow)
    payment_id = await payment_service.create_payment(create_payment_dto)
    async with test_session_factory() as verify_session:
        verify_uow = SqlAlchemyUnitOfWork(verify_session)
        payment = await verify_uow.payments.get_payment_by_id(payment_id)
    assert payment is not None
    assert payment.driver_id == driver.id
    assert payment.amount == 3000
    assert payment.status == cnst.PaymentStatus.Pending

async def test_driver_transaction_rollback(test_session_factory, driver):
    driver_id = driver.id
    # Проверяем, что водитель виден из другой сессии
    async with test_session_factory() as verify_session:
        result = await verify_session.execute(
            select(Driver).where(Driver.id == driver_id)
        )
        assert result.scalar_one_or_none() is not None

async def test_payment_was_rolled_back(test_session_factory):
    async with test_session_factory() as verify_session:
        result = await verify_session.execute(
            select(Payment)
        )
        payments = result.scalars().all()

        assert payments == []

async def test_get_payment_by_id(session, test_session_factory, driver, create_payment_dto):
    uow = SqlAlchemyUnitOfWork(session)
    payment_service = PaymentService(uow)
    payment_id = await payment_service.create_payment(create_payment_dto)
    async with test_session_factory() as verify_session:
        verify_uow = SqlAlchemyUnitOfWork(verify_session)
        payment = await verify_uow.payments.get_payment_by_id(payment_id)
    assert payment is not None
    assert payment_id == payment.id
    assert driver.id == payment.driver_id
    assert create_payment_dto.amount == payment.amount
    assert payment.status == cnst.PaymentStatus.Pending
    assert payment.created_at is not None

async def test_get_payment_by_id_not_found(session, test_session_factory):
    uow = SqlAlchemyUnitOfWork(session)
    payment_service = PaymentService(uow)
    async with test_session_factory() as verify_session:
        verify_uow = SqlAlchemyUnitOfWork(verify_session)
        payment = await verify_uow.payments.get_payment_by_id(999)
    assert payment is None

async def test_review_payment_approved(test_session_factory, create_payment_dto, admin):
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        payment_id = await payment_service.create_payment(create_payment_dto)
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        await payment_service.review_payment(
            payment_id=payment_id,
            admin_id=admin.id,
            status=cnst.PaymentStatus.Approved
        )
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment = await uow.payments.get_payment_by_id(payment_id)
        assert payment is not None
        assert payment.id == payment_id
        assert payment.status == cnst.PaymentStatus.Approved

async def test_review_payment_not_found(test_session_factory, admin):
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        with pytest.raises(PaymentNotFoundError):
            await payment_service.review_payment(
                payment_id=999,
                admin_id=admin.id,
                status=cnst.PaymentStatus.Approved
            )

async def test_review_payment_already_reviewed(test_session_factory, admin, create_payment_dto):
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        payment_id = await payment_service.create_payment(create_payment_dto)
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        await payment_service.review_payment(
            payment_id=payment_id,
            admin_id=admin.id,
            status=cnst.PaymentStatus.Approved
        )
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        with pytest.raises(PaymentAlreadyReviewedError):
            await payment_service.review_payment(
                payment_id=payment_id,
                admin_id=admin.id,
                status=cnst.PaymentStatus.Rejected
            )
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        payment_check = await uow.payments.get_payment_by_id(payment_id)
        assert payment_check is not None
        assert payment_check.status == cnst.PaymentStatus.Approved

async def test_review_payment_invalid_status(test_session_factory, admin):
    async with test_session_factory() as session:
        uow = SqlAlchemyUnitOfWork(session)
        payment_service = PaymentService(uow)
        with pytest.raises(InvalidPaymentStatusError):
            await payment_service.review_payment(
                payment_id=1,
                admin_id=admin.id,
                status=cnst.PaymentStatus.Pending
            )