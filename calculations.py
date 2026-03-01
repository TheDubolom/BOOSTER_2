"""
Модуль расчётов для компоновки ракеты-носителя.
"""

from models import (
    Rocket, Element, Stage,
    ElementFunction, Material, FuelPair
)


def calculate_shell_mass(element: Element, material: Material, thickness_mm: float) -> float:
    """
    Рассчитывает массу корпуса элемента.
    """
    area_mm2 = element.calculate_surface_area()
    return area_mm2 * thickness_mm * material.rho / 1e9


def calculate_fuel_mass(element: Element, fuel_pair: FuelPair) -> dict:
    """
    Рассчитывает массу топлива в элементе.
    """
    volume_mm3 = element.calculate_volume()
    volume_m3 = volume_mm3 / 1e9

    # Используем свойство rho_avg из FuelPair (учитывает km)
    rho_avg = fuel_pair.rho_avg
    fuel_mass = volume_m3 * rho_avg

    # ЦМ топлива — в середине элемента
    cm_position = element.length / 2 if hasattr(element, 'length') else 0.0

    return {
        "fuel_mass": fuel_mass,
        "cm_position": cm_position,
    }


def validate_kompanovka(rocket: Rocket) -> list[str]:
    """
    Проверяет заполненность данных компоновки для каждого элемента.
    """
    errors = []

    for idx, element in enumerate(rocket.elements):
        num = idx + 1

        # Проверка функции
        if element.function is None:
            errors.append(f"Не назначена функция элемента №{num}")
            continue

        # Проверка корпуса
        if element.material is None:
            errors.append(f"Не выбран материал отсека №{num}")
        if element.shell_thickness is None:
            errors.append(f"Не задана толщина оболочки отсека №{num}")

        # Проверка груза в зависимости от функции
        if element.function == ElementFunction.PAYLOAD:
            if element.payload_mass is None:
                errors.append(f"Не задана масса полезной нагрузки элемента №{num}")

        elif element.function == ElementFunction.FUEL:
            if element.fuel_pair is None:
                errors.append(f"Не заданы параметры топлива элемента №{num}")

    return errors


def build_stages(rocket: Rocket) -> list[Stage]:
    """
    Автоматически определяет ступени ракеты по структуре элементов.
    """
    if not rocket.elements:
        return []

    stages = []
    current_stage_elements = []

    for element in rocket.elements:
        # Полезная нагрузка не входит в ступени
        if element.function == ElementFunction.PAYLOAD:
            if current_stage_elements:
                stages.append(Stage(elements=list(current_stage_elements)))
                current_stage_elements = []
            continue

        # Встретили двигатель — начинаем новую ступень
        if element.function == ElementFunction.ENGINE and current_stage_elements:
            stages.append(Stage(elements=list(current_stage_elements)))
            current_stage_elements = []

        current_stage_elements.append(element)

    # Остаток — последняя ступень
    if current_stage_elements:
        stages.append(Stage(elements=list(current_stage_elements)))

    return stages


def calculate_total_mass(rocket: Rocket) -> float:
    """
    Рассчитывает полную массу ракеты.
    """
    total = 0.0

    for element in rocket.elements:
        # Масса корпуса
        if element.material is not None and element.shell_thickness is not None:
            total += element.calculate_shell_mass()

        # Масса полезной нагрузки
        if element.function == ElementFunction.PAYLOAD and element.payload_mass is not None:
            total += element.payload_mass

        # Масса топлива
        if element.function == ElementFunction.FUEL and element.fuel_pair is not None:
            fuel_data = calculate_fuel_mass(element, element.fuel_pair)
            total += fuel_data["fuel_mass"]

    return total


def calculate_center_of_mass(rocket: Rocket) -> float:
    """
    Рассчитывает координату центра масс ракеты.
    """
    total_mass = 0.0
    weighted_sum = 0.0
    current_position = 0.0  # позиция начала текущего элемента

    for element in rocket.elements:
        element_length = element.length if hasattr(element, 'length') else 0.0

        # Масса и ЦМ корпуса
        if element.material is not None and element.shell_thickness is not None:
            shell_mass = element.calculate_shell_mass()
            shell_cm = current_position + element_length / 2
            weighted_sum += shell_mass * shell_cm
            total_mass += shell_mass

        # Масса и ЦМ полезной нагрузки
        if element.function == ElementFunction.PAYLOAD and element.payload_mass is not None:
            payload_mass = element.payload_mass
            # Используем заданную координату ЦМ ПН или центр элемента
            if element.payload_cm is not None:
                payload_cm = current_position + element.payload_cm
            else:
                payload_cm = current_position + element_length / 2
            weighted_sum += payload_mass * payload_cm
            total_mass += payload_mass

        # Масса и ЦМ топлива
        if element.function == ElementFunction.FUEL and element.fuel_pair is not None:
            fuel_data = calculate_fuel_mass(element, element.fuel_pair)
            fuel_mass = fuel_data["fuel_mass"]
            fuel_cm = current_position + fuel_data["cm_position"]
            weighted_sum += fuel_mass * fuel_cm
            total_mass += fuel_mass

        current_position += element_length

    if total_mass == 0:
        return 0.0

    return weighted_sum / total_mass


