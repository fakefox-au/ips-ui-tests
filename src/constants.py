BASE_URL = "https://ips.alexgallax-edu.ru"
DASHBOARD_URL = f"{BASE_URL}/dashboard"

API_TIMEOUT = 10.0
UI_UPDATE_TIMEOUT_MS = 10_000

BROWSER_HEADLESS = True

GLUCOSE_UNIT = "mmol/L"

# Подписи уровней глюкозы под текущим значением на дашборде
LABEL_NORMAL = "Норма"
LABEL_LOW = "Низкий"
LABEL_HIGH = "Высокий"

# Ответы поля Devpanel
DEVPANEL_SUCCESS_MESSAGE = "✓ Отправлено"
DEVPANEL_INVALID_NUMBER_MESSAGE = "Введите корректное число"
NON_NUMERIC_GLUCOSE_INPUT = "abc"
NEGATIVE_GLUCOSE_INPUT = "-5"
EMPTY_GLUCOSE_INPUT = ""
# Десятичная запятая принимается полем Devpanel и заменяется на точку
COMMA_DECIMAL_GLUCOSE_INPUT = "5,5"

NO_GLUCOSE_DISPLAY = "--"

# Значения глюкозы для отправки через Devpanel.
# Границы уровней на стенде: low <= 4.5, normal 4.6-9.9, high >= 10.0.
# Отступление от каждой границы - одинаковый шаг 0.1.
GLUCOSE_DEEP_LOW = 2.0
GLUCOSE_BELOW_LOW_BOUNDARY = 4.4
GLUCOSE_ON_LOW_BOUNDARY = 4.5
GLUCOSE_ABOVE_LOW_BOUNDARY = 4.6
GLUCOSE_TYPICAL_NORMAL = 5.5
GLUCOSE_BELOW_HIGH_BOUNDARY = 9.9
GLUCOSE_ON_HIGH_BOUNDARY = 10.0
GLUCOSE_ABOVE_HIGH_BOUNDARY = 10.1
GLUCOSE_DEEP_HIGH = 20.0
GLUCOSE_EXTREMELY_HIGH = 1000.0
GLUCOSE_ZERO = 0.0
# Граница unsigned 64-bit и значение на 1 больше: в double (число с плавающей
# точкой на сервере и в JS) оба округляются до одного и того же значения
# 18446744073709551616. Целые числа, чтобы ввод в Devpanel был точным литералом.
GLUCOSE_UINT64_MAX = 2**64
GLUCOSE_UINT64_MAX_PLUS_ONE = 2**64 + 1
