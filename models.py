"""
Модуль содержит классы для моделирования элементов ракеты-носителя.
"""

from __future__ import annotations

import math
from enum import Enum
from dataclasses import dataclass


class ElementFunction(Enum):
    """Функциональное назначение элемента ракеты."""
    PAYLOAD = "Полезная нагрузка"
    INSTRUMENT = "Приборный отсек"
    TRANSITION = "Переходной отсек"
    FUEL = "Топливный отсек"
    ENGINE = "Отсек двигателя"


@dataclass
class Material:
    """Конструкционный материал корпуса."""
    name: str
    rho: float  # плотность, кг/м³
    sigma_v: float = 0.0  # предел прочности σв, Па
    sigma_02: float = 0.0  # предел текучести σ0.2, Па
    E: float = 0.0  # модуль упругости (Юнга), Па
    mu: float = 0.0  # коэффициент Пуассона
    description: str = ""  # описание применимости


@dataclass
class FuelPair:
    """Пара окислитель/горючее."""
    oxidizer: str
    fuel: str
    rho_o: float  # плотность окислителя, кг/м³
    rho_f: float  # плотность горючего, кг/м³
    specific_impulse: float  # удельный импульс, с
    km: float = 0.0  # массовое соотношение компонентов (m_ок / m_гор)
    description: str = ""  # описание применимости

    @property
    def name(self) -> str:
        """Возвращает название топливной пары."""
        return f"{self.oxidizer} + {self.fuel}"

    @property
    def rho_avg(self) -> float:
        """Средняя плотность топлива, кг/м³."""
        if self.km > 0:
            # Формула: ρ_ср = (1 + km) / (1/ρ_г + km/ρ_о)
            return (1 + self.km) / (1 / self.rho_f + self.km / self.rho_o)
        else:
            return (self.rho_o + self.rho_f) / 2


FUEL_PAIRS_DB = [
    FuelPair(
        oxidizer="АТ (N₂O₄)",
        fuel="НДМГ",
        rho_o=1440.0,
        rho_f=790.0,
        specific_impulse=335.6,
        km=2.919,
        description="Высококипящее самовоспламеняющееся топливо. "
                    "Применяется в РН «Протон», «Космос-3М», межконтинентальных "
                    "баллистических ракетах. Токсично, но удобно в хранении."
    ),
    FuelPair(
        oxidizer="LOX (O₂)",
        fuel="Керосин (Т-1)",
        rho_o=1140.0,
        rho_f=830.0,
        specific_impulse=354.3,
        km=2.726,
        description="Классическое криогенное топливо. Применяется в РН «Союз», "
                    "«Зенит», «Falcon 9», первых ступенях «Сатурн-5». "
                    "Экологически безопасно, высокая тяга."
    ),
    FuelPair(
        oxidizer="АК-27",
        fuel="НДМГ",
        rho_o=1615.0,
        rho_f=790.0,
        specific_impulse=319.6,
        km=3.346,
        description="Азотнокислотное топливо. Использовалось в ранних "
                    "советских ракетах. Высокая плотность окислителя, "
                    "но меньший удельный импульс."
    ),
    FuelPair(
        oxidizer="LOX (O₂)",
        fuel="LH₂ (водород)",
        rho_o=1140.0,
        rho_f=70.0,
        specific_impulse=444.1,
        km=6.349,
        description="Водородное топливо с максимальным удельным импульсом. "
                    "Применяется в верхних ступенях: «Центавр», «Ариан-5», "
                    "«Space Shuttle». Сложное в хранении из-за низкой температуры."
    ),
    FuelPair(
        oxidizer="АТ (N₂O₄)",
        fuel="Аэрозин-50",
        rho_o=1440.0,
        rho_f=900.0,
        specific_impulse=337.0,
        km=2.127,
        description="Топливо американских ракет «Титан». Аэрозин-50 — "
                    "смесь 50% НДМГ и 50% гидразина. Самовоспламеняющееся, "
                    "применялось в «Аполлон» LM."
    ),
    FuelPair(
        oxidizer="LOX (O₂)",
        fuel="Метан (CH₄)",
        rho_o=1140.0,
        rho_f=422.0,
        specific_impulse=363.0,
        km=3.6,
        description="Перспективное топливо нового поколения. Применяется "
                    "в двигателях Raptor (SpaceX Starship), BE-4 (Blue Origin). "
                    "Меньше сажеобразование, возможность дозаправки на Марсе."
    ),
]


