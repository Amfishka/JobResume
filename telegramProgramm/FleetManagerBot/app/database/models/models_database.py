from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, CheckConstraint, Date, DateTime, Enum as sqlEnum, ForeignKey, Index, Integer, Numeric, String, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base
from app.constants import constants as cnst

# Названия таблиц
tn_paynents = "payments"
tn_vehicle_assignments = "vehicle_assignments"
tn_mileage_records = "mileage_records"
tn_vehicles = "vehicles"
tn_rent_accruals = "rent_accruals"
tn_payment_allocations = "payment_allocations"
tn_maintenances = "maintenances"
tn_vehicle_documents = "vehicle_documents"
tn_driver_documents = "driver_documents"
tn_incidents = "incidents"
tn_incident_files = "incident_files"
tn_notifications = "notifications"
tn_users = "users"
tn_drivers = "drivers"

# ids для внешних ключей
ids_drivers = "drivers.id"
ids_vehicles = "vehicles.id"
ids_vehicle_assignments = "vehicle_assignments.id"
ids_payments = "payments.id"
ids_rent_accruals = "rent_accruals.id"
ids_incident = "incidents.id"
ids_users = "users.id"

# Таблица платежей
class Payment(Base):
    __tablename__ = tn_paynents

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний ключ на drivers
    driver_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(ids_drivers),
        nullable=False
    )
    # Сумма платежа
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )
    # Дата платежа
    payment_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    # Состояние платежа "pending" - ожидает проверки администратором, "approved" - подтверждён, "rejected" - отклонён,
    status: Mapped[cnst.PaymentStatus] = mapped_column(
        sqlEnum(cnst.PaymentStatus, values_callable=lambda x: [e.value for e in x] ,name="payment_status"),
        nullable=False
    )
    # Путь к чеку в файловом хранилище
    storage_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # Идентификатор файла в Telegram
    telegram_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # ID администратора, проверившего платёж
    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey(ids_users),
        nullable=True
    )
    # Дата проверки
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    # Комментарий администратора
    comment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    # Дата создания платежа
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
    __table_args__ = (
        # Сумма платежа не может быть отрицательной
        CheckConstraint(
            "amount > 0",
            name="ck_amount_positive"
        ),
        CheckConstraint(
            "status != 'approved' OR "
            "(reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)",
            name="ck_approved_status"
        )
    )

# Таблица история закрепления автомобилей за водителями
class VehicleAssignment(Base):
    __tablename__ = tn_vehicle_assignments

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний ключ на id машины
    vehicle_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(ids_vehicles),
        nullable=False
    )
    # Внешний ключ на id водителя
    driver_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(ids_drivers),
        nullable=False
    )
    # Дата начала назначения
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    # Дата окончания назначения
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    #  Дата создания записи
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        # Ограничение чтобы дата окончания была больше даты начала
        CheckConstraint(
            "ended_at IS NULL OR ended_at >= started_at",
            name="ck_assignment_dates"
        ),
        # Ограничения у одного автомобиля не будет двух активных назначений
        Index(
            "unique_active_vehicle",
            "vehicle_id",
            unique=True,
            postgresql_where=text("ended_at IS NULL")
        ),
        # у одного водителя не будет двух активных назначений;
        Index(
            "unique_active_driver",
            "driver_id",
            unique=True,
            postgresql_where=text("ended_at IS NULL")
        )
    )

# Записи пробега
class MileageRecord(Base):
    __tablename__ = tn_mileage_records

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний ключ на id машины
    vehicle_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(ids_vehicles),
        nullable=False
    )
    # Внешний ключ на водителя
    driver_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(ids_drivers),
        nullable=False
    )
    # Показание одометра
    mileage: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    # Ключ файла во внешнем файловом хранилище
    storage_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # ссылки на файл в telegram
    telegram_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # Дата передачи показаний
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    # Дата сохранения
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        # Пробег не может быть отрицательной
        CheckConstraint(
            "mileage >= 0",
            name="ck_mileage_non_negative"
        ),
    )

