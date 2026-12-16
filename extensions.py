# Собственная функция: основной класс в поясах удалённости от центра области (для демонстрационной темы – застройка).
import numpy as np                                                          # Массивы карт классов.
import pandas as pd                                                         # Таблица пикселей и сводка по поясам.

NAME = "Доля лесов в поясах удалённости от центра области"                     # Название функции в сервисе.
RING_KM = 5                                                                 # Ширина пояса 5 км: квадрат 30 × 30 км делится на центр, ближнюю и дальнюю окраины.


def extension(maps, card, result):
    """Доля основного класса в поясах шириной RING_KM вокруг центра области за каждый период и прирост его площади."""
    focus = "леса" if "леса" in card["classes"] else card["classes"][0]     # Основной класс или первый класс темы.
    keys = sorted(maps, key=str)                                            # Периоды по порядку.
    periods = [str(k) for k in keys]                                        # Названия периодов текстом.
    first = maps[keys[0]]                                                   # Карта первого периода.
    inside = first >= 0                                                     # Пиксели внутри области интереса.
    rows, cols = np.indices(first.shape)                                    # Строка и столбец каждого пикселя.
    row0, col0 = rows[inside].mean(), cols[inside].mean()                   # Центр области интереса.
    km = np.hypot(rows - row0, cols - col0) * result["pixel_km2"] ** 0.5    # Расстояние до центра, км.
    pixels = pd.DataFrame({str(p): m[inside] == card["classes"].index(focus) for p, m in maps.items()})  # Класс в пикселе?
    pixels["пояс"] = (km[inside] // RING_KM).astype(int)                    # Номер пояса: 0 – центр.
    share = pixels.groupby("пояс").mean() * 100                             # Доля класса в поясе, %.
    area = pixels.groupby("пояс").sum() * result["pixel_km2"]               # Площадь класса в поясе, км².
    table = pd.DataFrame({"пояс, км": [f"{r * RING_KM}–{(r + 1) * RING_KM}" for r in share.index]})  # Строка на пояс.
    for p in periods:                                                       # Каждый период.
        table[f"доля {p}, %"] = share[p].round(1).values                    # Доля класса в поясе.
    if len(periods) == 2:                                                   # Два периода – есть прирост.
        table["прирост, км²"] = (area[periods[1]] - area[periods[0]]).round(1).values  # Изменение площади класса.
        best = table.loc[table["прирост, км²"].idxmax()]                    # Пояс с наибольшим приростом.
        value = f"на {best['прирост, км²']:.1f} км²".replace(".", ",")      # Прирост с десятичной запятой.
        text = f"Площадь класса «{focus}» сильнее всего выросла в поясе {best['пояс, км']} км: {value}"  # Краткий вывод.
        if best["прирост, км²"] <= 0:                                       # Прироста нет ни в одном поясе.
            text = f"Ни в одном поясе площадь класса «{focus}» не выросла"
    else:                                                                   # Один период.
        best = table.loc[table[f"доля {periods[0]}, %"].idxmax()]           # Пояс с наибольшей долей.
        value = f"{best[f'доля {periods[0]}, %']:.1f} %".replace(".", ",")  # Доля с десятичной запятой.
        text = f"Наибольшая доля класса «{focus}» – в поясе {best['пояс, км']} км: {value}"  # Краткий вывод.
    return {"name": NAME, "table": table.to_dict("records"), "text": text}