MATERIALS_DB = [
    Material(
        name="Сталь высокопрочная",
        rho=7850,
        sigma_v=2.0e9,  # 2000 МПа
        sigma_02=1.7e9,  # 1700 МПа
        E=2.1e11,  # 210 ГПа
        mu=0.28,
        description="Применяется для силовых элементов конструкции, "
                    "работающих при высоких нагрузках: камеры сгорания, "
                    "сопловые блоки, крепёжные элементы."
    ),
    Material(
        name="Сталь легированная",
        rho=7800,
        sigma_v=1.4e9,  # 1400 МПа
        sigma_02=1.0e9,  # 1000 МПа
        E=2.0e11,  # 200 ГПа
        mu=0.30,
        description="Используется для корпусных деталей двигателей, "
                    "арматуры топливных систем, элементов крепления. "
                    "Хорошая свариваемость."
    ),
    Material(
        name="Алюминиевый сплав",
        rho=2640,
        sigma_v=3.2e8,  # 320 МПа
        sigma_02=1.7e8,  # 170 МПа
        E=6.8e10,  # 68 ГПа
        mu=0.27,
        description="Основной материал для топливных баков и обечаек. "
                    "Низкая плотность, хорошая коррозионная стойкость. "
                    "Широко применяется в РН «Союз», «Протон»."
    ),
    Material(
        name="Титановый сплав",
        rho=4470,
        sigma_v=1.1e9,  # 1100 МПа
        sigma_02=9.4e8,  # 940 МПа
        E=1.1e11,  # 110 ГПа
        mu=0.30,
        description="Высокая удельная прочность и коррозионная стойкость. "
                    "Применяется для баллонов высокого давления, "
                    "переходных отсеков, элементов криогенных систем."
    ),
    Material(
        name="Композиционный материал",
        rho=2070,
        sigma_v=1.0e9,  # 1000 МПа
        sigma_02=9.0e8,  # 900 МПа
        E=3.9e10,  # 39 ГПа
        mu=0.30,
        description="Углепластики и стеклопластики. Минимальная масса "
                    "при высокой прочности. Головные обтекатели, "
                    "межступенчатые отсеки. РН «Ангара», «Falcon 9»."
    ),
]


class Element:
    """
    Базовый класс для элементов ракеты.

    Представляет собой абстрактный геометрический элемент,
    из которых состоит ракета-носитель.
    """

    def __init__(self):
        """Инициализация базового элемента."""
        self.function: ElementFunction | None = None
        self.material: Material | None = None
        self.shell_thickness: float | None = None  # толщина оболочки, мм
        self.fuel_pair: FuelPair | None = None  # для топливных отсеков
        self.payload_mass: float | None = None  # масса ПН, кг
        self.payload_cm: float | None = None  # координата ЦМ ПН, мм

    def calculate_surface_area(self) -> float:
        """
        Вычисляет площадь поверхности элемента.
        """
        raise NotImplementedError("Метод calculate_surface_area() должен быть реализован в классе-наследнике")

    def calculate_volume(self) -> float:
        """
        Вычисляет объём элемента.
        """
        raise NotImplementedError("Метод calculate_volume() должен быть реализован в классе-наследнике")

    def calculate_shell_mass(self) -> float:
        """
        Вычисляет массу корпуса элемента.
        """
        if self.material is None:
            raise ValueError("Не задан материал элемента")
        if self.shell_thickness is None:
            raise ValueError("Не задана толщина оболочки")
        area_mm2 = self.calculate_surface_area()
        return area_mm2 * self.shell_thickness * self.material.rho / 1e9

    def get_info(self) -> dict:
        """
        Возвращает информацию об элементе.
        """
        raise NotImplementedError("Метод get_info() должен быть реализован в классе-наследнике")

    def __str__(self) -> str:
        """
        Возвращает строковое представление элемента.
        """
        return f"{self.__class__.__name__}"


