"""Локализация учебного датасета под российский рынок."""

from __future__ import annotations

import hashlib

import pandas as pd

from src.config import BRL_TO_RUB

# Крупные бразильские рынки соответствуют крупным регионам России.
STATE_TO_REGION = {
    "SP": "Москва",
    "RJ": "Санкт-Петербург",
    "MG": "Московская область",
    "RS": "Краснодарский край",
    "PR": "Свердловская область",
    "SC": "Республика Татарстан",
    "BA": "Новосибирская область",
    "DF": "Нижегородская область",
    "GO": "Ростовская область",
    "ES": "Самарская область",
    "PE": "Челябинская область",
    "CE": "Республика Башкортостан",
    "PA": "Красноярский край",
    "MT": "Воронежская область",
    "MA": "Пермский край",
    "PB": "Волгоградская область",
    "MS": "Саратовская область",
    "PI": "Тюменская область",
    "RN": "Иркутская область",
    "AL": "Приморский край",
    "SE": "Хабаровский край",
    "TO": "Калининградская область",
    "RO": "Ярославская область",
    "AM": "Тульская область",
    "AC": "Калужская область",
    "AP": "Тверская область",
    "RR": "Смоленская область",
}

REGION_CITIES = {
    "Москва": ["Москва"],
    "Санкт-Петербург": ["Санкт-Петербург", "Колпино", "Пушкин", "Петергоф", "Кронштадт"],
    "Московская область": ["Подольск", "Балашиха", "Химки", "Мытищи", "Королёв", "Люберцы", "Красногорск", "Одинцово"],
    "Краснодарский край": ["Краснодар", "Сочи", "Новороссийск", "Армавир", "Анапа"],
    "Свердловская область": ["Екатеринбург", "Нижний Тагил", "Каменск-Уральский", "Первоуральск"],
    "Республика Татарстан": ["Казань", "Набережные Челны", "Альметьевск", "Нижнекамск"],
    "Новосибирская область": ["Новосибирск", "Бердск", "Искитим", "Куйбышев"],
    "Нижегородская область": ["Нижний Новгород", "Дзержинск", "Арзамас", "Саров"],
    "Ростовская область": ["Ростов-на-Дону", "Таганрог", "Шахты", "Волгодонск", "Новочеркасск"],
    "Самарская область": ["Самара", "Тольятти", "Сызрань", "Новокуйбышевск"],
    "Челябинская область": ["Челябинск", "Магнитогорск", "Златоуст", "Миасс"],
    "Республика Башкортостан": ["Уфа", "Стерлитамак", "Салават", "Нефтекамск"],
    "Красноярский край": ["Красноярск", "Норильск", "Ачинск", "Канск"],
    "Воронежская область": ["Воронеж", "Борисоглебск", "Россошь", "Лиски"],
    "Пермский край": ["Пермь", "Березники", "Соликамск", "Чайковский"],
    "Волгоградская область": ["Волгоград", "Волжский", "Камышин", "Михайловка"],
    "Саратовская область": ["Саратов", "Энгельс", "Балаково", "Балашов"],
    "Тюменская область": ["Тюмень", "Тобольск", "Ишим", "Ялуторовск"],
    "Иркутская область": ["Иркутск", "Братск", "Ангарск", "Усть-Илимск"],
    "Приморский край": ["Владивосток", "Уссурийск", "Находка", "Артём"],
    "Хабаровский край": ["Хабаровск", "Комсомольск-на-Амуре", "Амурск", "Советская Гавань"],
    "Калининградская область": ["Калининград", "Советск", "Черняховск", "Балтийск"],
    "Ярославская область": ["Ярославль", "Рыбинск", "Тутаев", "Переславль-Залесский"],
    "Тульская область": ["Тула", "Новомосковск", "Донской", "Алексин"],
    "Калужская область": ["Калуга", "Обнинск", "Людиново", "Киров"],
    "Тверская область": ["Тверь", "Ржев", "Вышний Волочёк", "Кимры"],
    "Смоленская область": ["Смоленск", "Вязьма", "Рославль", "Ярцево"],
}

