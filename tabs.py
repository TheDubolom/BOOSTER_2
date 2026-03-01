"""
Модуль вкладок приложения BOOSTER 2.
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from models import Rocket, ElementFunction
from visualization import RocketRenderer
from ui_components import ElementDialog, FunctionDialog, ShellMassDialog, CargoMassDialog
from calculations import (
    validate_kompanovka, build_stages, calculate_total_mass,
    calculate_center_of_mass, calculate_stage_params, calculate_carrier_params,
    recalculate_engine_params
)


class SchemaTab:
    """
    Вкладка 'Схема' — редактирование конструкции ракеты.
    """

    def __init__(self, parent: ctk.CTkFrame, rocket: Rocket, on_change_callback=None):
        """
        Инициализация вкладки.
        """
        self.parent = parent
        self.rocket = rocket
        self.selected_element_index = None
        self.renderer = None
        self.on_change_callback = on_change_callback

        self._create_layout()

    def _create_layout(self):
        """Создаёт структуру вкладки."""
        # Настройка grid layout
        self.parent.grid_columnconfigure(0, minsize=300, weight=0)
        self.parent.grid_columnconfigure(1, weight=1)
        self.parent.grid_columnconfigure(2, minsize=250, weight=0)
        self.parent.grid_rowconfigure(0, weight=1)

        # Левая панель
        self._create_left_panel()

        # Центральная панель (холст)
        self._create_center_panel()

        # Правая панель (пока пустая)
        self._create_right_panel()

    def _create_left_panel(self):
        """Создаёт левую панель с кнопками и таблицей."""
        left_panel = ctk.CTkFrame(self.parent)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)

        # Блок кнопок
        buttons_frame = ctk.CTkFrame(left_panel)
        buttons_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            buttons_frame,
            text="Добавить элемент",
            command=self._add_element
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            buttons_frame,
            text="Редактировать",
            command=self._edit_element
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            buttons_frame,
            text="Удалить",
            command=self._delete_element
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            buttons_frame,
            text="Очистить всё",
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            command=self._clear_all
        ).pack(fill="x", pady=2)

        # Панель расчётов (фиксируется внизу)
        calc_frame = ctk.CTkFrame(left_panel)
        calc_frame.pack(side="bottom", fill="x", padx=10, pady=(0, 10))

        calc_label = ctk.CTkLabel(
            left_panel,
            text="Расчёты:",
            font=("Arial", 12, "bold")
        )
        calc_label.pack(side="bottom", padx=10, pady=(10, 5))

        # Таблица элементов (расширяется)
        table_label = ctk.CTkLabel(
            left_panel,
            text="Список элементов:",
            font=("Arial", 12, "bold")
        )
        table_label.pack(padx=10, pady=(10, 5))

        self.elements_table_frame = ctk.CTkScrollableFrame(left_panel)
        self.elements_table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Сетка для расчётов
        ctk.CTkLabel(
            calc_frame,
            text="Площадь:",
            font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=3)

        self.surface_area_label = ctk.CTkLabel(
            calc_frame,
            text="0.00 м²",
            font=("Arial", 10, "bold")
        )
        self.surface_area_label.grid(row=0, column=1, sticky="w", padx=5, pady=3)

        ctk.CTkLabel(
            calc_frame,
            text="Длина:",
            font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=3)

        self.total_length_label = ctk.CTkLabel(
            calc_frame,
            text="0.00 м",
            font=("Arial", 10, "bold")
        )
        self.total_length_label.grid(row=1, column=1, sticky="w", padx=5, pady=3)

        ctk.CTkLabel(
            calc_frame,
            text="Площадь миделя:",
            font=("Arial", 10)
        ).grid(row=2, column=0, sticky="w", padx=5, pady=3)

        self.midel_area_label = ctk.CTkLabel(
            calc_frame,
            text="0.00 м²",
            font=("Arial", 10, "bold")
        )
        self.midel_area_label.grid(row=2, column=1, sticky="w", padx=5, pady=3)

    def _create_center_panel(self):
        """Создаёт центральную панель с холстом для отрисовки."""
        center_panel = ctk.CTkFrame(self.parent)
        center_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=0)

        # Холст для отрисовки ракеты
        self.canvas = tk.Canvas(
            center_panel,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        # Создаём рендерер
        self.renderer = RocketRenderer(self.canvas)

        # Привязываем событие изменения размера
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _create_right_panel(self):
        """Создаёт правую панель (пока пустая)."""
        right_panel = ctk.CTkFrame(self.parent)
        right_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0), pady=0)

    def refresh_table(self):
        """Обновляет таблицу элементов."""
        # Очистка таблицы
        for widget in self.elements_table_frame.winfo_children():
            widget.destroy()

        # Сброс выделения, если элемент был удален
        if self.selected_element_index is not None:
            if self.selected_element_index >= len(self.rocket.elements):
                self.selected_element_index = None

        # Заголовки таблицы
        header_frame = ctk.CTkFrame(self.elements_table_frame)
        header_frame.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            header_frame,
            text="№",
            width=25,
            font=("Arial", 10, "bold"),
            anchor="w"
        ).grid(row=0, column=0, padx=2, sticky="w")

        ctk.CTkLabel(
            header_frame,
            text="Тип",
            width=70,
            font=("Arial", 10, "bold"),
            anchor="w"
        ).grid(row=0, column=1, padx=2, sticky="w")

        ctk.CTkLabel(
            header_frame,
            text="Параметры",
            width=180,
            font=("Arial", 10, "bold"),
            anchor="w"
        ).grid(row=0, column=2, padx=2, sticky="w")

        # Строки с данными
        for idx, element in enumerate(self.rocket.elements):
            info = element.get_info()

            # Определяем цвет фона для строки
            is_selected = (idx == self.selected_element_index)
            row_color = "#1f538d" if is_selected else None

            row_frame = ctk.CTkFrame(
                self.elements_table_frame,
                fg_color=row_color,
                cursor="hand2"
            )
            row_frame.pack(fill="x", pady=2)

            # Привязываем клик к строке
            row_frame.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

            # Номер
            num_label = ctk.CTkLabel(
                row_frame,
                text=str(idx + 1),
                width=25,
                font=("Arial", 9),
                anchor="w"
            )
            num_label.grid(row=0, column=0, padx=2, sticky="w")
            num_label.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

            # Тип
            type_label = ctk.CTkLabel(
                row_frame,
                text=info["type"],
                width=70,
                font=("Arial", 9),
                anchor="w"
            )
            type_label.grid(row=0, column=1, padx=2, sticky="w")
            type_label.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

            # Параметры
            if "diameter2" in info and info["diameter2"] is not None:
                params = f"D1={info['diameter1']}, D2={info['diameter2']}, L={info['length']}"
            elif "diameter" in info:
                params = f"D={info['diameter']}, L={info['length']}"
            elif "wingspan" in info:
                params = f"Размах={info['wingspan']}, Хорда={info['chord']}"
            else:
                params = f"L={info['length']}"

            params_label = ctk.CTkLabel(
                row_frame,
                text=params,
                width=180,
                font=("Arial", 9),
                anchor="w"
            )
            params_label.grid(row=0, column=2, padx=2, sticky="w")
            params_label.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

    def update_calculations(self):
        """Обновляет отображение расчётов."""
        # Площадь поверхности
        area = self.rocket.get_total_surface_area()
        area_m2 = area / 1_000_000
        self.surface_area_label.configure(text=f"{area_m2:.2f} м²")

        # Общая длина
        length = self.rocket.get_total_length()
        length_m = length / 1000
        self.total_length_label.configure(text=f"{length_m:.2f} м")

        # Площадь миделя
        midel_area = self.rocket.get_midel_area()
        midel_area_m2 = midel_area / 1_000_000
        self.midel_area_label.configure(text=f"{midel_area_m2:.2f} м²")

    def draw_rocket(self):
        """Отрисовывает ракету на холсте."""
        if self.renderer:
            self.renderer.draw(self.rocket, self.selected_element_index)

    def _on_canvas_resize(self, event):
        """Обрабатывает изменение размера холста."""
        self.draw_rocket()

    def _on_element_click(self, index: int):
        """Обрабатывает клик по элементу в таблице."""
        self.selected_element_index = index
        self.refresh_table()
        self.draw_rocket()

    def _add_element(self):
        """Добавление нового элемента."""
        dialog = ElementDialog(self.parent.winfo_toplevel(), "Добавить элемент")
        self.parent.winfo_toplevel().wait_window(dialog)

        element = dialog.get_result()
        if element:
            self.rocket.add_element(element)
            self._refresh_all()

    def _edit_element(self):
        """Редактирование выбранного элемента."""
        if self.rocket.get_elements_count() == 0:
            messagebox.showwarning("Предупреждение", "Нет элементов для редактирования")
            return

        if self.selected_element_index is None:
            messagebox.showwarning("Предупреждение", "Выберите элемент для редактирования")
            return

        old_element = self.rocket.get_element(self.selected_element_index)

        dialog = ElementDialog(
            self.parent.winfo_toplevel(),
            title="Редактировать элемент",
            element=old_element
        )
        self.parent.winfo_toplevel().wait_window(dialog)

        new_element = dialog.get_result()
        if new_element:
            # Переносим данные компоновки из старого элемента
            new_element.function = old_element.function
            new_element.material = old_element.material
            new_element.shell_thickness = old_element.shell_thickness
            new_element.fuel_pair = old_element.fuel_pair
            new_element.payload_mass = old_element.payload_mass
            new_element.payload_cm = old_element.payload_cm

            self.rocket.elements[self.selected_element_index] = new_element
            self._refresh_all()

    def _delete_element(self):
        """Удаление выбранного элемента."""
        if self.rocket.get_elements_count() == 0:
            messagebox.showwarning("Предупреждение", "Нет элементов для удаления")
            return

        if self.selected_element_index is None:
            messagebox.showwarning("Предупреждение", "Выберите элемент для удаления")
            return

        index = self.selected_element_index
        element = self.rocket.get_element(index)

        info = element.get_info()
        message = f"Вы уверены, что хотите удалить элемент?\n\nТип: {info['type']}\nПараметры: {element}"

        result = messagebox.askyesno("Подтверждение удаления", message)

        if result:
            self.rocket.remove_element(index)
            self.selected_element_index = None
            self._refresh_all()

    def _clear_all(self):
        """Очистка всех элементов."""
        if self.rocket.get_elements_count() == 0:
            messagebox.showwarning("Предупреждение", "Список элементов уже пуст")
            return

        result = messagebox.askyesno(
            "Подтверждение",
            "Вы уверены, что хотите удалить все элементы?"
        )

        if result:
            self.rocket.elements.clear()
            self.selected_element_index = None
            self._refresh_all()

    def _refresh_all(self):
        """Обновляет таблицу, расчёты и визуализацию."""
        self.refresh_table()
        self.update_calculations()
        self.draw_rocket()
        if self.on_change_callback:
            self.on_change_callback()

    def get_elements_count(self) -> int:
        """Возвращает количество элементов для статус-бара."""
        return self.rocket.get_elements_count()


class KompanovkaTab:
    """
    Вкладка 'Компоновка' — назначение функций элементам и массовый расчёт.
    """

    # Цвета элементов по функции
    FUNCTION_COLORS = {
        ElementFunction.PAYLOAD: "#f0c040",
        ElementFunction.INSTRUMENT: "#40a050",
        ElementFunction.TRANSITION: "#808080",
        ElementFunction.FUEL: "#d08030",
        ElementFunction.ENGINE: "#d04040",
        None: "#505050",
    }

    def __init__(self, parent: ctk.CTkFrame, rocket: Rocket, on_change_callback=None):
        """
        Инициализация вкладки.
        """
        self.parent = parent
        self.rocket = rocket
        self.selected_element_index = None
        self.renderer = None
        self.on_change_callback = on_change_callback

        self._create_layout()

    def _create_layout(self):
        """Создаёт структуру вкладки."""
        self.parent.grid_columnconfigure(0, minsize=300, weight=0)
        self.parent.grid_columnconfigure(1, weight=1)
        self.parent.grid_columnconfigure(2, minsize=250, weight=0)
        self.parent.grid_rowconfigure(0, weight=1)

        self._create_left_panel()
        self._create_center_panel()
        self._create_right_panel()

    def _create_left_panel(self):
        """Создаёт левую панель с кнопками и списком элементов."""
        left_panel = ctk.CTkFrame(self.parent)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)

        # Блок кнопок
        buttons_frame = ctk.CTkFrame(left_panel)
        buttons_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            buttons_frame,
            text="Назначить функцию",
            command=self._assign_function
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            buttons_frame,
            text="Массовый расчёт",
            command=self._mass_calculation
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            buttons_frame,
            text="Анализ",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            command=self._analyze
        ).pack(fill="x", pady=2)

        # Список элементов
        table_label = ctk.CTkLabel(
            left_panel,
            text="Элементы и функции:",
            font=("Arial", 12, "bold")
        )
        table_label.pack(padx=10, pady=(10, 5))

        self.elements_table_frame = ctk.CTkScrollableFrame(left_panel)
        self.elements_table_frame.pack(fill="both", expand=True, padx=10, pady=5)

    def _create_center_panel(self):
        """Создаёт центральную панель с холстом для визуализации."""
        center_panel = ctk.CTkFrame(self.parent)
        center_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=0)

        self.canvas = tk.Canvas(
            center_panel,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        self.renderer = RocketRenderer(self.canvas)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _create_right_panel(self):
        """Создаёт правую панель с итогами и кнопками."""
        right_panel = ctk.CTkFrame(self.parent)
        right_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0), pady=0)

        # Блок итогов
        results_label = ctk.CTkLabel(
            right_panel,
            text="Итоги:",
            font=("Arial", 12, "bold")
        )
        results_label.pack(padx=10, pady=(10, 5))

        results_frame = ctk.CTkFrame(right_panel)
        results_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            results_frame,
            text="Масса изделия:",
            font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=3)

        self.mass_label = ctk.CTkLabel(
            results_frame,
            text="—",
            font=("Arial", 10, "bold")
        )
        self.mass_label.grid(row=0, column=1, sticky="w", padx=5, pady=3)

        ctk.CTkLabel(
            results_frame,
            text="Координата ЦМ:",
            font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=3)

        self.cm_label = ctk.CTkLabel(
            results_frame,
            text="—",
            font=("Arial", 10, "bold")
        )
        self.cm_label.grid(row=1, column=1, sticky="w", padx=5, pady=3)

        ctk.CTkLabel(
            results_frame,
            text="Число ступеней:",
            font=("Arial", 10)
        ).grid(row=2, column=0, sticky="w", padx=5, pady=3)

        self.stages_label = ctk.CTkLabel(
            results_frame,
            text="—",
            font=("Arial", 10, "bold")
        )
        self.stages_label.grid(row=2, column=1, sticky="w", padx=5, pady=3)

        # Кнопки F2/F3
        buttons_frame = ctk.CTkFrame(right_panel)
        buttons_frame.pack(fill="x", padx=10, pady=(20, 10))

        ctk.CTkButton(
            buttons_frame,
            text="Корпус",
            command=self._open_shell_dialog
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            buttons_frame,
            text="Груз",
            command=self._open_cargo_dialog
        ).pack(fill="x", pady=2)

        # Легенда цветов
        legend_label = ctk.CTkLabel(
            right_panel,
            text="Легенда:",
            font=("Arial", 12, "bold")
        )
        legend_label.pack(padx=10, pady=(20, 5))

        legend_frame = ctk.CTkFrame(right_panel)
        legend_frame.pack(fill="x", padx=10, pady=5)

        for func, color in self.FUNCTION_COLORS.items():
            name = func.value if func else "Не назначена"
            row = ctk.CTkFrame(legend_frame)
            row.pack(fill="x", pady=1)

            color_box = tk.Canvas(row, width=14, height=14, bg=color,
                                  highlightthickness=1, highlightbackground="#555555")
            color_box.pack(side="left", padx=(5, 5), pady=2)

            ctk.CTkLabel(
                row,
                text=name,
                font=("Arial", 9),
                anchor="w"
            ).pack(side="left")

    def refresh_table(self):
        """Обновляет список элементов с функциями."""
        for widget in self.elements_table_frame.winfo_children():
            widget.destroy()

        if self.selected_element_index is not None:
            if self.selected_element_index >= len(self.rocket.elements):
                self.selected_element_index = None

        # Заголовки
        header_frame = ctk.CTkFrame(self.elements_table_frame)
        header_frame.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            header_frame, text="№", width=25,
            font=("Arial", 10, "bold"), anchor="w"
        ).grid(row=0, column=0, padx=2, sticky="w")

        ctk.CTkLabel(
            header_frame, text="Тип", width=70,
            font=("Arial", 10, "bold"), anchor="w"
        ).grid(row=0, column=1, padx=2, sticky="w")

        ctk.CTkLabel(
            header_frame, text="Функция", width=140,
            font=("Arial", 10, "bold"), anchor="w"
        ).grid(row=0, column=2, padx=2, sticky="w")

        # Строки
        for idx, element in enumerate(self.rocket.elements):
            info = element.get_info()
            is_selected = (idx == self.selected_element_index)
            row_color = "#1f538d" if is_selected else None

            row_frame = ctk.CTkFrame(
                self.elements_table_frame,
                fg_color=row_color,
                cursor="hand2"
            )
            row_frame.pack(fill="x", pady=2)
            row_frame.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

            # Номер
            num_label = ctk.CTkLabel(
                row_frame, text=str(idx + 1), width=25,
                font=("Arial", 9), anchor="w"
            )
            num_label.grid(row=0, column=0, padx=2, sticky="w")
            num_label.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

            # Тип
            type_label = ctk.CTkLabel(
                row_frame, text=info["type"], width=70,
                font=("Arial", 9), anchor="w"
            )
            type_label.grid(row=0, column=1, padx=2, sticky="w")
            type_label.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

            # Функция
            func_name = element.function.value if element.function else "Не назначена"
            func_color = self.FUNCTION_COLORS.get(element.function, "#505050")
            func_label = ctk.CTkLabel(
                row_frame, text=func_name, width=140,
                font=("Arial", 9), anchor="w",
                text_color=func_color
            )
            func_label.grid(row=0, column=2, padx=2, sticky="w")
            func_label.bind("<Button-1>", lambda e, i=idx: self._on_element_click(i))

    def draw_rocket(self):
        """Отрисовывает ракету на холсте с окраской по функциям."""
        if self.renderer:
            # Собираем словарь цветов по функциям элементов
            element_colors = {}
            for idx, element in enumerate(self.rocket.elements):
                color = self.FUNCTION_COLORS.get(element.function, "#505050")
                element_colors[idx] = color

            # Вычисляем координату ЦМ
            cm_position = calculate_center_of_mass(self.rocket)

            self.renderer.draw(self.rocket, self.selected_element_index, element_colors, cm_position)

    def _on_canvas_resize(self, event):
        """Обрабатывает изменение размера холста."""
        self.draw_rocket()

    def _on_element_click(self, index: int):
        """Обрабатывает клик по элементу в списке."""
        self.selected_element_index = index
        self.refresh_table()
        self.draw_rocket()

    def _assign_function(self):
        """Назначение функции выбранному элементу."""
        if self.selected_element_index is None:
            messagebox.showwarning("Предупреждение", "Выберите элемент для назначения функции")
            return

        element = self.rocket.elements[self.selected_element_index]
        dialog = FunctionDialog(self.parent, element, self.selected_element_index)
        self.parent.wait_window(dialog)

        result = dialog.get_result()
        if result is not None:
            element.function = result
            self._refresh_all()

    def _mass_calculation(self):
        """Массовый расчёт — валидация компоновки и вычисление общей массы."""
        errors = validate_kompanovka(self.rocket)
        if errors:
            error_text = "Обнаружены ошибки компоновки:\n\n" + "\n".join(f"• {e}" for e in errors)
            messagebox.showwarning("Ошибки компоновки", error_text)
            return

        total_mass = calculate_total_mass(self.rocket)
        messagebox.showinfo(
            "Массовый расчёт",
            f"Расчёт завершён.\n\n"
            f"Полная масса ракеты: {total_mass:.4f} кг"
        )
        self._refresh_all()

    def _analyze(self):
        """Анализ — валидация и формирование ступеней."""
        errors = validate_kompanovka(self.rocket)
        if errors:
            error_text = "Невозможно сформировать схему носителя:\n\n" + "\n".join(f"• {e}" for e in errors)
            messagebox.showwarning("Ошибки компоновки", error_text)
            return

        stages = build_stages(self.rocket)
        self.rocket.stages = stages

        total_mass = calculate_total_mass(self.rocket)

        # Формируем отчёт
        report = f"Схема носителя сформирована.\n\n"
        report += f"Число ступеней: {len(stages)}\n"
        report += f"Полная масса: {total_mass:.4f} кг\n\n"

        for i, stage in enumerate(stages, 1):
            elements_str = ", ".join(
                f"№{self.rocket.elements.index(el) + 1}" for el in stage.elements
            )
            report += f"Ступень {i}: элементы {elements_str}\n"

        messagebox.showinfo("Анализ", report)
        self._refresh_all()

    def _open_shell_dialog(self):
        """Открывает диалог расчёта массы корпуса."""
        if self.selected_element_index is None:
            messagebox.showwarning("Предупреждение", "Выберите элемент")
            return

        element = self.rocket.elements[self.selected_element_index]
        dialog = ShellMassDialog(self.parent, element, self.selected_element_index)
        self.parent.wait_window(dialog)

        if dialog.result_applied:
            self._refresh_all()

    def _open_cargo_dialog(self):
        """Открывает диалог расчёта массы груза."""
        if self.selected_element_index is None:
            messagebox.showwarning("Предупреждение", "Выберите элемент")
            return

        element = self.rocket.elements[self.selected_element_index]

        if element.function not in (ElementFunction.PAYLOAD, ElementFunction.FUEL):
            func_name = element.function.value if element.function else "Не назначена"
            messagebox.showinfo(
                "Информация",
                f"Для функции «{func_name}» расчёт массы груза не предусмотрен.\n\n"
                "Расчёт доступен для:\n"
                "• Полезная нагрузка\n"
                "• Топливный отсек"
            )
            return

        dialog = CargoMassDialog(self.parent, element, self.selected_element_index)
        self.parent.wait_window(dialog)

        if dialog.result_applied:
            self._refresh_all()

    def _update_results(self):
        """Обновляет итоговые показатели в правой панели."""
        total_mass = calculate_total_mass(self.rocket)
        if total_mass > 0:
            self.mass_label.configure(text=f"{total_mass:.4f} кг")
        else:
            self.mass_label.configure(text="—")

        cm_position = calculate_center_of_mass(self.rocket)
        if cm_position > 0:
            self.cm_label.configure(text=f"{cm_position:.1f} мм")
        else:
            self.cm_label.configure(text="—")

        stage_count = self.rocket.get_stage_count()
        self.stages_label.configure(text=str(stage_count) if stage_count > 0 else "—")

    def _refresh_all(self):
        """Обновляет список, визуализацию и итоги."""
        self.refresh_table()
        self.draw_rocket()
        self._update_results()
        if self.on_change_callback:
            self.on_change_callback()


class NositelTab:
    """
    Вкладка 'Носитель' — параметры ступеней и двигателей.
    """

    # Цвета ступеней для визуализации
    STAGE_COLORS = [
        "#4a90d9",  # синий
        "#d94a4a",  # красный
        "#4ad94a",  # зелёный
        "#d9d94a",  # жёлтый
        "#9a4ad9",  # фиолетовый
    ]

    def __init__(self, parent: ctk.CTkFrame, rocket, on_change_callback=None):
        """
        Инициализация вкладки.

        """
        self.parent = parent
        self.rocket = rocket
        self.selected_stage_index = None
        self.renderer = None
        self.on_change_callback = on_change_callback

        self._create_layout()

    def _create_layout(self):
        """Создаёт структуру вкладки."""
        self.parent.grid_columnconfigure(0, minsize=250, weight=0)
        self.parent.grid_columnconfigure(1, weight=1)
        self.parent.grid_columnconfigure(2, minsize=280, weight=0)
        self.parent.grid_rowconfigure(0, weight=1)

        self._create_left_panel()
        self._create_center_panel()
        self._create_right_panel()

    def _create_left_panel(self):
        """Создаёт левую панель со списком ступеней и общими параметрами."""
        left_panel = ctk.CTkFrame(self.parent)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)

        # Заголовок
        ctk.CTkLabel(
            left_panel,
            text="Ступени носителя:",
            font=("Arial", 12, "bold")
        ).pack(padx=10, pady=(10, 5))

        # Список ступеней
        self.stages_frame = ctk.CTkScrollableFrame(left_panel, height=200)
        self.stages_frame.pack(fill="x", padx=10, pady=5)

        # Общие параметры носителя
        ctk.CTkLabel(
            left_panel,
            text="Общие параметры:",
            font=("Arial", 12, "bold")
        ).pack(padx=10, pady=(20, 5))

        params_frame = ctk.CTkFrame(left_panel)
        params_frame.pack(fill="x", padx=10, pady=5)

        # Число ступеней
        ctk.CTkLabel(
            params_frame, text="Число ступеней:", font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.stage_count_label = ctk.CTkLabel(
            params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.stage_count_label.grid(row=0, column=1, sticky="w", padx=5, pady=2)

        # Стартовая масса
        ctk.CTkLabel(
            params_frame, text="Стартовая масса:", font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.start_mass_label = ctk.CTkLabel(
            params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.start_mass_label.grid(row=1, column=1, sticky="w", padx=5, pady=2)

        # Масса ПН
        ctk.CTkLabel(
            params_frame, text="Масса ПН:", font=("Arial", 10)
        ).grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.payload_mass_label = ctk.CTkLabel(
            params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.payload_mass_label.grid(row=2, column=1, sticky="w", padx=5, pady=2)

        # Относительная масса ПН
        ctk.CTkLabel(
            params_frame, text="μ_пн:", font=("Arial", 10)
        ).grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.rel_payload_label = ctk.CTkLabel(
            params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.rel_payload_label.grid(row=3, column=1, sticky="w", padx=5, pady=2)

        # Суммарное время работы
        ctk.CTkLabel(
            params_frame, text="Время работы:", font=("Arial", 10)
        ).grid(row=4, column=0, sticky="w", padx=5, pady=2)
        self.total_time_label = ctk.CTkLabel(
            params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.total_time_label.grid(row=4, column=1, sticky="w", padx=5, pady=2)

    def _create_center_panel(self):
        """Создаёт центральную панель с визуализацией."""
        center_panel = ctk.CTkFrame(self.parent)
        center_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=0)

        self.canvas = tk.Canvas(
            center_panel,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        from visualization import RocketRenderer
        self.renderer = RocketRenderer(self.canvas)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _create_right_panel(self):
        """Создаёт правую панель с параметрами выбранной ступени."""
        right_panel = ctk.CTkFrame(self.parent)
        right_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0), pady=0)

        # Заголовок
        self.stage_title_label = ctk.CTkLabel(
            right_panel,
            text="Параметры ступени",
            font=("Arial", 12, "bold")
        )
        self.stage_title_label.pack(padx=10, pady=(10, 5))

        # Параметры ступени
        stage_params_frame = ctk.CTkFrame(right_panel)
        stage_params_frame.pack(fill="x", padx=10, pady=5)

        # Стартовая масса ступени
        ctk.CTkLabel(
            stage_params_frame, text="Стартовая масса:", font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.stage_start_mass_label = ctk.CTkLabel(
            stage_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.stage_start_mass_label.grid(row=0, column=1, sticky="w", padx=5, pady=2)

        # Масса топлива
        ctk.CTkLabel(
            stage_params_frame, text="Масса топлива:", font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.stage_fuel_mass_label = ctk.CTkLabel(
            stage_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.stage_fuel_mass_label.grid(row=1, column=1, sticky="w", padx=5, pady=2)

        # Относительная масса топлива
        ctk.CTkLabel(
            stage_params_frame, text="μ_топл:", font=("Arial", 10)
        ).grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.stage_rel_fuel_label = ctk.CTkLabel(
            stage_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.stage_rel_fuel_label.grid(row=2, column=1, sticky="w", padx=5, pady=2)

        # Удлинение
        ctk.CTkLabel(
            stage_params_frame, text="Удлинение L/D:", font=("Arial", 10)
        ).grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.stage_elongation_label = ctk.CTkLabel(
            stage_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.stage_elongation_label.grid(row=3, column=1, sticky="w", padx=5, pady=2)

        # Параметры двигателя
        ctk.CTkLabel(
            right_panel,
            text="Параметры двигателя",
            font=("Arial", 12, "bold")
        ).pack(padx=10, pady=(20, 5))

        engine_params_frame = ctk.CTkFrame(right_panel)
        engine_params_frame.pack(fill="x", padx=10, pady=5)

        # Тяга
        ctk.CTkLabel(
            engine_params_frame, text="Тяга P:", font=("Arial", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.engine_thrust_label = ctk.CTkLabel(
            engine_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.engine_thrust_label.grid(row=0, column=1, sticky="w", padx=5, pady=2)

        # Тяговооружённость (редактируемое поле)
        ctk.CTkLabel(
            engine_params_frame, text="Тяговоор. n:", font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.engine_ttw_entry = ctk.CTkEntry(
            engine_params_frame, width=80, font=("Arial", 10)
        )
        self.engine_ttw_entry.grid(row=1, column=1, sticky="w", padx=5, pady=2)
        self.engine_ttw_entry.bind("<Return>", self._on_thrust_to_weight_change)
        self.engine_ttw_entry.bind("<FocusOut>", self._on_thrust_to_weight_change)

        # Расход топлива
        ctk.CTkLabel(
            engine_params_frame, text="Расход q:", font=("Arial", 10)
        ).grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.engine_consumption_label = ctk.CTkLabel(
            engine_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.engine_consumption_label.grid(row=2, column=1, sticky="w", padx=5, pady=2)

        # Время работы
        ctk.CTkLabel(
            engine_params_frame, text="Время работы:", font=("Arial", 10)
        ).grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.engine_burn_time_label = ctk.CTkLabel(
            engine_params_frame, text="—", font=("Arial", 10, "bold")
        )
        self.engine_burn_time_label.grid(row=3, column=1, sticky="w", padx=5, pady=2)


    def refresh_stages_list(self):
        """Обновляет список ступеней."""
        for widget in self.stages_frame.winfo_children():
            widget.destroy()

        if not self.rocket.stages:
            ctk.CTkLabel(
                self.stages_frame,
                text="Нет ступеней.\nВыполните анализ\nв модуле «Компоновка»",
                font=("Arial", 10),
                text_color="#808080"
            ).pack(pady=20)
            return

        for idx, stage in enumerate(self.rocket.stages):
            is_selected = (idx == self.selected_stage_index)
            color = self.STAGE_COLORS[idx % len(self.STAGE_COLORS)]
            row_color = "#1f538d" if is_selected else None

            row_frame = ctk.CTkFrame(
                self.stages_frame,
                fg_color=row_color,
                cursor="hand2"
            )
            row_frame.pack(fill="x", pady=2)
            row_frame.bind("<Button-1>", lambda e, i=idx: self._on_stage_click(i))

            # Цветной индикатор
            color_box = tk.Canvas(
                row_frame, width=14, height=14, bg=color,
                highlightthickness=1, highlightbackground="#555555"
            )
            color_box.pack(side="left", padx=(5, 5), pady=5)

            # Название ступени
            stage_label = ctk.CTkLabel(
                row_frame,
                text=f"Ступень {idx + 1} ({len(stage.elements)} эл.)",
                font=("Arial", 10),
                anchor="w"
            )
            stage_label.pack(side="left", fill="x", expand=True)
            stage_label.bind("<Button-1>", lambda e, i=idx: self._on_stage_click(i))

    def _on_stage_click(self, index: int):
        """Обрабатывает клик по ступени в списке."""
        self.selected_stage_index = index
        self.refresh_stages_list()
        self._update_stage_params()
        self.draw_rocket()

    def _update_carrier_params(self):
        """Обновляет общие параметры носителя."""
        if not self.rocket.stages:
            self.stage_count_label.configure(text="—")
            self.start_mass_label.configure(text="—")
            self.payload_mass_label.configure(text="—")
            self.rel_payload_label.configure(text="—")
            self.total_time_label.configure(text="—")
            return

        params = calculate_carrier_params(self.rocket)

        self.stage_count_label.configure(text=str(params["stage_count"]))
        self.start_mass_label.configure(text=f"{params['start_mass']:.2f} кг")
        self.payload_mass_label.configure(text=f"{params['payload_mass']:.2f} кг")
        self.rel_payload_label.configure(text=f"{params['relative_payload_mass']:.4f}")

        if params["total_burn_time"] > 0:
            self.total_time_label.configure(text=f"{params['total_burn_time']:.1f} с")
        else:
            self.total_time_label.configure(text="—")

    def _update_stage_params(self):
        """Обновляет параметры выбранной ступени."""
        if self.selected_stage_index is None or not self.rocket.stages:
            self.stage_title_label.configure(text="Параметры ступени")
            self.stage_start_mass_label.configure(text="—")
            self.stage_fuel_mass_label.configure(text="—")
            self.stage_rel_fuel_label.configure(text="—")
            self.stage_elongation_label.configure(text="—")
            self.engine_thrust_label.configure(text="—")
            self.engine_ttw_entry.delete(0, "end")
            self.engine_consumption_label.configure(text="—")
            self.engine_burn_time_label.configure(text="—")
            return

        stage = self.rocket.stages[self.selected_stage_index]
        params = calculate_stage_params(stage, self.rocket)

        self.stage_title_label.configure(text=f"Ступень {self.selected_stage_index + 1}")
        self.stage_start_mass_label.configure(text=f"{params['start_mass']:.2f} кг")
        self.stage_fuel_mass_label.configure(text=f"{params['fuel_mass']:.2f} кг")
        self.stage_rel_fuel_label.configure(text=f"{params['relative_fuel_mass']:.4f}")
        self.stage_elongation_label.configure(text=f"{params['elongation']:.2f}")

        # Параметры двигателя
        g = 9.80665
        if stage.thrust > 0:
            # Форматирование тяги
            thrust_text = self._format_thrust(stage.thrust)
            self.engine_thrust_label.configure(text=thrust_text)
            # Обновляем Entry для тяговооружённости
            self.engine_ttw_entry.delete(0, "end")
            self.engine_ttw_entry.insert(0, f"{stage.thrust_to_weight:.2f}")
            self.engine_consumption_label.configure(text=f"{stage.fuel_consumption:.2f} кг/с")
            self.engine_burn_time_label.configure(text=f"{stage.burn_time:.1f} с")
        elif params['specific_impulse'] > 0 and params['start_mass'] > 0:
            # Расчёт с тяговооружённостью по умолчанию
            ttw = stage.thrust_to_weight if stage.thrust_to_weight > 0 else 1.2
            thrust = ttw * params['start_mass'] * g
            consumption = thrust / (params['specific_impulse'] * g)
            burn_time = params['fuel_mass'] / consumption if consumption > 0 else 0

            thrust_text = self._format_thrust(thrust)
            self.engine_thrust_label.configure(text=thrust_text)
            self.engine_ttw_entry.delete(0, "end")
            self.engine_ttw_entry.insert(0, f"{ttw:.2f}")
            self.engine_consumption_label.configure(text=f"{consumption:.2f} кг/с")
            self.engine_burn_time_label.configure(text=f"{burn_time:.1f} с")
        else:
            self.engine_thrust_label.configure(text="—")
            self.engine_ttw_entry.delete(0, "end")
            self.engine_consumption_label.configure(text="—")
            self.engine_burn_time_label.configure(text="—")

    def _format_thrust(self, thrust_n: float) -> str:
        """Форматирует тягу в удобные единицы (Н, кН, МН)."""
        if thrust_n >= 1_000_000:
            return f"{thrust_n / 1_000_000:.2f} МН"
        elif thrust_n >= 1000:
            return f"{thrust_n / 1000:.2f} кН"
        else:
            return f"{thrust_n:.0f} Н"

    def _on_thrust_to_weight_change(self, event=None):
        """Обработчик изменения тяговооружённости."""
        if self.selected_stage_index is None or not self.rocket.stages:
            return

        value = self.engine_ttw_entry.get().strip()
        if not value:
            return

        try:
            new_ttw = float(value.replace(",", "."))
            if new_ttw <= 0:
                raise ValueError("Тяговооружённость должна быть положительной")

            stage = self.rocket.stages[self.selected_stage_index]
            params = calculate_stage_params(stage, self.rocket)

            # Пересчитываем параметры двигателя
            recalculate_engine_params(
                stage, new_ttw,
                params['start_mass'],
                params['fuel_mass'],
                params['specific_impulse']
            )

            # Обновляем отображение
            self._update_stage_params()
            self._update_carrier_params()

        except ValueError:
            pass  # Игнорируем некорректный ввод

    def draw_rocket(self):
        """Отрисовывает ракету с выделением выбранной ступени."""
        if not self.renderer:
            return

        # Собираем цвета элементов по ступеням
        element_colors = {}
        for stage_idx, stage in enumerate(self.rocket.stages):
            color = self.STAGE_COLORS[stage_idx % len(self.STAGE_COLORS)]
            for element in stage.elements:
                elem_idx = self.rocket.elements.index(element)
                element_colors[elem_idx] = color

        # Определяем выделенный элемент (первый в выбранной ступени)
        selected_index = None
        if self.selected_stage_index is not None and self.rocket.stages:
            stage = self.rocket.stages[self.selected_stage_index]
            if stage.elements:
                selected_index = self.rocket.elements.index(stage.elements[0])

        self.renderer.draw(self.rocket, selected_index, element_colors)

    def _on_canvas_resize(self, event):
        """Обрабатывает изменение размера холста."""
        self.draw_rocket()

    def refresh_all(self):
        """Обновляет все данные вкладки."""
        self.refresh_stages_list()
        self._update_carrier_params()
        self._update_stage_params()
        self.draw_rocket()


class PlaceholderTab:
    """
    Заглушка для вкладок в разработке.
    """

    def __init__(self, parent: ctk.CTkFrame, title: str = "В разработке"):
        """
        Инициализация
        """
        self.parent = parent
        ctk.CTkLabel(
            parent,
            text=title,
            font=("Arial", 24)
        ).pack(expand=True)
