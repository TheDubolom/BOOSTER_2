"""
Главный модуль приложения BOOSTER 2.
Содержит класс MainWindow - главное окно приложения.
"""

import customtkinter as ctk
from models import Rocket, Cylinder, Cone
from tabs import SchemaTab, KompanovkaTab, NositelTab, PlaceholderTab


class MainWindow(ctk.CTk):
    """
    Главное окно приложения для проектирования ракет-носителей.
    Содержит меню навигации, систему вкладок и статус-бар.
    """

    def __init__(self):
        """Инициализация главного окна приложения."""
        super().__init__()

        # Модель данных - экземпляр ракеты
        self.rocket = Rocket()

        # Ссылки на вкладки для синхронизации
        self.schema_tab = None
        self.kompanovka_tab = None
        self.nositel_tab = None

        # ========== НАСТРОЙКА ОКНА ==========
        self.title("BOOSTER 2")
        self.geometry("1400x800")
        self.minsize(1200, 700)

        # Центрирование окна на экране
        self._center_window()

        # ========== СОЗДАНИЕ ИНТЕРФЕЙСА ==========
        self._create_status_bar()
        self._create_tab_view()

        # ========== ТЕСТОВЫЕ ДАННЫЕ ==========
        self.rocket.add_element(Cylinder(1000, 5000))
        self.rocket.add_element(Cone(1000, 2000))

        # Инициализация вкладок
        self.schema_tab.refresh_table()
        self.schema_tab.update_calculations()
        self.kompanovka_tab.refresh_table()
        self.update_status_bar()

        # Отрисовываем ракету после загрузки окна
        self.after(100, self.schema_tab.draw_rocket)
        self.after(100, self.kompanovka_tab.draw_rocket)

    def _center_window(self):
        """Центрирует окно на экране."""
        self.update_idletasks()

        window_width = 1400
        window_height = 800

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.geometry(f"{window_width}x{window_height}+{x}+{y}")

    def _create_tab_view(self):
        """Создаёт систему вкладок приложения."""
        tab_names = ["Схема", "Компоновка", "Носитель", "Траектория", "Проект"]

        # Создание TabView
        self.tabview = ctk.CTkTabview(self, corner_radius=0)
        self.tabview.pack(side="top", fill="both", expand=True, padx=0, pady=0)

        # Добавление всех вкладок
        for tab_name in tab_names:
            self.tabview.add(tab_name)

        # ========== НАПОЛНЕНИЕ ВКЛАДОК ==========

        # Вкладка "Схема" — главная функциональная вкладка
        self.schema_tab = SchemaTab(
            self.tabview.tab("Схема"),
            self.rocket,
            on_change_callback=self.update_status_bar
        )

        # Вкладка "Компоновка"
        self.kompanovka_tab = KompanovkaTab(
            self.tabview.tab("Компоновка"),
            self.rocket,
            on_change_callback=self.update_status_bar
        )

        # Вкладка "Носитель"
        self.nositel_tab = NositelTab(
            self.tabview.tab("Носитель"),
            self.rocket,
            on_change_callback=self.update_status_bar
        )

        # Остальные вкладки — заглушки
        PlaceholderTab(self.tabview.tab("Траектория"))
        PlaceholderTab(self.tabview.tab("Проект"))

        # Устанавливаем активной вкладку "Схема"
        self.tabview.set("Схема")

    def _create_status_bar(self):
        """Создаёт статус-бар в нижней части окна."""
        self.status_frame = ctk.CTkFrame(self, height=35, corner_radius=0)
        self.status_frame.pack(side="bottom", fill="x", padx=0, pady=0)
        self.status_frame.pack_propagate(False)

        # Левая часть — общий статус
        self.status_label_left = ctk.CTkLabel(
            self.status_frame,
            text="Статус: Готов к работе",
            font=("Arial", 11),
            anchor="w"
        )
        self.status_label_left.pack(side="left", padx=10)

        # Кнопка "Выход"
        self.exit_button = ctk.CTkButton(
            self.status_frame,
            text="Выход",
            width=80,
            height=25,
            font=("Arial", 11, "bold"),
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            command=self.quit
        )
        self.exit_button.pack(side="right", padx=10)

        # Правая часть — количество элементов
        self.status_label_right = ctk.CTkLabel(
            self.status_frame,
            text="Элементов: 0",
            font=("Arial", 11),
            anchor="e"
        )
        self.status_label_right.pack(side="right", padx=10)

    def update_status_bar(self):
        """Обновляет информацию в статус-баре и синхронизирует вкладки."""
        if self.schema_tab:
            count = self.schema_tab.get_elements_count()
            self.status_label_right.configure(text=f"Элементов: {count}")
        if self.kompanovka_tab:
            self.kompanovka_tab.refresh_table()
            self.kompanovka_tab.draw_rocket()
        if self.nositel_tab:
            self.nositel_tab.refresh_all()


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
