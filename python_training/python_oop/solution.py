def categorize_temperature(temp: float) -> str:
    """
    Определяет категорию температуры в градусах Цельсия.

    :param temp: температура
    :return: "freezing", "cold", "cool", "warm" или "hot"
    """

    if temp <= 0:
        return "freezing"
    elif temp <= 10:
        return "cold"
    elif temp <= 20:
        return "cool"
    elif temp <= 30:
        return "warm"
    else:
        return "hot"