REGION_POSTAL_PREFIX = {
    "Москва": 101,
    "Санкт-Петербург": 190,
    "Московская область": 141,
    "Краснодарский край": 350,
    "Свердловская область": 620,
    "Республика Татарстан": 420,
    "Новосибирская область": 630,
    "Нижегородская область": 603,
    "Ростовская область": 344,
    "Самарская область": 443,
    "Челябинская область": 454,
    "Республика Башкортостан": 450,
    "Красноярский край": 660,
    "Воронежская область": 394,
    "Пермский край": 614,
    "Волгоградская область": 400,
    "Саратовская область": 410,
    "Тюменская область": 625,
    "Иркутская область": 664,
    "Приморский край": 690,
    "Хабаровский край": 680,
    "Калининградская область": 236,
    "Ярославская область": 150,
    "Тульская область": 300,
    "Калужская область": 248,
    "Тверская область": 170,
    "Смоленская область": 214,
}

PAYMENT_MAP = {
    "credit_card": "Банковская карта",
    "boleto": "СБП",
    "voucher": "Подарочный сертификат",
    "debit_card": "Дебетовая карта",
    "not_defined": "Не указан",
    "unknown": "Не указан",
}

CATEGORY_MAP = {
    "agro_industria_e_comercio": "Агропром и торговля",
    "alimentos": "Продукты",
    "alimentos_bebidas": "Продукты и напитки",
    "artes": "Искусство",
    "artes_e_artesanato": "Хендмейд",
    "artigos_de_festas": "Товары для праздника",
    "artigos_de_natal": "Новогодние товары",
    "audio": "Аудио",
    "automotivo": "Автотовары",
    "bebes": "Товары для малышей",
    "bebidas": "Напитки",
    "beleza_saude": "Красота и здоровье",
    "brinquedos": "Игрушки",
    "cama_mesa_banho": "Постель, стол, ванная",
    "casa_conforto": "Товары для дома",
    "casa_conforto_2": "Уют для дома",
    "casa_construcao": "Стройка и ремонт",
    "cds_dvds_musicais": "Музыкальные диски",
    "cine_foto": "Фото и видео",
    "climatizacao": "Климатическая техника",
    "consoles_games": "Игровые приставки",
    "construcao_ferramentas_construcao": "Строительные материалы",
    "construcao_ferramentas_ferramentas": "Инструменты",
    "construcao_ferramentas_iluminacao": "Освещение",
    "construcao_ferramentas_jardim": "Сад и огород",
    "construcao_ferramentas_seguranca": "Безопасность дома",
    "cool_stuff": "Гаджеты и интересные товары",
    "dvds_blu_ray": "Фильмы на дисках",
    "eletrodomesticos": "Бытовая техника",
    "eletrodomesticos_2": "Крупная бытовая техника",
    "eletronicos": "Электроника",
    "eletroportateis": "Мелкая бытовая техника",
    "esporte_lazer": "Спорт и отдых",
    "fashion_bolsas_e_acessorios": "Сумки и аксессуары",
    "fashion_calcados": "Обувь",
    "fashion_esporte": "Спортивная одежда",
    "fashion_roupa_feminina": "Женская одежда",
    "fashion_roupa_infanto_juvenil": "Детская одежда",
    "fashion_roupa_masculina": "Мужская одежда",
    "fashion_underwear_e_moda_praia": "Бельё и пляжная мода",
    "ferramentas_jardim": "Садовый инструмент",
    "flores": "Цветы",
    "fraldas_higiene": "Подгузники и гигиена",
    "industria_comercio_e_negocios": "Товары для бизнеса",
    "informatica_acessorios": "Компьютерные аксессуары",
    "instrumentos_musicais": "Музыкальные инструменты",
    "la_cuisine": "Кухня и посуда",
    "livros_importados": "Зарубежные книги",
    "livros_interesse_geral": "Художественная литература",
    "livros_tecnicos": "Техническая литература",
    "malas_acessorios": "Чемоданы и аксессуары",
    "market_place": "Маркетплейс",
    "moveis_colchao_e_estofado": "Матрасы и мягкая мебель",
    "moveis_cozinha_area_de_servico_jantar_e_jardim": "Кухонная и садовая мебель",
    "moveis_decoracao": "Мебель и декор",
    "moveis_escritorio": "Офисная мебель",
    "moveis_quarto": "Мебель для спальни",
    "moveis_sala": "Мебель для гостиной",
    "musica": "Музыка",
    "papelaria": "Канцтовары",
    "pc_gamer": "Игровые компьютеры",
    "pcs": "Компьютеры",
    "perfumaria": "Парфюмерия",
    "pet_shop": "Зоотовары",
    "portateis_casa_forno_e_cafe": "Печи и кофемашины",
    "portateis_cozinha_e_preparadores_de_alimentos": "Кухонная техника",
    "relogios_presentes": "Часы и подарки",
    "seguros_e_servicos": "Страхование и услуги",
    "sinalizacao_e_seguranca": "Сигнализация и охрана",
    "tablets_impressao_imagem": "Планшеты и печать",
    "telefonia": "Смартфоны и связь",
    "telefonia_fixa": "Стационарная связь",
    "unknown": "Без категории",
    "utilidades_domesticas": "Хозтовары",
}

