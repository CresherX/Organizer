from datetime import datetime
import db

APP_NAME = "Organizer"
APP_VERSION = "0.1"


def stamp():
    """Текущее время в формате карточек: '12.05.2025, 14:32'."""
    return datetime.now().strftime("%d.%m.%Y, %H:%M")


def preview(desc):
    """Короткое превью для карточки: первая строка до 40 символов."""
    first = (desc or "").split("\n")[0]
    return (first[:40] + "...") if len(first) > 40 else (first or "Пустая заметка")


def card_time(created_at):
    """Время для карточки: из '12.05.2025, 14:32' берётся '14:32'."""
    return (created_at or "").split(", ")[-1]


def _row_to_note(row):
    return {"id": row[0], "title": row[1], "desc": row[2],
            "created": row[3], "changed": row[4], "trash": row[5]}


def load_section(section, query=""):
    """Заметки раздела: 'all' -> in_trashcan = 0, 'trash' -> in_trashcan = 1.
    query — необязательный поиск через LIKE по заголовку и тексту."""
    in_trashcan = 1 if section == "trash" else 0
    return [_row_to_note(r) for r in db.get_notes(in_trashcan, query)]


def get_note(note_id):
    row = db.get_note(note_id)
    return _row_to_note(row) if row else None


def create_note(title, desc):
    """Создаёт заметку и возвращает её id."""
    now = stamp()
    return db.add_note(title, desc, now, now)


def save_note(note_id, title, desc):
    """Сохраняет изменения заметки и обновляет время изменения."""
    db.update_note(note_id, title, desc, stamp())


def delete_or_cancel(is_edit, note_id=None):
    """Одна функция на два случая:
    is_edit = True  (редакция)  -> перенос записи в корзину (in_trashcan = 1);
    is_edit = False (добавление) -> базу не трогаем, поля чистит интерфейс."""
    if is_edit and note_id is not None:
        db.set_trashcan(note_id, 1)
        return True
    return False


def restore_note(note_id):
    """Возвращает заметку из корзины в активные."""
    db.set_trashcan(note_id, 0)


def counts():
    """Счётчики для меню: активные и лежащие в корзине."""
    return {"all": db.count_notes(0), "trash": db.count_notes(1)}


def seed_if_empty():
    """Демо-заметки только для пустой базы: после первого запуска
    note.db живёт своей жизнью."""
    db.init_db()
    if db.count_notes(0) == 0 and db.count_notes(1) == 0:
        demo = [
            ("Добро пожаловать!",
             "Это пример заметки. Здесь вы можете писать что угодно, форматировать текст, добавлять ссылки и изображения.\n\nПриятного использования! 🙂",
             "12.05.2025, 14:32", "12.05.2025, 14:32"),
            ("Планы на неделю",
             "1. Закончить проект\n2. Заняться спортом\n3. Прочитать главу книги",
             "11.05.2025, 09:15", "11.05.2025, 18:40"),
            ("Идеи для приложения",
             "- Улучшить UI\n- Добавить экспорт в PDF\n- Тёмная и светлая темы",
             "12.05.2025, 10:02", "12.05.2025, 10:02"),
            ("Цитата дня",
             "«Лучшие идеи приходят во время прогулки»",
             "11.05.2025, 20:11", "11.05.2025, 20:11"),
            ("Старая заметка",
             "Эта заметка лежит в корзине",
             "10.05.2025, 08:00", "10.05.2025, 08:00"),
        ]
        for i, (title, desc, created, changed) in enumerate(demo):
            db.add_note(title, desc, created, changed,
                        in_trashcan=1 if i == 4 else 0)
