import random

print("Добро пожаловать в программу для угадывания чисел!")
print("Я загадал число от 1 до 100. Попробуйте угадать его.")
number_to_guess = random.randint(1, 100)  # Загаданное число
number_of_attempts = 0  # Количество попыток
number_of_attempts_limit = 10  # Лимит попыток
number_win = 0  # Количество побед

while number_of_attempts < number_of_attempts_limit:
    guess = input("Введите ваше предположение (или 'exit' для выхода): ")
    # Проверка на выход из игры
    if guess.lower() == "exit":
        print("Вы вышли из игры.")
        game_end = True
        break
    # Проверка на корректность ввода
    try:
        guess = int(guess)
    except ValueError:
        print("Пожалуйста, введите целое число.")
        continue

    number_of_attempts += 1
    # Проверка предположения
    if guess < number_to_guess:
        print("Слишком мало! Попробуйте снова.")
    elif guess > number_to_guess:
        print("Слишком много! Попробуйте снова.")
    else:
        print(f"Поздравляем! Вы угадали число {number_to_guess} за {number_of_attempts} попыток. Побед подряд {number_win + 1}.")
        number_win += 1
        print("Хотите сыграть еще раз? (да/нет)")
        play_again = input().lower()
        # Проверка на желание играть снова
        if play_again == "да":
            number_to_guess = random.randint(1, 100)
            number_of_attempts = 0
            print("Я загадал новое число от 1 до 100. Попробуйте угадать его.")
        else:
            print(f"Спасибо за игру! Побед подряд {number_win + 1}.")
            break#
