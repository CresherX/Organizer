import customtkinter as ctk

import logic
from logic import APP_NAME, APP_VERSION

ctk.set_appearance_mode("dark")

# ---------- палитра ----------
BG_MAIN = "#17141F"
BG_SIDEBAR = "#1C1826"
BG_CARD = "#272334"
BG_CARD_HOVER = "#322C42"
BORDER = "#2E2A3E"
ACCENT = "#7C5CFC"
ACCENT_HOVER = "#8E72FF"
TEXT_MAIN = "#FFFFFF"
TEXT_MUTED = "#8B86A0"


class FlowNote(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1244x686")
        self.resizable(False, False)
        self.configure(fg_color=BG_MAIN)

        logic.seed_if_empty()

        # ---------- состояние ----------
        self._selected_menu = None   # выбранный пункт меню
        self._selected_card = None   # открытая карточка
        self._section = "all"        # текущий раздел: "all" или "trash"
        self._is_add = False         # True — добавление, False — редакция
        self._about_visible = False  # открыт ли экран "О приложении"
        self._cards = []             # карточки текущего списка
        self._top_card = None        # верхняя карточка (для вставки новых)

        # ================= ЛЕВАЯ КОЛОНКА =================
        left = ctk.CTkFrame(self, width=248, fg_color=BG_SIDEBAR, corner_radius=0)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        btn_new = ctk.CTkButton(left, text="+  Новая заметка", command=self.new_note,
                                height=44, corner_radius=10, fg_color=ACCENT,
                                hover_color=ACCENT_HOVER,
                                font=("Segoe UI", 14, "bold"))
        btn_new.pack(padx=16, pady=(20, 24), fill="x")

        # --- пункт меню: Все заметки (выбран по умолчанию) ---
        self._m_all = ctk.CTkFrame(left, height=44, corner_radius=8,
                                   fg_color=BG_CARD_HOVER)
        self._m_all.pack(padx=12, pady=4, fill="x")
        self._m_all.pack_propagate(False)
        lbl = ctk.CTkLabel(self._m_all, text="📄", width=30, font=("Segoe UI", 14))
        lbl.pack(side="left", padx=(12, 8))
        lbl = ctk.CTkLabel(self._m_all, text="Все заметки", font=("Segoe UI", 14),
                           text_color=TEXT_MAIN)
        lbl.pack(side="left")
        self._count_all = ctk.CTkLabel(self._m_all, text="0", font=("Segoe UI", 14),
                                       text_color=TEXT_MUTED)
        self._count_all.pack(side="right", padx=14)
        self.deep_bind(self._m_all, lambda e: self._hover_menu(self._m_all, True),
                       lambda e: self._hover_menu(self._m_all, False),
                       lambda e: self.select_menu(self._m_all))
        self._selected_menu = self._m_all

        # --- пункт меню: Корзина ---
        self._m_trash = ctk.CTkFrame(left, height=44, corner_radius=8,
                                     fg_color=BG_SIDEBAR)
        self._m_trash.pack(padx=12, pady=4, fill="x")
        self._m_trash.pack_propagate(False)
        lbl = ctk.CTkLabel(self._m_trash, text="🗑", width=30, font=("Segoe UI", 14))
        lbl.pack(side="left", padx=(12, 8))
        lbl = ctk.CTkLabel(self._m_trash, text="Корзина", font=("Segoe UI", 14),
                           text_color=TEXT_MAIN)
        lbl.pack(side="left")
        self._count_trash = ctk.CTkLabel(self._m_trash, text="0",
                                         font=("Segoe UI", 14),
                                         text_color=TEXT_MUTED)
        self._count_trash.pack(side="right", padx=14)
        self.deep_bind(self._m_trash, lambda e: self._hover_menu(self._m_trash, True),
                       lambda e: self._hover_menu(self._m_trash, False),
                       lambda e: self.select_menu(self._m_trash))

        # --- нижний пункт: О приложении ---
        self._m_about = ctk.CTkFrame(left, height=44, corner_radius=8,
                                     fg_color=BG_SIDEBAR)
        self._m_about.pack(side="bottom", padx=12, pady=(0, 16), fill="x")
        self._m_about.pack_propagate(False)
        lbl = ctk.CTkLabel(self._m_about, text="ℹ", width=30, font=("Segoe UI", 14),
                           text_color=TEXT_MAIN)
        lbl.pack(side="left", padx=(12, 8))
        lbl = ctk.CTkLabel(self._m_about, text="О приложении", font=("Segoe UI", 14),
                           text_color=TEXT_MAIN)
        lbl.pack(side="left")
        self.deep_bind(self._m_about, lambda e: self._hover_menu(self._m_about, True),
                       lambda e: self._hover_menu(self._m_about, False),
                       lambda e: self.select_menu(self._m_about))

        # ================= СРЕДНЯЯ КОЛОНКА =================
        self._middle = ctk.CTkFrame(self, width=372, fg_color=BG_MAIN,
                                    corner_radius=0)
        self._middle.pack(side="left", fill="y")
        self._middle.pack_propagate(False)

        self._search = ctk.CTkEntry(self._middle,
                                    placeholder_text="Поиск... (Enter — найти)",
                                    height=44, corner_radius=10, fg_color=BG_CARD,
                                    border_width=0, font=("Segoe UI", 13),
                                    text_color=TEXT_MAIN,
                                    placeholder_text_color=TEXT_MUTED)
        self._search.pack(padx=14, pady=(16, 12), fill="x")
        self._search.bind("<Return>", lambda e: self.refresh_list())

        # ================= ПРАВАЯ КОЛОНКА =================
        self._right = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        self._right.pack(side="left", fill="both", expand=True)
        self._build_editor(True)

        # ================= ЭКРАН "О ПРИЛОЖЕНИИ" =================
        # создаётся сразу, но не пакуется: появится вместо среднего
        # и правого фреймов, когда выберут пункт "О приложении"
        self._about = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        info = ctk.CTkFrame(self._about, corner_radius=10, fg_color=BG_CARD)
        info.pack(padx=40, pady=40, fill="both", expand=True)
        ctk.CTkLabel(info, text=f"{APP_NAME}", font=("Segoe UI", 32, "bold"),
                     text_color=TEXT_MAIN).pack(pady=(40, 4))
        ctk.CTkLabel(info, text=f"версия {APP_VERSION}", font=("Segoe UI", 14),
                     text_color=ACCENT).pack(pady=(0, 28))
        ctk.CTkLabel(info, text="Приложение для заметок с корзиной и поиском.",
                     font=("Segoe UI", 14), text_color=TEXT_MAIN).pack(pady=3)
        ctk.CTkLabel(info, text="Стек: Python, customtkinter, sqlite3, datetime.",
                     font=("Segoe UI", 14), text_color=TEXT_MUTED).pack(pady=3)
        ctk.CTkLabel(info, text="База данных: note.db, таблица note.",
                     font=("Segoe UI", 14), text_color=TEXT_MUTED).pack(pady=3)
        ctk.CTkLabel(info, text="Поле in_trashcan: 0 — активная заметка, 1 — корзина.",
                     font=("Segoe UI", 14), text_color=TEXT_MUTED).pack(pady=3)
        ctk.CTkLabel(info, text="Файлы проекта: ui.py, logic.py, db.py.",
                     font=("Segoe UI", 14), text_color=TEXT_MUTED).pack(pady=3)

        self.refresh_list()

    # ---------- мелкая логика ----------

    def deep_bind(self, widget, on_enter, on_leave, on_click):
        """Вешает бинды на виджет и все вложенные в него элементы,
        чтобы реакция была на всю карточку, а не только на её фон."""
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
        widget.bind("<Button-1>", on_click)
        for child in widget.winfo_children():
            self.deep_bind(child, on_enter, on_leave, on_click)

    def _hover_menu(self, menu, on):
        """Подсветка пункта меню при наведении; выбранный пункт не трогаем."""
        if menu is not self._selected_menu:
            menu.configure(fg_color=BG_CARD_HOVER if on else BG_SIDEBAR)

    def _hover_card(self, card, on):
        """Подсветка карточки при наведении; открытая карточка не трогаем."""
        if card is not self._selected_card:
            card.configure(fg_color=BG_CARD_HOVER if on else BG_CARD)

    def select_menu(self, menu):
        """Переключает раздел. Уходя с экрана "О приложении", сначала
        возвращает средний и правый фреймы, затем выполняет действие
        нажатого пункта."""
        if menu is self._selected_menu:
            return
        if self._about_visible:
            self._about_visible = False
            self._about.pack_forget()
            self._middle.pack(side="left", fill="y", before=self._right)
        self._selected_menu.configure(fg_color=BG_SIDEBAR)
        menu.configure(fg_color=BG_CARD_HOVER)
        self._selected_menu = menu
        if menu is self._m_about:
            self._about_visible = True
            self._middle.pack_forget()
            self._right.pack_forget()
            self._about.pack(side="left", fill="both", expand=True)
            return
        self._section = "trash" if menu is self._m_trash else "all"
        self.refresh_list()

    def refresh_list(self):
        """Пересобирает список карточек из базы и обновляет счётчики."""
        for card in self._cards:
            card.destroy()
        self._cards = []
        self._selected_card = None
        notes = logic.load_section(self._section, self._search.get().strip())
        self._top_card = None
        for note in notes:
            card = self.new_card(self._middle, note, before=self._top_card)
            self._cards.append(card)
            self._top_card = card
        self._update_counters()
        if self._cards:
            self.open_card(self._cards[0])
        else:
            self._build_editor(True)

    def _update_counters(self):
        """Счётчики меню из базы."""
        c = logic.counts()
        self._count_all.configure(text=str(c["all"]))
        self._count_trash.configure(text=str(c["trash"]))

    def _build_editor(self, is_add, note=None):
        """Централизованный интерфейс правой колонки: is_add = True —
        добавление (кнопка "Отменить"), False — редакция ("Удалить",
        в корзине — "Вернуть")."""
        self._is_add = is_add
        for child in self._right.winfo_children():
            child.destroy()
        self.entry_title = ctk.CTkEntry(self._right, height=56, corner_radius=10,
                                        fg_color=BG_CARD, border_width=1,
                                        border_color=BORDER,
                                        font=("Segoe UI", 20, "bold"),
                                        text_color=TEXT_MAIN,
                                        placeholder_text="Название заметки",
                                        placeholder_text_color=TEXT_MUTED)
        self.entry_title.pack(padx=16, pady=(16, 10), fill="x")
        self.text_body = ctk.CTkTextbox(self._right, font=("Segoe UI", 14),
                                        fg_color=BG_CARD, corner_radius=10,
                                        wrap="word", text_color=TEXT_MAIN)
        self.text_body.pack(padx=16, pady=(0, 10), fill="both", expand=True)
        self.lbl_meta = ctk.CTkLabel(self._right, font=("Segoe UI", 12),
                                     text_color=TEXT_MUTED,
                                     text="📅 Создано: —    🕑 Изменено: —")
        self.lbl_meta.pack(side="left", padx=(16, 0), pady=(0, 16))
        if is_add:
            btn = ctk.CTkButton(self._right, text="↩  Отменить",
                                command=self._cancel_add, height=36,
                                corner_radius=8, fg_color=BG_CARD,
                                hover_color=BG_CARD_HOVER,
                                font=("Segoe UI", 13, "bold"))
        else:
            if self._section == "trash":
                btn = ctk.CTkButton(self._right, text="♻  Вернуть",
                                    command=self._restore_current, height=36,
                                    corner_radius=8, fg_color=BG_CARD,
                                    hover_color=BG_CARD_HOVER,
                                    font=("Segoe UI", 13, "bold"))
            else:
                btn = ctk.CTkButton(self._right, text="🗑  Удалить",
                                    command=self._delete_current, height=36,
                                    corner_radius=8, fg_color=BG_CARD,
                                    hover_color=BG_CARD_HOVER,
                                    font=("Segoe UI", 13, "bold"))
        btn.pack(side="right", padx=(0, 16), pady=(0, 16))
        btn_save = ctk.CTkButton(self._right, text="💾 Сохранить",
                                 command=self._save, height=36, corner_radius=8,
                                 fg_color=ACCENT, hover_color=ACCENT_HOVER,
                                 font=("Segoe UI", 13, "bold"))
        btn_save.pack(side="right", padx=(0, 8), pady=(0, 16))
        if not is_add and note is not None:
            self.entry_title.insert(0, note["title"])
            self.text_body.insert("1.0", note["desc"])
            self.lbl_meta.configure(
                text=f"📅 Создано: {note['created']}    "
                     f"🕑 Изменено: {note['changed']}")

    def open_card(self, card):
        """Открывает заметку в правой колонке и подсвечивает её карточку."""
        note = logic.get_note(card.note_id)
        if note is None:
            return
        if self._selected_card is not None:
            self._selected_card.configure(fg_color=BG_CARD, border_color=BORDER)
        self._selected_card = card
        card.configure(fg_color=BG_CARD_HOVER, border_color=ACCENT)
        self._build_editor(False, note)

    def _cancel_add(self):
        """Отмена в режиме добавления: поля снова пустые."""
        self._build_editor(True)

    def _save(self):
        """Кнопка "Сохранить": в режиме добавления создаёт заметку,
        в режиме редакции перезаписывает текущую."""
        title = self.entry_title.get().strip() or "Заметка без названия"
        desc = self.text_body.get("1.0", "end").rstrip("\n")
        if self._is_add:
            logic.create_note(title, desc)
            self.refresh_list()
            return
        card = self._selected_card
        if card is None:
            return
        logic.save_note(card.note_id, title, desc)
        note = logic.get_note(card.note_id)
        card.title_label.configure(text=note["title"])
        card.time_label.configure(text=logic.card_time(note["created"]))
        card.desc_label.configure(text=logic.preview(desc))
        self.lbl_meta.configure(
            text=f"📅 Создано: {note['created']}    🕑 Изменено: {note['changed']}")

    def _delete_current(self):
        """Режим редакции: перенос открытой заметки в корзину."""
        card = self._selected_card
        if card is None:
            return
        logic.delete_or_cancel(True, card.note_id)
        self.refresh_list()

    def _restore_current(self):
        """Корзина: возвращает открытую заметку в активные."""
        card = self._selected_card
        if card is None:
            return
        logic.restore_note(card.note_id)
        self.refresh_list()

    def new_note(self):
        """"Новая заметка": открывает интерфейс добавления с пустыми полями."""
        self._build_editor(True)

    def new_card(self, parent, note, before=None):
        """Создаёт одну карточку: заголовок, время, описание; возвращает фрейм."""
        card = ctk.CTkFrame(parent, height=66, corner_radius=10, fg_color=BG_CARD,
                            border_width=1, border_color=BORDER)
        card.pack(padx=14, pady=(0, 10), fill="x", before=before)
        card.pack_propagate(False)
        card.note_id = note["id"]
        card.title_label = ctk.CTkLabel(card, text=note["title"],
                                        font=("Segoe UI Semibold", 14),
                                        text_color=TEXT_MAIN, wraplength=230,
                                        justify="left", anchor="w")
        card.title_label.pack(anchor="w", padx=14, pady=(10, 2))
        card.time_label = ctk.CTkLabel(card, text=logic.card_time(note["created"]),
                                       font=("Segoe UI", 11),
                                       text_color=TEXT_MUTED)
        card.time_label.place(relx=1.0, x=-14, y=10, anchor="ne")
        card.desc_label = ctk.CTkLabel(card, text=logic.preview(note["desc"]),
                                       font=("Segoe UI", 12),
                                       text_color=TEXT_MUTED,
                                       wraplength=280, justify="left",
                                       anchor="w")
        card.desc_label.pack(anchor="w")
        self.deep_bind(card, lambda e: self._hover_card(card, True),
                       lambda e: self._hover_card(card, False),
                       lambda e: self.open_card(card))
        return card


if __name__ == "__main__":
    app = FlowNote()
    app.mainloop()