def calculate_stage_params(stage: Stage, rocket: Rocket) -> dict:
    """
    Рассчитывает параметры ступени ракеты.
    """
    g = 9.80665  # ускорение свободного падения, м/с²

    # Масса конструкции ступени
    shell_mass = 0.0
    for element in stage.elements:
        if element.material is not None and element.shell_thickness is not None:
            shell_mass += element.calculate_shell_mass()

    # Масса топлива ступени
    fuel_mass = 0.0
    specific_impulse = 0.0
    for element in stage.elements:
        if element.function == ElementFunction.FUEL and element.fuel_pair is not None:
            fuel_data = calculate_fuel_mass(element, element.fuel_pair)
            fuel_mass += fuel_data["fuel_mass"]
            specific_impulse = element.fuel_pair.specific_impulse

    # Собственная масса ступени
    stage_mass = shell_mass + fuel_mass

    # Длина ступени
    length = 0.0
    for element in stage.elements:
        if hasattr(element, 'length'):
            length += element.length

    # Средний диаметр ступени
    diameters = []
    for element in stage.elements:
        info = element.get_info()
        if "diameter" in info:
            diameters.append(info["diameter"])
        elif "diameter1" in info:
            diameters.append((info["diameter1"] + info["diameter2"]) / 2)
    avg_diameter = sum(diameters) / len(diameters) if diameters else 0.0

    # Удлинение
    elongation = length / avg_diameter if avg_diameter > 0 else 0.0

    # Относительная масса топлива
    relative_fuel_mass = fuel_mass / stage_mass if stage_mass > 0 else 0.0

    # Стартовая масса (масса ступени + всё что выше неё)
    # Находим индекс ступени и считаем массу всех верхних ступеней и ПН
    stage_index = -1
    for i, s in enumerate(rocket.stages):
        if s is stage:
            stage_index = i
            break

    start_mass = stage_mass
    if stage_index >= 0:
        # Добавляем массы верхних ступеней
        for i in range(stage_index + 1, len(rocket.stages)):
            upper_stage = rocket.stages[i]
            for element in upper_stage.elements:
                if element.material is not None and element.shell_thickness is not None:
                    start_mass += element.calculate_shell_mass()
                if element.function == ElementFunction.FUEL and element.fuel_pair is not None:
                    fuel_data = calculate_fuel_mass(element, element.fuel_pair)
                    start_mass += fuel_data["fuel_mass"]

        # Добавляем массу ПН
        for element in rocket.elements:
            if element.function == ElementFunction.PAYLOAD and element.payload_mass is not None:
                start_mass += element.payload_mass

    return {
        "start_mass": start_mass,
        "stage_mass": stage_mass,
        "fuel_mass": fuel_mass,
        "shell_mass": shell_mass,
        "relative_fuel_mass": relative_fuel_mass,
        "length": length,
        "avg_diameter": avg_diameter,
        "elongation": elongation,
        "specific_impulse": specific_impulse,
    }


def calculate_engine_params(stage: Stage, thrust_to_weight: float = 1.2) -> dict:
    """
    Рассчитывает параметры двигателя ступени.
    """
    g = 9.80665  # м/с²

    # Если у ступени уже есть рассчитанные параметры
    start_mass = stage.thrust / (thrust_to_weight * g) if stage.thrust > 0 else 0

    # Тяга: P = n * m_старт * g
    thrust = thrust_to_weight * start_mass * g if start_mass > 0 else 0

    # Расход топлива: q = P / (I_уд * g)
    # Нужен удельный импульс из топливной пары
    specific_impulse = 0.0
    fuel_mass = 0.0
    for element in stage.elements:
        if element.function == ElementFunction.FUEL and element.fuel_pair is not None:
            specific_impulse = element.fuel_pair.specific_impulse
            fuel_data = calculate_fuel_mass(element, element.fuel_pair)
            fuel_mass += fuel_data["fuel_mass"]

    fuel_consumption = thrust / (specific_impulse * g) if specific_impulse > 0 else 0

    # Время работы: t = m_топл / q
    burn_time = fuel_mass / fuel_consumption if fuel_consumption > 0 else 0

    return {
        "thrust": thrust,
        "thrust_to_weight": thrust_to_weight,
        "fuel_consumption": fuel_consumption,
        "burn_time": burn_time,
    }


def recalculate_engine_params(stage: Stage, new_n: float, start_mass: float,
                               fuel_mass: float, specific_impulse: float) -> dict:
    """
    Пересчитывает параметры двигателя при изменении тяговооружённости.
    """
    g = 9.80665  # м/с²

    thrust = new_n * start_mass * g

    if specific_impulse > 0:
        fuel_consumption = thrust / (specific_impulse * g)
    else:
        fuel_consumption = 0.0

    if fuel_consumption > 0:
        burn_time = fuel_mass / fuel_consumption
    else:
        burn_time = 0.0

    # Обновляем параметры ступени
    stage.thrust_to_weight = new_n
    stage.thrust = thrust
    stage.fuel_consumption = fuel_consumption
    stage.burn_time = burn_time

    return {
        "thrust": thrust,
        "thrust_to_weight": new_n,
        "fuel_consumption": fuel_consumption,
        "burn_time": burn_time,
    }


def calculate_carrier_params(rocket: Rocket) -> dict:
    """
    Рассчитывает общие параметры носителя.
    """
    stage_count = len(rocket.stages)
    start_mass = calculate_total_mass(rocket)

    # Масса ПН
    payload_mass = 0.0
    for element in rocket.elements:
        if element.function == ElementFunction.PAYLOAD and element.payload_mass is not None:
            payload_mass += element.payload_mass

    # Относительная масса ПН
    relative_payload_mass = payload_mass / start_mass if start_mass > 0 else 0.0

    # Суммарное время работы
    total_burn_time = sum(stage.burn_time for stage in rocket.stages)

    return {
        "stage_count": stage_count,
        "start_mass": start_mass,
        "payload_mass": payload_mass,
        "relative_payload_mass": relative_payload_mass,
        "total_burn_time": total_burn_time,
    }
