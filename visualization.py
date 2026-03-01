"""
Модуль визуализации РН
"""

import tkinter as tk


class RocketRenderer:
    """
    Класс для отрисовки ракеты на холсте tkinter.
    """

    def __init__(self, canvas: tk.Canvas):
        """
        Инициализация рендерера.

        Args:
            canvas: Холст tkinter для отрисовки
        """
        self.canvas = canvas

        # Цвета
        self.bg_color = "#2b2b2b"
        self.axis_color = "#808080"
        self.outline_color = "#e0e0e0"
        self.selected_fill = "#1a4d80"
        self.selected_outline = "#3399ff"
        self.dimension_color = "#e0e0e0"
        self.text_color = "#a0a0a0"

    def draw(self, rocket, selected_index: int = None, element_colors: dict = None,
             cm_position: float = None):
        """
        Отрисовывает ракету на холсте.
        """
        # Очищаем холст
        self.canvas.delete("all")

        # Получаем размеры холста
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        # Если холст ещё не отрисован, используем размеры по умолчанию
        if canvas_width <= 1:
            canvas_width = 800
        if canvas_height <= 1:
            canvas_height = 600

        # Проверяем, есть ли элементы
        if rocket.get_elements_count() == 0:
            self._draw_empty_message(canvas_width, canvas_height)
            return

        # Расчёт параметров масштабирования
        max_diameter = self._get_max_diameter(rocket)
        total_length = rocket.get_total_length()

        if total_length == 0 or max_diameter == 0:
            return

        # Вычисляем масштаб с отступами
        padding = 100
        scale_x = (canvas_width - padding * 2) / total_length
        scale_y = (canvas_height - padding * 2) / max_diameter
        scale = min(scale_x, scale_y)

        # Координатная система
        origin_x = 50
        origin_y = canvas_height / 2

        # Отрисовка осевой линии
        self._draw_axis_line(origin_y, canvas_width)

        # Отрисовка элементов
        self._draw_elements(rocket, origin_x, origin_y, scale, selected_index, element_colors)

        # Отрисовка маркера ЦМ
        if cm_position is not None and cm_position > 0:
            self._draw_cm_marker(origin_x, origin_y, cm_position, scale)

        # Отрисовка размерной линии
        self._draw_dimension_line(origin_x, total_length, scale, canvas_height)

    def _draw_empty_message(self, canvas_width: float, canvas_height: float):
        """Отрисовывает сообщение при отсутствии элементов."""
        self.canvas.create_text(
            canvas_width / 2,
            canvas_height / 2,
            text="Добавьте элементы",
            font=("Arial", 20),
            fill=self.text_color
        )

    def _get_max_diameter(self, rocket) -> float:
        """Находит максимальный диаметр среди всех элементов."""
        max_diameter = 0
        for element in rocket.elements:
            info = element.get_info()
            if "diameter" in info:
                max_diameter = max(max_diameter, info["diameter"])
            if "diameter1" in info:
                max_diameter = max(max_diameter, info["diameter1"])
            if "diameter2" in info:
                max_diameter = max(max_diameter, info["diameter2"])
            if "wingspan" in info:
                # Для крыльев учитываем размах * 2 (оба крыла)
                max_diameter = max(max_diameter, info["wingspan"] * 2)
        return max_diameter

    def _draw_axis_line(self, origin_y: float, canvas_width: float):
        """Отрисовывает осевую линию."""
        self.canvas.create_line(
            50, origin_y,
            canvas_width - 50, origin_y,
            fill=self.axis_color,
            dash=(5, 5),
            width=1
        )

    def _draw_cm_marker(self, origin_x: float, origin_y: float,
                        cm_position: float, scale: float):
        """Отрисовывает маркер центра масс (ЦМ)."""
        cm_x = origin_x + cm_position * scale
        marker_size = 8
        cm_color = "#ff6600"  # оранжевый

        # Крестик
        self.canvas.create_line(
            cm_x - marker_size, origin_y - marker_size,
            cm_x + marker_size, origin_y + marker_size,
            fill=cm_color, width=2
        )
        self.canvas.create_line(
            cm_x - marker_size, origin_y + marker_size,
            cm_x + marker_size, origin_y - marker_size,
            fill=cm_color, width=2
        )

        # Подпись
        self.canvas.create_text(
            cm_x, origin_y - marker_size - 12,
            text="ЦМ",
            font=("Arial", 9, "bold"),
            fill=cm_color
        )

    def _draw_elements(self, rocket, origin_x: float, origin_y: float,
                       scale: float, selected_index: int, element_colors: dict = None):
        """Отрисовывает все элементы ракеты."""
        current_x = origin_x

        for idx, element in enumerate(rocket.elements):
            info = element.get_info()
            element_type = info["type"]

            # Определяем цвета
            is_selected = (idx == selected_index)

            if is_selected:
                # Выделенный элемент — синий
                fill_color = self.selected_fill
                outline_color = self.selected_outline
                outline_width = 3
            elif element_colors and idx in element_colors:
                # Цвет по функции элемента
                fill_color = element_colors[idx]
                outline_color = self.outline_color
                outline_width = 2
            else:
                # Без заливки
                fill_color = ""
                outline_color = self.outline_color
                outline_width = 2

            if element_type == "Цилиндр":
                current_x = self._draw_cylinder(
                    info, current_x, origin_y, scale,
                    fill_color, outline_color, outline_width
                )

            elif element_type == "Конус":
                current_x = self._draw_cone(
                    info, current_x, origin_y, scale,
                    fill_color, outline_color, outline_width
                )

            elif element_type == "Усечённый конус":
                current_x = self._draw_truncated_cone(
                    info, current_x, origin_y, scale,
                    fill_color, outline_color, outline_width
                )

            elif element_type == "Крылья":
                current_x = self._draw_wings(
                    info, current_x, origin_y, scale,
                    fill_color, outline_color, outline_width
                )

    def _draw_cylinder(self, info: dict, current_x: float, origin_y: float,
                       scale: float, fill_color: str, outline_color: str,
                       outline_width: int) -> float:
        """Отрисовывает цилиндр и возвращает новую позицию X."""
        diameter = info["diameter"]
        length = info["length"]

        x1 = current_x
        y1 = origin_y - (diameter * scale / 2)
        x2 = current_x + (length * scale)
        y2 = origin_y + (diameter * scale / 2)

        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline=outline_color,
            fill=fill_color,
            width=outline_width
        )

        return current_x + length * scale

    def _draw_cone(self, info: dict, current_x: float, origin_y: float,
                   scale: float, fill_color: str, outline_color: str,
                   outline_width: int) -> float:
        """Отрисовывает конус и возвращает новую позицию X."""
        diameter = info["diameter"]
        length = info["length"]

        x1 = current_x
        y1 = origin_y - (diameter * scale / 2)
        x2 = current_x
        y2 = origin_y + (diameter * scale / 2)
        x3 = current_x + (length * scale)
        y3 = origin_y

        self.canvas.create_polygon(
            x1, y1, x2, y2, x3, y3,
            outline=outline_color,
            fill=fill_color,
            width=outline_width
        )

        return current_x + length * scale

    def _draw_truncated_cone(self, info: dict, current_x: float, origin_y: float,
                             scale: float, fill_color: str, outline_color: str,
                             outline_width: int) -> float:
        """Отрисовывает усечённый конус и возвращает новую позицию X."""
        diameter1 = info["diameter1"]
        diameter2 = info["diameter2"]
        length = info["length"]

        x1 = current_x
        y1 = origin_y - (diameter1 * scale / 2)
        x2 = current_x
        y2 = origin_y + (diameter1 * scale / 2)
        x3 = current_x + (length * scale)
        y3 = origin_y + (diameter2 * scale / 2)
        x4 = current_x + (length * scale)
        y4 = origin_y - (diameter2 * scale / 2)

        self.canvas.create_polygon(
            x1, y1, x2, y2, x3, y3, x4, y4,
            outline=outline_color,
            fill=fill_color,
            width=outline_width
        )

        return current_x + length * scale

    def _draw_wings(self, info: dict, current_x: float, origin_y: float,
                    scale: float, fill_color: str, outline_color: str,
                    outline_width: int) -> float:
        """Отрисовывает крылья и возвращает новую позицию X."""
        wingspan = info["wingspan"]
        chord = info["chord"]

        # Крылья рисуются как две трапеции (верхнее и нижнее крыло)
        # от оси ракеты в обе стороны

        wing_base = chord * scale * 0.3  # основание крыла у корпуса
        wing_tip = chord * scale * 0.15  # кончик крыла

        # Верхнее крыло
        x1 = current_x
        y1 = origin_y
        x2 = current_x + wing_base
        y2 = origin_y
        x3 = current_x + chord * scale - wing_tip
        y3 = origin_y - wingspan * scale
        x4 = current_x + wing_tip
        y4 = origin_y - wingspan * scale

        self.canvas.create_polygon(
            x1, y1, x2, y2, x3, y3, x4, y4,
            outline=outline_color,
            fill=fill_color,
            width=outline_width
        )

        # Нижнее крыло (симметрично)
        y3_bottom = origin_y + wingspan * scale
        y4_bottom = origin_y + wingspan * scale

        self.canvas.create_polygon(
            x1, y1, x2, y2,
            current_x + chord * scale - wing_tip, y3_bottom,
            current_x + wing_tip, y4_bottom,
            outline=outline_color,
            fill=fill_color,
            width=outline_width
        )

        return current_x + chord * scale

    def _draw_dimension_line(self, origin_x: float, total_length: float,
                             scale: float, canvas_height: float):
        """Отрисовывает размерную линию."""
        dim_y = canvas_height - 30
        dim_x1 = origin_x
        dim_x2 = origin_x + (total_length * scale)

        # Горизонтальная линия
        self.canvas.create_line(
            dim_x1, dim_y,
            dim_x2, dim_y,
            fill=self.dimension_color,
            width=1
        )

        # Стрелки на концах
        arrow_size = 8

        # Левая стрелка
        self.canvas.create_line(
            dim_x1, dim_y,
            dim_x1 + arrow_size, dim_y - arrow_size / 2,
            fill=self.dimension_color,
            width=1
        )
        self.canvas.create_line(
            dim_x1, dim_y,
            dim_x1 + arrow_size, dim_y + arrow_size / 2,
            fill=self.dimension_color,
            width=1
        )

        # Правая стрелка
        self.canvas.create_line(
            dim_x2, dim_y,
            dim_x2 - arrow_size, dim_y - arrow_size / 2,
            fill=self.dimension_color,
            width=1
        )
        self.canvas.create_line(
            dim_x2, dim_y,
            dim_x2 - arrow_size, dim_y + arrow_size / 2,
            fill=self.dimension_color,
            width=1
        )

        # Текст с длиной
        length_text = f"{total_length:.0f} мм ({total_length / 1000:.2f} м)"
        self.canvas.create_text(
            (dim_x1 + dim_x2) / 2,
            dim_y - 15,
            text=length_text,
            font=("Arial", 10),
            fill=self.dimension_color
        )
