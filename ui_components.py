"""
Модуль содержит компоненты пользовательского интерфейса.
"""

from __future__ import annotations

import math
import customtkinter as ctk
from tkinter import messagebox
from models import (
    Cylinder, Cone, TruncatedCone, Wings, Element,
    ElementFunction, Material, FuelPair, MATERIALS_DB, FUEL_PAIRS_DB
)


class ElementDialog(ctk.CTkToplevel):
    """
    Диалоговое окно для добавления и редактирования элементов ракеты.
    """

    def __init__(self, parent, title="Добавить элемент", element=None):
        """
        Инициализация диалога.
        """
        super().__init__(parent)

        self.result = None
        self.element = element

        # Настройка окна
        self.title(title)
        self.geometry("400x450")
        self.resizable(False, False)

        # Центрирование окна
        self.transient(parent)
        self.grab_set()

        # Создание интерфейса
        self._create_widgets()

        # Если редактируем элемент, заполняем поля
        if element:
            self._fill_from_element()

    def _create_widgets(self):
        """Создаёт виджеты диалога."""
        # Основной контейнер
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== ВЫБОР ТИПА ЭЛЕМЕНТА ==========
        type_label = ctk.CTkLabel(
            main_frame,
            text="Выберите тип элемента:",
            font=("Arial", 12, "bold")
        )
        type_label.pack(pady=(0, 10))

        # Переменная для хранения выбранного типа
        self.element_type = ctk.StringVar(value="cylinder")

        # RadioButton для цилиндра
        self.cylinder_radio = ctk.CTkRadioButton(
            main_frame,
            text="Цилиндр",
            variable=self.element_type,
            value="cylinder",
            command=self._on_type_change
        )
        self.cylinder_radio.pack(anchor="w", pady=2)

        # RadioButton для конуса
        self.cone_radio = ctk.CTkRadioButton(
            main_frame,
            text="Конус",
            variable=self.element_type,
            value="cone",
            command=self._on_type_change
        )
        self.cone_radio.pack(anchor="w", pady=2)

        # RadioButton для усечённого конуса
        self.truncated_radio = ctk.CTkRadioButton(
            main_frame,
            text="Усечённый конус",
            variable=self.element_type,
            value="truncated_cone",
            command=self._on_type_change
        )
        self.truncated_radio.pack(anchor="w", pady=2)

        # RadioButton для крыльев
        self.wings_radio = ctk.CTkRadioButton(
            main_frame,
            text="Крылья",
            variable=self.element_type,
            value="wings",
            command=self._on_type_change
        )
        self.wings_radio.pack(anchor="w", pady=2)

        # ========== ПОЛЯ ВВОДА ==========
        separator = ctk.CTkFrame(main_frame, height=2)
        separator.pack(fill="x", pady=(15, 15))

        # Контейнер для полей ввода
        self.fields_frame = ctk.CTkFrame(main_frame)
        self.fields_frame.pack(fill="x", pady=10)

        # Поле "Диаметр" (для цилиндра и конуса)
        self.diameter_label = ctk.CTkLabel(
            self.fields_frame,
            text="Диаметр (мм):",
            font=("Arial", 11)
        )
        self.diameter_entry = ctk.CTkEntry(
            self.fields_frame,
            placeholder_text="Введите диаметр"
        )

        # Поле "Диаметр 1" (для усечённого конуса)
        self.diameter1_label = ctk.CTkLabel(
            self.fields_frame,
            text="Диаметр 1 (мм):",
            font=("Arial", 11)
        )
        self.diameter1_entry = ctk.CTkEntry(
            self.fields_frame,
            placeholder_text="Введите диаметр 1"
        )

        # Поле "Диаметр 2" (для усечённого конуса)
        self.diameter2_label = ctk.CTkLabel(
            self.fields_frame,
            text="Диаметр 2 (мм):",
            font=("Arial", 11)
        )
        self.diameter2_entry = ctk.CTkEntry(
            self.fields_frame,
            placeholder_text="Введите диаметр 2"
        )

        # Поле "Длина" (для всех типов)
        self.length_label = ctk.CTkLabel(
            self.fields_frame,
            text="Длина (мм):",
            font=("Arial", 11)
        )
        self.length_entry = ctk.CTkEntry(
            self.fields_frame,
            placeholder_text="Введите длину"
        )

        # Поле "Размах" (для крыльев)
        self.wingspan_label = ctk.CTkLabel(
            self.fields_frame,
            text="Размах (мм):",
            font=("Arial", 11)
        )
        self.wingspan_entry = ctk.CTkEntry(
            self.fields_frame,
            placeholder_text="Введите размах"
        )

        # Поле "Хорда" (для крыльев)
        self.chord_label = ctk.CTkLabel(
            self.fields_frame,
            text="Хорда (мм):",
            font=("Arial", 11)
        )
        self.chord_entry = ctk.CTkEntry(
            self.fields_frame,
            placeholder_text="Введите хорду"
        )

        # Изначально показываем поля для цилиндра
        self._on_type_change()

        # ========== КНОПКИ ==========
        buttons_frame = ctk.CTkFrame(main_frame)
        buttons_frame.pack(fill="x", pady=(20, 0))

        # Кнопка OK
        ok_button = ctk.CTkButton(
            buttons_frame,
            text="OK",
            width=150,
            height=32,
            command=self._on_ok,
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        )
        ok_button.pack(side="left", padx=(0, 10))

        # Кнопка Отмена
        cancel_button = ctk.CTkButton(
            buttons_frame,
            text="Отмена",
            width=150,
            height=32,
            command=self._on_cancel,
            fg_color="#d32f2f",
            hover_color="#b71c1c"
        )
        cancel_button.pack(side="right")

        # Привязка Enter к OK
        self.bind('<Return>', lambda e: self._on_ok())
        self.bind('<Escape>', lambda e: self._on_cancel())

    def _on_type_change(self):
        """Обрабатывает изменение типа элемента."""
        # Скрываем все поля
        self.diameter_label.pack_forget()
        self.diameter_entry.pack_forget()
        self.diameter1_label.pack_forget()
        self.diameter1_entry.pack_forget()
        self.diameter2_label.pack_forget()
        self.diameter2_entry.pack_forget()
        self.length_label.pack_forget()
        self.length_entry.pack_forget()
        self.wingspan_label.pack_forget()
        self.wingspan_entry.pack_forget()
        self.chord_label.pack_forget()
        self.chord_entry.pack_forget()

        element_type = self.element_type.get()

        if element_type in ["cylinder", "cone"]:
            # Цилиндр или конус: показываем diameter и length
            self.diameter_label.pack(anchor="w", pady=(5, 0))
            self.diameter_entry.pack(fill="x", pady=(0, 10))
            self.length_label.pack(anchor="w", pady=(5, 0))
            self.length_entry.pack(fill="x", pady=(0, 10))

        elif element_type == "truncated_cone":
            # Усечённый конус: показываем diameter1, diameter2 и length
            self.diameter1_label.pack(anchor="w", pady=(5, 0))
            self.diameter1_entry.pack(fill="x", pady=(0, 10))
            self.diameter2_label.pack(anchor="w", pady=(5, 0))
            self.diameter2_entry.pack(fill="x", pady=(0, 10))
            self.length_label.pack(anchor="w", pady=(5, 0))
            self.length_entry.pack(fill="x", pady=(0, 10))

        elif element_type == "wings":
            # Крылья: показываем wingspan и chord
            self.wingspan_label.pack(anchor="w", pady=(5, 0))
            self.wingspan_entry.pack(fill="x", pady=(0, 10))
            self.chord_label.pack(anchor="w", pady=(5, 0))
            self.chord_entry.pack(fill="x", pady=(0, 10))

    def _on_ok(self):
        """Обрабатывает нажатие кнопки OK."""
        try:
            element_type = self.element_type.get()

            # Получаем и валидируем значения
            if element_type == "cylinder":
                diameter = self._validate_field(self.diameter_entry.get(), "Диаметр")
                length = self._validate_field(self.length_entry.get(), "Длина")
                self.result = Cylinder(diameter, length)

            elif element_type == "cone":
                diameter = self._validate_field(self.diameter_entry.get(), "Диаметр")
                length = self._validate_field(self.length_entry.get(), "Длина")
                self.result = Cone(diameter, length)

            elif element_type == "truncated_cone":
                diameter1 = self._validate_field(self.diameter1_entry.get(), "Диаметр 1")
                diameter2 = self._validate_field(self.diameter2_entry.get(), "Диаметр 2")
                length = self._validate_field(self.length_entry.get(), "Длина")
                self.result = TruncatedCone(diameter1, diameter2, length)

            elif element_type == "wings":
                wingspan = self._validate_field(self.wingspan_entry.get(), "Размах")
                chord = self._validate_field(self.chord_entry.get(), "Хорда")
                self.result = Wings(wingspan, chord)

            # Закрываем окно
            self.destroy()

        except ValueError as e:
            # Показываем сообщение об ошибке
            messagebox.showerror("Ошибка", str(e), parent=self)

    def _validate_field(self, value: str, field_name: str) -> float:
        """
        Валидирует поле ввода.
        """
        if not value or not value.strip():
            raise ValueError(f"Поле '{field_name}' не может быть пустым")

        try:
            num_value = float(value)
        except ValueError:
            raise ValueError(f"Поле '{field_name}' должно содержать число")

        if num_value <= 0:
            raise ValueError(f"Поле '{field_name}' должно быть положительным числом")

        return num_value

    def _on_cancel(self):
        """Обрабатывает нажатие кнопки Отмена."""
        self.result = None
        self.destroy()

    def _fill_from_element(self):
        """Заполняет поля значениями из редактируемого элемента."""
        if not self.element:
            return

        info = self.element.get_info()
        element_type = info["type"]

        # Определяем тип элемента и устанавливаем соответствующий RadioButton
        if element_type == "Цилиндр":
            self.element_type.set("cylinder")
            self._on_type_change()
            self.diameter_entry.insert(0, str(info["diameter"]))
            self.length_entry.insert(0, str(info["length"]))

        elif element_type == "Конус":
            self.element_type.set("cone")
            self._on_type_change()
            self.diameter_entry.insert(0, str(info["diameter"]))
            self.length_entry.insert(0, str(info["length"]))

        elif element_type == "Усечённый конус":
            self.element_type.set("truncated_cone")
            self._on_type_change()
            self.diameter1_entry.insert(0, str(info["diameter1"]))
            self.diameter2_entry.insert(0, str(info["diameter2"]))
            self.length_entry.insert(0, str(info["length"]))

        elif element_type == "Крылья":
            self.element_type.set("wings")
            self._on_type_change()
            self.wingspan_entry.insert(0, str(info["wingspan"]))
            self.chord_entry.insert(0, str(info["chord"]))

    def get_result(self):
        """
        Возвращает созданный/отредактированный элемент.
        """
        return self.result