# Информация об автомобилях
class Vehicle(Base):
    __tablename__ = tn_vehicles

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Марка
    brand: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    # Модель
    model: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    # Год выпуска
    year : Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    #  Государственный номер
    license_plate: Mapped[str] = mapped_column(
        String(15),
        nullable=False,
        unique=True
    )
    # VIN
    vin: Mapped[str] = mapped_column(
        String(17),
        nullable=False,
        unique=True
    )
    # Текущий пробег
    current_mileage: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0")
    )
    # Статус автомобиля
    status: Mapped[cnst.VehicleStatus] = mapped_column(
        sqlEnum(cnst.VehicleStatus, values_callable=lambda x: [e.value for e in x], name="vehicle_status"),
        nullable=False
    )
    # Стоимость приобретения
    purchase_price: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True
    )
    # Активен ли автомобиль
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )
    # Дата добавления
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        # Пробег не может быть отрицательной
        CheckConstraint(
            "current_mileage >= 0",
            name="ck_current_mileage_non_negative"
        ),
        # Год не может быть меньше 1980
        CheckConstraint(
            "year >= 1980",
            name="ck_year_correct"
        ),
        # Цена не может быть отрицательной
        CheckConstraint(
            "purchase_price >= 0",
            name="ck_purchase_price_non_negative"
        ),
    )

# начисления аренды
class RentAccrual(Base):
    __tablename__ = tn_rent_accruals

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний ключ на назначение автомобиля водителю
    assignment_id: Mapped[int] = mapped_column(
        ForeignKey(ids_vehicle_assignments),
        nullable=False
    )
    # Сумма начисления
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )
    # Начало периода
    period_start: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
    # Конец периода
    period_end: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
    # Срок оплаты
    due_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        # Сумма начисления должна быть положительной
        CheckConstraint(
            "amount > 0",
            name="ck_amount_positive"
        ),
        # Период окончания не может быть меньше периода начала
        CheckConstraint(
            "period_end >= period_start",
            name="ck_period_end_more_than_period_start"
        ),
    )

# таблица распределения платежей по начислениям
class PaymentAllocation(Base):
    __tablename__ = tn_payment_allocations

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Вненшний ключ на payments
    payment_id: Mapped[int] = mapped_column(
        ForeignKey(ids_payments),
        nullable=False
    )
    # Вненшний ключ на rentAcrual
    accrual_id: Mapped[int] = mapped_column(
        ForeignKey(ids_rent_accruals),
        nullable=False
    )
    # Сумма платежа
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        # Сумма начисления должна быть положительной
        CheckConstraint(
            "amount > 0",
            name="ck_amount_positive"
        ),
        # Пара id платежа и начисление аренды уникальны
        UniqueConstraint(
            "payment_id",
            "accrual_id",
            name="uq_payment_accrual"
        )
    )

# Таблица техническое обслуживание
class Maintenance(Base):
    __tablename__ = tn_maintenances

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Вненшний ключ на vehicle
    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey(ids_vehicles),
        nullable=False
    )
    # Пробег при обслуживании
    mileage_at_service: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    # Тип обслуживания
    service_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    # Описание работ
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    # Стоимость
    cost: Mapped[Decimal] = mapped_column(
        Numeric(12,2),
        nullable=False
    )
    # Дата обслуживания
    service_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )
    # Пробег следующего ТО
    next_service_mileage: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )
    # Дата следующего ТО
    next_service_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        CheckConstraint(
            "mileage_at_service >= 0",
            name="ck_mileage_at_service_not_negative"
        ),
        CheckConstraint(
            "cost >= 0",
            name="ck_cost_not_negative"
        ),
        CheckConstraint(
            "next_service_mileage IS NULL OR next_service_mileage >= mileage_at_service",
            name="ck_next_service_mileage_more_than_mileage_at_service"
        )
    )

# Документы Автомобиля
class VehicleDocument(Base):
    __tablename__ = tn_vehicle_documents

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Вненшний ключ на vehicle
    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey(ids_vehicles),
        nullable=False
    )
    # Тип документа
    document_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    # Номер документа
    document_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )
    # идентификатор файла в нашем файловом хранилище.
    storage_key: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    # идентификатор файла в Telegram.
    telegram_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # даты выдачи
    issued_at: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )
    # дата окончания документа
    expires_at: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )
    # дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
    # Активен
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    __table_args__ = (
        CheckConstraint(
            "expires_at IS NULL OR issued_at IS NULL OR expires_at >= issued_at",
            name="ck_vehicle_document_dates"
        ),
    )