REVIEW_TEXT = {
    5: ("Отлично", "Заказ пришёл вовремя, товар соответствует описанию."),
    4: ("Хорошо", "В целом покупкой доволен, есть мелкие замечания."),
    3: ("Нормально", "Обычный заказ, без ярких впечатлений."),
    2: ("Плохо", "Доставка или качество товара не устроили."),
    1: ("Ужасно", "Заказ задержался или товар пришёл с проблемой."),
}


def stable_index(value: str, size: int) -> int:
    digest = hashlib.md5(str(value).encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % size


def to_region(state: str) -> str:
    return STATE_TO_REGION.get(str(state).upper(), "Не указан")


def to_city(city: str, state: str) -> str:
    region = to_region(state)
    cities = REGION_CITIES.get(region, ["Не указан"])
    return cities[stable_index(f"{state}:{city}", len(cities))]


def to_postal_code(zip_code: int, state: str) -> int:
    region = to_region(state)
    prefix = REGION_POSTAL_PREFIX.get(region, 100)
    return prefix * 1000 + (int(zip_code) % 1000)


def to_rubles(series: pd.Series) -> pd.Series:
    return (series.astype(float) * BRL_TO_RUB).round(2)


def localize_customers(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["customer_city"] = [
        to_city(city, state) for city, state in zip(result["customer_city"], result["customer_state"])
    ]
    result["customer_zip_code_prefix"] = [
        to_postal_code(zip_code, state)
        for zip_code, state in zip(result["customer_zip_code_prefix"], result["customer_state"])
    ]
    result["customer_state"] = result["customer_state"].map(to_region)
    return result


def localize_sellers(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["seller_city"] = [
        to_city(city, state) for city, state in zip(result["seller_city"], result["seller_state"])
    ]
    result["seller_zip_code_prefix"] = [
        to_postal_code(zip_code, state)
        for zip_code, state in zip(result["seller_zip_code_prefix"], result["seller_state"])
    ]
    result["seller_state"] = result["seller_state"].map(to_region)
    return result


def localize_payments(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["payment_type"] = result["payment_type"].map(lambda value: PAYMENT_MAP.get(value, "Не указан"))
    result["payment_value"] = to_rubles(result["payment_value"])
    return result


def localize_items(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["price"] = to_rubles(result["price"])
    result["freight_value"] = to_rubles(result["freight_value"])
    return result


def localize_products(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["product_category_name"] = result["product_category_name"].map(
        lambda value: CATEGORY_MAP.get(value, "Без категории")
    )
    return result


def localize_categories(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["product_category_name_english"] = result["product_category_name"].map(
        lambda value: CATEGORY_MAP.get(value, "Без категории")
    )
    result["product_category_name"] = result["product_category_name_english"]
    return result.drop_duplicates(subset=["product_category_name"])


def localize_reviews(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    titles = []
    messages = []
    for score in result["review_score"]:
        title, message = REVIEW_TEXT.get(int(score), ("Без оценки", "Покупатель не оставил комментарий."))
        titles.append(title)
        messages.append(message)
    result["review_comment_title"] = titles
    result["review_comment_message"] = messages
    return result


def localize_tables(frames: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    localized = dict(frames)
    localized["customers"] = localize_customers(frames["customers"])
    localized["sellers"] = localize_sellers(frames["sellers"])
    localized["order_payments"] = localize_payments(frames["order_payments"])
    localized["order_items"] = localize_items(frames["order_items"])
    localized["products"] = localize_products(frames["products"])
    localized["category_translation"] = localize_categories(frames["category_translation"])
    localized["order_reviews"] = localize_reviews(frames["order_reviews"])
    return localized