class FunctionDialog(ctk.CTkToplevel):
    """
    Диалоговое окно для назначения функции элементу ракеты.
    """

    def __init__(self, parent, element: Element, element_index: int):
        """
        Инициализация диалога.
        """
        super().__init__(parent)

        self.element = element
        self.result = None  # выбранная функция или None

        # Настройка окна
        self.title("Назначение функции")
        self.geometry("380x370")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self._create_widgets(element_index)

        self.bind('<Return>', lambda e: self._on_ok())
        self.bind('<Escape>', lambda e: self._on_cancel())

    def _create_widgets(self, element_index: int):
        """Создаёт виджеты диалога."""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Информация об элементе
        info = self.element.get_info()
        info_text = f"Элемент №{element_index + 1}: {info['type']}"
        ctk.CTkLabel(
            main_frame,
            text=info_text,
            font=("Arial", 12, "bold")
        ).pack(pady=(0, 5))

        current_func = self.element.function
        current_text = f"Текущая функция: {current_func.value if current_func else 'Не назначена'}"
        ctk.CTkLabel(
            main_frame,
            text=current_text,
            font=("Arial", 10),
            text_color="#aaaaaa"
        ).pack(pady=(0, 15))

        # Разделитель
        ctk.CTkFrame(main_frame, height=2).pack(fill="x", pady=(0, 10))

        # RadioButton для выбора функции
        ctk.CTkLabel(
            main_frame,
            text="Выберите функцию:",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))

        self.selected_function = ctk.StringVar(
            value=current_func.name if current_func else ""
        )

        for func in ElementFunction:
            ctk.CTkRadioButton(
                main_frame,
                text=func.value,
                variable=self.selected_function,
                value=func.name
            ).pack(anchor="w", pady=3)

        # Кнопки
        buttons_frame = ctk.CTkFrame(main_frame)
        buttons_frame.pack(fill="x", pady=(20, 0))

        ctk.CTkButton(
            buttons_frame,
            text="OK",
            width=150,
            height=32,
            command=self._on_ok,
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons_frame,
            text="Отмена",
            width=150,
            height=32,
            command=self._on_cancel,
            fg_color="#d32f2f",
            hover_color="#b71c1c"
        ).pack(side="right")

    def _on_ok(self):
        """Обрабатывает нажатие OK."""
        selected = self.selected_function.get()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите функцию элемента", parent=self)
            return
        self.result = ElementFunction[selected]
        self.destroy()

    def _on_cancel(self):
        """Обрабатывает нажатие Отмена."""
        self.result = None
        self.destroy()

    def get_result(self) -> ElementFunction | None:
        """Возвращает выбранную функцию или None."""
        return self.result


