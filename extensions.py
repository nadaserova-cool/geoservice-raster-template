
import geopandas as gpd                                                      # Массивы – таблицей полигонов.
from rasterio import Affine                                                  # Пиксель → метры от угла карты.
from rasterio.features import shapes                                         # Маска класса → полигоны.
from shapely.geometry import shape                                           # Полигон из словаря GeoJSON.

NAME = "Массивы класса"                                                      # Название функции в сервисе.
CLASS = "леса"                                                            # Класс массивов.
MIN_KM2 = 0.1                                                                # Массив – от 0,1 км² (10 га): отдельные деревья и небольшие рощи меньше.


def extension(maps, card, result):
    """Число, общая и средняя площадь массивов класса CLASS площадью от MIN_KM2 – за каждый период."""
    cls = CLASS if CLASS in card["classes"] else card["focus"] or card["classes"][0]  # Нет класса в теме – основной или первый.
    side = result["pixel_km2"] ** 0.5 * 1000                                 # Сторона пикселя, м.
    table = []                                                               # Строка на каждый период.
    for period in sorted(maps, key=str):                                     # Каждый период.
        mask = (maps[period] == card["classes"].index(cls)).astype("uint8")  # Маска класса: 1 – класс.
        polygons = [shape(g) for g, _ in shapes(mask, mask=mask == 1, transform=Affine(side, 0, 0, 0, -side, 0))]  # Связные области класса – полигоны.
        km2 = gpd.GeoSeries(polygons).area / 1e6                             # Площадь каждого массива, км².
        big = km2[km2 >= MIN_KM2]                                            # Массивы не меньше порога.
        table.append({"период": str(period), "массивов": len(big), "площадь, км²": round(big.sum(), 1),  # Строка таблицы.
                      "средняя площадь, км²": round(big.mean(), 2) if len(big) else 0})  # Без массивов – 0, не NaN.
    last = table[-1]                                                         # Последний период.
    text = (f"Массивов класса «{cls}» от {MIN_KM2} км² в периоде {last['период']}: {last['массивов']}" +
            (f", средняя площадь {last['средняя площадь, км²']} км²" if last["массивов"] else ""))  # Краткий вывод.
    return {"name": NAME, "table": table, "text": text.replace(".", ",")}    # Результат функции для сервиса.