# Документы Водителя
class DriverDocument(Base):
    __tablename__ = tn_driver_documents

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Вненшний ключ на driver
    driver_id: Mapped[int] = mapped_column(
        ForeignKey(ids_drivers),
        nullable=False
    )
    # Тип документа
    document_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    # Номер документа
    document_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )
    # идентификатор файла в нашем файловом хранилище.
    storage_key: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    #  идентификатор файла в Telegram.
    telegram_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # даты выдачи
    issued_at: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )
    # дата окончания документа
    expires_at: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )
    # дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
    # Активен
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    __table_args__ = (
        CheckConstraint(
            "expires_at IS NULL OR issued_at IS NULL OR expires_at >= issued_at",
            name="ck_driver_document_dates"
        ),
    )

# Инциденты автомобилей
class Incident(Base):
    __tablename__ = tn_incidents

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Вненшний ключ на driver
    driver_id: Mapped[int] = mapped_column(
        ForeignKey(ids_drivers),
        nullable=False
    )
    # Вненшний ключ на vehicle
    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey(ids_vehicles),
        nullable=False
    )
    # Название
    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )
    # Описание
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    # Статус
    status: Mapped[cnst.IncidentStatus] = mapped_column(
        sqlEnum(cnst.IncidentStatus, values_callable=lambda x: [e.value for e in x], name="incident_status"),
        nullable=False
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
    # Дата завершения
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    # Ответственный за завершение
    resolved_by: Mapped[int | None] = mapped_column(
        ForeignKey(ids_users),
        nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "status != 'resolved' OR "
            "(resolved_at IS NOT NULL AND resolved_by IS NOT NULL)",
            name="ck_resolved_status"
        ),
    )

# Фото Инцидентов с автомобилями
class IncidentFile(Base):
    __tablename__ = tn_incident_files

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний ключ на incidents
    incident_id: Mapped[int] = mapped_column(
        ForeignKey(ids_incident),
        nullable=False
    )
    # идентификатор файла в нашем файловом хранилище
    storage_key: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    # идентификатор файла в Telegram.
    telegram_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

# Таблица уведомлений
class Notification(Base):
    __tablename__ = tn_notifications

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний ключ на users
    user_id: Mapped[int] = mapped_column(
        ForeignKey(ids_users),
        nullable=False
    )
    # Тип уведомления
    notification_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    # Сообщение
    message: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    # Дата планирования отправки сообщения
    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    # Дата отправки
    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    # Статус
    status: Mapped[cnst.NotificationStatus] = mapped_column(
        sqlEnum(cnst.NotificationStatus, values_callable=lambda x: [e.value for e in x], name="notification_status"),
        nullable=False
    )
    # Сообщение ошибки
    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    __table_args__ = (
        # у одного напоминания не будет двух активных назначений;
        Index(
            "ix_notification_status_scheduled",
            "status",
            "scheduled_at"
        ),
        CheckConstraint(
            "status != 'sent' OR sent_at IS NOT NULL",
            name="ck_notification_sent_at"
        ),
    )

# Табоица пользователей телеграмм
class User(Base):
    __tablename__ = tn_users

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Telegram ID пользователя
    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        nullable=False
    )

    # Имя пользователя
    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    # Роль пользователя
    role: Mapped[cnst.UserRole] = mapped_column(
        sqlEnum(cnst.UserRole,values_callable=lambda x: [e.value for e in x], name="user_role"),
        nullable=False
    )

    # Активен ли пользователь
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )

    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

# Таблица водителей
class Driver(Base):
    __tablename__ = tn_drivers

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    # Внешний клюя на users
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey(ids_users),
        nullable=True,
        unique=True
    )
    # Полное имя
    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )
    # Номер телефона
    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )
    # Номер лицензии
    license_number: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )
    # Активен ли пользователь
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("true")
    )
