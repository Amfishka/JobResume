def calculate(primer):
    try:
        result = "Результат: " + str(eval(primer))
        return result
    except ZeroDivisionError:
        return "Ошибка: Деление на ноль"
    except SyntaxError:
        return "Ошибка: Неверный синтаксис"
    except NameError as e:
        return f"Ошибка: Нужно использовать только числа и операторы. {e}"
    except Exception as e:
        return f"Ошибка: {e}"

while True:
    print("Введите пример для вычисления (например, 2 + 2). Или введите 'exit' или 'e' для выхода.")
    primer = input()
    if primer.lower() == "exit" or primer.lower() == "e":
        break
    print(f"{calculate(primer)}")