class ShellMassDialog(ctk.CTkToplevel):
    """
    Диалоговое окно для расчёта массы корпуса элемента.
    """

    def __init__(self, parent, element: Element, element_index: int):
        """
        Инициализация диалога.

        Args:
            parent: Родительское окно
            element: Элемент для расчёта
            element_index: Номер элемента (для отображения)
        """
        super().__init__(parent)

        self.element = element
        self.result_applied = False

        # Настройка окна
        self.title("Корпус — расчёт массы")
        self.geometry("500x680")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self._create_widgets(element_index)

        self.bind('<Return>', lambda e: self._on_ok())
        self.bind('<Escape>', lambda e: self._on_cancel())

    def _create_widgets(self, element_index: int):
        """Создаёт виджеты диалога."""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Информация об элементе
        info = self.element.get_info()
        info_text = f"Элемент №{element_index + 1}: {info['type']}"
        ctk.CTkLabel(
            main_frame,
            text=info_text,
            font=("Arial", 12, "bold")
        ).pack(pady=(0, 5))

        # Площадь боковой поверхности
        area_mm2 = self.element.calculate_surface_area()
        area_m2 = area_mm2 / 1e6
        ctk.CTkLabel(
            main_frame,
            text=f"Площадь боковой поверхности: {area_m2:.4f} м²",
            font=("Arial", 10),
            text_color="#aaaaaa"
        ).pack(pady=(0, 10))

        ctk.CTkFrame(main_frame, height=2).pack(fill="x", pady=(0, 10))

        # ========== ТОЛЩИНА ОБОЛОЧКИ ==========
        ctk.CTkLabel(
            main_frame,
            text="Толщина оболочки (мм):",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(5, 0))

        self.thickness_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Введите толщину"
        )
        self.thickness_entry.pack(fill="x", pady=(0, 10))

        # Заполняем текущее значение
        if self.element.shell_thickness is not None:
            self.thickness_entry.insert(0, str(self.element.shell_thickness))

        # ========== ВЫБОР МАТЕРИАЛА ==========
        ctk.CTkLabel(
            main_frame,
            text="Материал корпуса:",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(5, 0))

        material_names = [m.name for m in MATERIALS_DB]
        current_material = self.element.material.name if self.element.material else material_names[0]

        self.material_var = ctk.StringVar(value=current_material)
        self.material_menu = ctk.CTkOptionMenu(
            main_frame,
            values=material_names,
            variable=self.material_var,
            command=self._on_material_change
        )
        self.material_menu.pack(fill="x", pady=(0, 5))

        # ========== ХАРАКТЕРИСТИКИ МАТЕРИАЛА ==========
        props_frame = ctk.CTkFrame(main_frame)
        props_frame.pack(fill="x", pady=(5, 5))

        # Таблица характеристик
        props_grid = ctk.CTkFrame(props_frame)
        props_grid.pack(fill="x", padx=5, pady=5)

        # Заголовки
        headers = ["Параметр", "Значение"]
        for col, header in enumerate(headers):
            ctk.CTkLabel(
                props_grid, text=header, font=("Arial", 9, "bold"),
                text_color="#aaaaaa"
            ).grid(row=0, column=col, sticky="w", padx=5, pady=2)

        # Плотность
        ctk.CTkLabel(props_grid, text="Плотность ρ:", font=("Arial", 9)).grid(
            row=1, column=0, sticky="w", padx=5, pady=1)
        self.rho_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"))
        self.rho_label.grid(row=1, column=1, sticky="w", padx=5, pady=1)

        # Предел прочности
        ctk.CTkLabel(props_grid, text="Предел прочности σв:", font=("Arial", 9)).grid(
            row=2, column=0, sticky="w", padx=5, pady=1)
        self.sigma_v_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"))
        self.sigma_v_label.grid(row=2, column=1, sticky="w", padx=5, pady=1)

        # Предел текучести
        ctk.CTkLabel(props_grid, text="Предел текучести σ0.2:", font=("Arial", 9)).grid(
            row=3, column=0, sticky="w", padx=5, pady=1)
        self.sigma_02_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"))
        self.sigma_02_label.grid(row=3, column=1, sticky="w", padx=5, pady=1)

        # Модуль упругости
        ctk.CTkLabel(props_grid, text="Модуль Юнга E:", font=("Arial", 9)).grid(
            row=4, column=0, sticky="w", padx=5, pady=1)
        self.E_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"))
        self.E_label.grid(row=4, column=1, sticky="w", padx=5, pady=1)

        # Коэффициент Пуассона
        ctk.CTkLabel(props_grid, text="Коэф. Пуассона μ:", font=("Arial", 9)).grid(
            row=5, column=0, sticky="w", padx=5, pady=1)
        self.mu_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"))
        self.mu_label.grid(row=5, column=1, sticky="w", padx=5, pady=1)

        # Описание применимости
        ctk.CTkLabel(
            main_frame,
            text="Применение:",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(5, 2))

        self.description_label = ctk.CTkLabel(
            main_frame,
            text="",
            font=("Arial", 9),
            text_color="#aaaaaa",
            wraplength=440,
            justify="left"
        )
        self.description_label.pack(anchor="w", pady=(0, 5))

        ctk.CTkFrame(main_frame, height=2).pack(fill="x", pady=(5, 10))

        # ========== РЕЗУЛЬТАТ ==========
        ctk.CTkLabel(
            main_frame,
            text="Масса корпуса:",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(5, 0))

        self.mass_result_label = ctk.CTkLabel(
            main_frame,
            text="—",
            font=("Arial", 14, "bold"),
            text_color="#4fc3f7"
        )
        self.mass_result_label.pack(anchor="w", pady=(0, 10))

        # Привязка автопересчёта при вводе толщины
        self.thickness_entry.bind('<KeyRelease>', lambda e: self._recalculate())

        # Начальный расчёт
        self._on_material_change(current_material)

        # ========== КНОПКИ ==========
        buttons_frame = ctk.CTkFrame(main_frame)
        buttons_frame.pack(fill="x", pady=(10, 0))

        ctk.CTkButton(
            buttons_frame,
            text="Запись",
            width=150,
            height=32,
            command=self._on_ok,
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons_frame,
            text="Отмена",
            width=150,
            height=32,
            command=self._on_cancel,
            fg_color="#d32f2f",
            hover_color="#b71c1c"
        ).pack(side="right")

    def _get_selected_material(self) -> Material | None:
        """Возвращает выбранный материал из справочника."""
        name = self.material_var.get()
        for m in MATERIALS_DB:
            if m.name == name:
                return m
        return None

    def _on_material_change(self, _value):
        """Обрабатывает смену материала."""
        material = self._get_selected_material()
        if material:
            # Плотность
            self.rho_label.configure(text=f"{material.rho} кг/м³")

            # Предел прочности (МПа)
            sigma_v_mpa = material.sigma_v / 1e6
            self.sigma_v_label.configure(text=f"{sigma_v_mpa:.0f} МПа")

            # Предел текучести (МПа)
            sigma_02_mpa = material.sigma_02 / 1e6
            self.sigma_02_label.configure(text=f"{sigma_02_mpa:.0f} МПа")

            # Модуль упругости (ГПа)
            E_gpa = material.E / 1e9
            self.E_label.configure(text=f"{E_gpa:.0f} ГПа")

            # Коэффициент Пуассона
            self.mu_label.configure(text=f"{material.mu:.2f}")

            # Описание применимости
            self.description_label.configure(text=material.description)

        self._recalculate()

    def _recalculate(self):
        """Пересчитывает массу корпуса."""
        material = self._get_selected_material()
        thickness_str = self.thickness_entry.get().strip()

        if not thickness_str or not material:
            self.mass_result_label.configure(text="—")
            return

        try:
            thickness = float(thickness_str)
            if thickness <= 0:
                self.mass_result_label.configure(text="—")
                return
        except ValueError:
            self.mass_result_label.configure(text="—")
            return

        area_mm2 = self.element.calculate_surface_area()
        mass_kg = area_mm2 * thickness * material.rho / 1e9
        self.mass_result_label.configure(text=f"{mass_kg:.4f} кг")

    def _on_ok(self):
        """Применяет параметры к элементу."""
        # Валидация толщины
        thickness_str = self.thickness_entry.get().strip()
        if not thickness_str:
            messagebox.showerror("Ошибка", "Введите толщину оболочки", parent=self)
            return

        try:
            thickness = float(thickness_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Толщина должна быть числом", parent=self)
            return

        if thickness <= 0:
            messagebox.showerror("Ошибка", "Толщина должна быть положительным числом", parent=self)
            return

        material = self._get_selected_material()
        if not material:
            messagebox.showerror("Ошибка", "Выберите материал", parent=self)
            return

        # Записываем в элемент
        self.element.shell_thickness = thickness
        self.element.material = material
        self.result_applied = True
        self.destroy()

    def _on_cancel(self):
        """Отмена."""
        self.result_applied = False
        self.destroy()


class CargoMassDialog(ctk.CTkToplevel):
    """
    Диалоговое окно для расчёта массы груза.
    """

    def __init__(self, parent, element: Element, element_index: int):
        """
        Инициализация диалога.
        """
        super().__init__(parent)

        self.element = element
        self.result_applied = False

        func = element.function

        # Определяем режим
        if func == ElementFunction.PAYLOAD:
            self._mode = "payload"
            self.title("Груз — полезная нагрузка")
            self.geometry("420x350")
        elif func == ElementFunction.FUEL:
            self._mode = "fuel"
            self.title("Груз — топливный отсек")
            self.geometry("420x480")
        else:
            # Для остальных функций — нет данных для ввода
            messagebox.showinfo(
                "Информация",
                f"Для функции «{func.value if func else 'Не назначена'}» "
                "расчёт массы груза не предусмотрен.\n\n"
                "Расчёт доступен для:\n"
                "• Полезная нагрузка\n"
                "• Топливный отсек",
                parent=parent
            )
            self.destroy()
            return

        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        if self._mode == "payload":
            self._create_payload_widgets(element_index)
        else:
            self._create_fuel_widgets(element_index)

        self.bind('<Return>', lambda e: self._on_ok())
        self.bind('<Escape>', lambda e: self._on_cancel())

    def _create_payload_widgets(self, element_index: int):
        """Создаёт виджеты для режима полезной нагрузки."""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Информация
        info = self.element.get_info()
        ctk.CTkLabel(
            main_frame,
            text=f"Элемент №{element_index + 1}: {info['type']}",
            font=("Arial", 12, "bold")
        ).pack(pady=(0, 5))

        ctk.CTkLabel(
            main_frame,
            text="Функция: Полезная нагрузка",
            font=("Arial", 10),
            text_color="#f0c040"
        ).pack(pady=(0, 10))

        ctk.CTkFrame(main_frame, height=2).pack(fill="x", pady=(0, 10))

        # Масса ПН
        ctk.CTkLabel(
            main_frame,
            text="Масса полезной нагрузки (кг):",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(5, 0))

        self.payload_mass_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Введите массу"
        )
        self.payload_mass_entry.pack(fill="x", pady=(0, 10))

        if self.element.payload_mass is not None:
            self.payload_mass_entry.insert(0, str(self.element.payload_mass))

        # Координата ЦМ
        ctk.CTkLabel(
            main_frame,
            text="Координата центра масс ПН (мм):",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(5, 0))

        self.payload_cm_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Введите координату ЦМ"
        )
        self.payload_cm_entry.pack(fill="x", pady=(0, 15))

        if self.element.payload_cm is not None:
            self.payload_cm_entry.insert(0, str(self.element.payload_cm))

        # Кнопки
        self._create_buttons(main_frame)

    def _create_fuel_widgets(self, element_index: int):
        """Создаёт виджеты для режима топливного отсека."""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Информация об элементе
        info = self.element.get_info()
        ctk.CTkLabel(
            main_frame,
            text=f"Элемент №{element_index + 1}: {info['type']}",
            font=("Arial", 12, "bold")
        ).pack(pady=(0, 5))

        ctk.CTkLabel(
            main_frame,
            text="Функция: Топливный отсек",
            font=("Arial", 10),
            text_color="#d08030"
        ).pack(pady=(0, 3))

        # Объём элемента
        volume_mm3 = self.element.calculate_volume()
        volume_m3 = volume_mm3 / 1e9
        self._volume_m3 = volume_m3  # сохраняем для расчёта массы
        ctk.CTkLabel(
            main_frame,
            text=f"Объём элемента: {volume_m3:.4f} м³",
            font=("Arial", 10),
            text_color="#aaaaaa"
        ).pack(pady=(0, 10))

        ctk.CTkFrame(main_frame, height=2).pack(fill="x", pady=(0, 10))

        # ========== ВЫБОР ТОПЛИВНОЙ ПАРЫ ==========
        ctk.CTkLabel(
            main_frame,
            text="Топливная пара:",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(5, 0))

        fuel_pair_names = [fp.name for fp in FUEL_PAIRS_DB]
        current_pair = None
        if self.element.fuel_pair:
            current_pair = self.element.fuel_pair.name
        if current_pair not in fuel_pair_names:
            current_pair = fuel_pair_names[0]

        self.fuel_pair_var = ctk.StringVar(value=current_pair)
        self.fuel_pair_menu = ctk.CTkOptionMenu(
            main_frame,
            values=fuel_pair_names,
            variable=self.fuel_pair_var,
            command=self._on_fuel_pair_change
        )
        self.fuel_pair_menu.pack(fill="x", pady=(0, 5))

        # ========== ХАРАКТЕРИСТИКИ ТОПЛИВНОЙ ПАРЫ (горизонтальная таблица) ==========
        props_frame = ctk.CTkFrame(main_frame)
        props_frame.pack(fill="x", pady=(5, 5))

        props_grid = ctk.CTkFrame(props_frame)
        props_grid.pack(fill="x", padx=5, pady=5)

        # Заголовки (строка 0)
        headers = ["ρ_о", "ρ_г", "I", "κ", "ρ_ср"]
        for col, header in enumerate(headers):
            ctk.CTkLabel(
                props_grid, text=header, font=("Arial", 9, "bold"),
                text_color="#aaaaaa", width=65
            ).grid(row=0, column=col, padx=3, pady=2)

        # Значения (строка 1)
        self.rho_o_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"), width=65)
        self.rho_o_label.grid(row=1, column=0, padx=3, pady=2)

        self.rho_f_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"), width=65)
        self.rho_f_label.grid(row=1, column=1, padx=3, pady=2)

        self.impulse_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"), width=65)
        self.impulse_label.grid(row=1, column=2, padx=3, pady=2)

        self.km_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"), width=65)
        self.km_label.grid(row=1, column=3, padx=3, pady=2)

        self.rho_avg_label = ctk.CTkLabel(props_grid, text="—", font=("Arial", 9, "bold"), width=65)
        self.rho_avg_label.grid(row=1, column=4, padx=3, pady=2)

        # Описание применимости
        ctk.CTkLabel(
            main_frame,
            text="Применение:",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(5, 2))

        self.fuel_description_label = ctk.CTkLabel(
            main_frame,
            text="",
            font=("Arial", 9),
            text_color="#aaaaaa",
            wraplength=360,
            justify="left"
        )
        self.fuel_description_label.pack(anchor="w", pady=(0, 5))

        ctk.CTkFrame(main_frame, height=2).pack(fill="x", pady=(5, 10))

        # ========== РЕЗУЛЬТАТ ==========
        ctk.CTkLabel(
            main_frame,
            text="Масса топлива:",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(5, 0))

        self.fuel_mass_result_label = ctk.CTkLabel(
            main_frame,
            text="—",
            font=("Arial", 14, "bold"),
            text_color="#4fc3f7"
        )
        self.fuel_mass_result_label.pack(anchor="w", pady=(0, 10))

        # Начальный расчёт
        self._on_fuel_pair_change(current_pair)

        # Кнопки
        self._create_buttons(main_frame)

    def _get_selected_fuel_pair(self) -> FuelPair | None:
        """Возвращает выбранную топливную пару из справочника."""
        name = self.fuel_pair_var.get()
        for fp in FUEL_PAIRS_DB:
            if fp.name == name:
                return fp
        return None

    def _on_fuel_pair_change(self, _value):
        """Обрабатывает смену топливной пары."""
        fp = self._get_selected_fuel_pair()
        if fp:
            self.rho_o_label.configure(text=f"{fp.rho_o:.0f}")
            self.rho_f_label.configure(text=f"{fp.rho_f:.0f}")
            self.impulse_label.configure(text=f"{fp.specific_impulse:.1f}")
            self.km_label.configure(text=f"{fp.km:.3f}")
            self.rho_avg_label.configure(text=f"{fp.rho_avg:.0f}")
            self.fuel_description_label.configure(text=fp.description)

            # Расчёт массы топлива
            fuel_mass = self._volume_m3 * fp.rho_avg
            self.fuel_mass_result_label.configure(text=f"{fuel_mass:.2f} кг")

    def _create_buttons(self, parent_frame):
        """Создаёт кнопки OK/Отмена."""
        buttons_frame = ctk.CTkFrame(parent_frame)
        buttons_frame.pack(fill="x", pady=(10, 0))

        ctk.CTkButton(
            buttons_frame,
            text="Запись",
            width=150,
            height=32,
            command=self._on_ok,
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons_frame,
            text="Отмена",
            width=150,
            height=32,
            command=self._on_cancel,
            fg_color="#d32f2f",
            hover_color="#b71c1c"
        ).pack(side="right")

    def _validate_positive(self, value: str, field_name: str) -> float:
        """Валидирует поле как положительное число."""
        if not value or not value.strip():
            raise ValueError(f"Поле «{field_name}» не может быть пустым")
        try:
            num = float(value)
        except ValueError:
            raise ValueError(f"Поле «{field_name}» должно содержать число")
        if num <= 0:
            raise ValueError(f"Поле «{field_name}» должно быть положительным числом")
        return num

    def _on_ok(self):
        """Применяет данные к элементу."""
        try:
            if self._mode == "payload":
                mass = self._validate_positive(
                    self.payload_mass_entry.get(), "Масса ПН"
                )
                # Если координата ЦМ не задана — берём середину элемента
                cm_str = self.payload_cm_entry.get().strip()
                if not cm_str:
                    cm = self.element.length / 2 if hasattr(self.element, 'length') else 0.0
                else:
                    cm = self._validate_positive(cm_str, "Координата ЦМ")
                self.element.payload_mass = mass
                self.element.payload_cm = cm

            elif self._mode == "fuel":
                fuel_pair = self._get_selected_fuel_pair()
                if not fuel_pair:
                    raise ValueError("Выберите топливную пару")

                self.element.fuel_pair = fuel_pair

            self.result_applied = True
            self.destroy()

        except ValueError as e:
            messagebox.showerror("Ошибка", str(e), parent=self)

    def _on_cancel(self):
        """Отмена."""
        self.result_applied = False
        self.destroy()