class Cylinder(Element):
    """
    Класс цилиндрического элемента ракеты.
    """

    def __init__(self, diameter: float, length: float):
        """
        Инициализация цилиндра.
        """
        super().__init__()
        if diameter <= 0:
            raise ValueError("Диаметр должен быть положительным числом")
        if length <= 0:
            raise ValueError("Длина должна быть положительным числом")

        self.diameter = diameter
        self.length = length

    def calculate_surface_area(self) -> float:
        """
        Вычисляет площадь боковой поверхности цилиндра.
        """
        return math.pi * self.diameter * self.length

    def calculate_volume(self) -> float:
        """
        Вычисляет объём цилиндра.
        """
        radius = self.diameter / 2
        return math.pi * radius ** 2 * self.length

    def get_info(self) -> dict:
        """
        Возвращает информацию о цилиндре.
        """
        return {
            "type": "Цилиндр",
            "diameter": self.diameter,
            "length": self.length,
            "surface_area": self.calculate_surface_area()
        }

    def __str__(self) -> str:
        """Строковое представление цилиндра."""
        return f"Цилиндр (D={self.diameter}мм, L={self.length}мм)"


class Cone(Element):
    """
    Класс конического элемента ракеты.
    """

    def __init__(self, diameter: float, length: float):
        """
        Инициализация конуса.
        """
        super().__init__()
        if diameter <= 0:
            raise ValueError("Диаметр должен быть положительным числом")
        if length <= 0:
            raise ValueError("Длина должна быть положительным числом")

        self.diameter = diameter
        self.length = length

    def calculate_surface_area(self) -> float:
        """
        Вычисляет площадь боковой поверхности конуса.
        """
        radius = self.diameter / 2
        slant_height = math.sqrt(self.length ** 2 + radius ** 2)
        return math.pi * radius * slant_height

    def calculate_volume(self) -> float:
        """
        Вычисляет объём конуса.
        """
        radius = self.diameter / 2
        return math.pi * radius ** 2 * self.length / 3

    def get_info(self) -> dict:
        """
        Возвращает информацию о конусе.
        """
        return {
            "type": "Конус",
            "diameter": self.diameter,
            "length": self.length,
            "surface_area": self.calculate_surface_area()
        }

    def __str__(self) -> str:
        """Строковое представление конуса."""
        return f"Конус (D={self.diameter}мм, L={self.length}мм)"


class TruncatedCone(Element):
    """
    Класс усеченного конуса.
    """

    def __init__(self, diameter1: float, diameter2: float, length: float):
        """
        Инициализация усеченного конуса.
        """
        super().__init__()
        if diameter1 <= 0:
            raise ValueError("Диаметр 1 должен быть положительным числом")
        if diameter2 <= 0:
            raise ValueError("Диаметр 2 должен быть положительным числом")
        if length <= 0:
            raise ValueError("Длина должна быть положительным числом")

        self.diameter1 = diameter1
        self.diameter2 = diameter2
        self.length = length

    def calculate_surface_area(self) -> float:
        """
        Вычисляет площадь боковой поверхности усеченного конуса.
        """
        avg_diameter = (self.diameter1 + self.diameter2) / 2
        slant_height = math.sqrt(self.length ** 2 + ((self.diameter1 - self.diameter2) / 2) ** 2)
        return math.pi * avg_diameter * slant_height

    def calculate_volume(self) -> float:
        """
        Вычисляет объём усечённого конуса.
        """
        r1 = self.diameter1 / 2
        r2 = self.diameter2 / 2
        return math.pi * self.length / 3 * (r1 ** 2 + r1 * r2 + r2 ** 2)

    def get_info(self) -> dict:
        """
        Возвращает информацию об усеченном конусе.
        """
        return {
            "type": "Усечённый конус",
            "diameter1": self.diameter1,
            "diameter2": self.diameter2,
            "length": self.length,
            "surface_area": self.calculate_surface_area()
        }

    def __str__(self) -> str:
        """Строковое представление усеченного конуса."""
        return f"Усечённый конус (D1={self.diameter1}мм, D2={self.diameter2}мм, L={self.length}мм)"


class Wings(Element):
    """
    Класс крыльев (стабилизаторов) ракеты.
    """

    def __init__(self, wingspan: float, chord: float):
        """
        Инициализация крыльев.
        """
        super().__init__()
        if wingspan <= 0:
            raise ValueError("Размах должен быть положительным числом")
        if chord <= 0:
            raise ValueError("Хорда должна быть положительным числом")

        self.wingspan = wingspan
        self.chord = chord
        self.length = chord  # для совместимости с get_total_length()

    def calculate_surface_area(self) -> float:
        """
        Вычисляет площадь поверхности крыльев.
        """
        return 4 * self.wingspan * self.chord

    def calculate_volume(self) -> float:
        """
        Вычисляет объём крыльев.
        """
        return 0.0

    def get_info(self) -> dict:
        """
        Возвращает информацию о крыльях.
        """
        return {
            "type": "Крылья",
            "wingspan": self.wingspan,
            "chord": self.chord,
            "length": self.length,
            "surface_area": self.calculate_surface_area()
        }

    def __str__(self) -> str:
        """Строковое представление крыльев."""
        return f"Крылья (Размах={self.wingspan}мм, Хорда={self.chord}мм)"


