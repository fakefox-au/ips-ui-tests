# Дашборд показывает глюкозу с точностью до одного знака (value.toFixed(1))
def format_glucose_for_display(value: float) -> str:
    return f"{value:.1f}"
