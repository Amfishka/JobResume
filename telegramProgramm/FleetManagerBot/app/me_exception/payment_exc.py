# Ошибка платёж не найден
class PaymentNotFoundError(Exception):
    pass

# Ошибка платёж уже проверен
class PaymentAlreadyReviewedError(Exception):
    pass

# Ошибка добавления недопустимого статуса
class InvalidPaymentStatusError(Exception):
    pass