@dataclass
class Stage:
    """Ступень ракеты-носителя."""
    elements: list  # list[Element]
    thrust: float = 0.0  # тяга двигателя, Н
    thrust_to_weight: float = 0.0  # тяговооружённость
    fuel_consumption: float = 0.0  # расход топлива, кг/с
    burn_time: float = 0.0  # время работы, с

    def recalculate_from_thrust_to_weight(self, n: float, start_mass: float,
                                           fuel_mass: float, specific_impulse: float):
        """
        Пересчитывает параметры двигателя при изменении тяговооружённости.
        """
        g = 9.80665  # м/с²

        self.thrust_to_weight = n
        self.thrust = n * start_mass * g

        if specific_impulse > 0:
            self.fuel_consumption = self.thrust / (specific_impulse * g)
        else:
            self.fuel_consumption = 0.0

        if self.fuel_consumption > 0:
            self.burn_time = fuel_mass / self.fuel_consumption
        else:
            self.burn_time = 0.0


class Rocket:
    """
    Класс ракеты-носителя.
    """

    def __init__(self):
        """Инициализация ракеты-носителя."""
        self.elements = []
        self.stages: list[Stage] = []

    def add_element(self, element: Element):
        """
        Добавляет элемент в конструкцию ракеты.
        """
        if not isinstance(element, Element):
            raise TypeError("Элемент должен быть экземпляром класса Element или его наследника")
        self.elements.append(element)

    def remove_element(self, index: int):
        """
        Удаляет элемент из конструкции ракеты.
        """
        if index < 0 or index >= len(self.elements):
            raise IndexError(f"Индекс {index} вне диапазона. Доступно элементов: {len(self.elements)}")
        self.elements.pop(index)

    def get_element(self, index: int) -> Element:
        """
        Возвращает элемент по индексу.
        """
        if index < 0 or index >= len(self.elements):
            raise IndexError(f"Индекс {index} вне диапазона. Доступно элементов: {len(self.elements)}")
        return self.elements[index]

    def get_total_surface_area(self) -> float:
        """
        Вычисляет общую площадь поверхности ракеты.
        """
        return sum(element.calculate_surface_area() for element in self.elements)

    def get_total_length(self) -> float:
        """
        Вычисляет общую длину ракеты.
        """
        total = 0.0
        for element in self.elements:
            if hasattr(element, 'length'):
                total += element.length
        return total

    def get_elements_count(self) -> int:
        """
        Возвращает количество элементов в ракете.
        """
        return len(self.elements)

    def get_total_mass(self) -> float:
        """
        Вычисляет общую массу ракеты (сумма масс корпусов всех элементов).
        """
        total = 0.0
        for element in self.elements:
            if element.material is not None and element.shell_thickness is not None:
                total += element.calculate_shell_mass()
        return total

    def get_stage_count(self) -> int:
        """
        Возвращает количество ступеней ракеты.
        """
        return len(self.stages)

    def get_midel_area(self) -> float:
        """
        Вычисляет площадь миделя (максимального поперечного сечения) ракеты.
        """
        if not self.elements:
            return 0.0

        max_diameter = 0.0
        for element in self.elements:
            if isinstance(element, Cylinder) or isinstance(element, Cone):
                max_diameter = max(max_diameter, element.diameter)
            elif isinstance(element, TruncatedCone):
                max_diameter = max(max_diameter, element.diameter1, element.diameter2)
            elif isinstance(element, Wings):
                # Полный размах крыльев (от конца одного до конца другого)
                max_diameter = max(max_diameter, element.wingspan * 2)

        return math.pi * max_diameter ** 2 / 4

    def __str__(self) -> str:
        """Строковое представление ракеты."""
        return f"Ракета ({self.get_elements_count()} элементов, длина={self.get_total_length()}мм)"
