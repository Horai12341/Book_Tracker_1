import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "books.json"

class BookTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker | Трекер прочитанных книг")
        self.root.geometry("850x620")
        self.root.resizable(False, False)
        
        self.books = []
        self.load_books()
        self.create_widgets()
        self.update_table()

    def create_widgets(self):
        # --- Панель добавления ---
        add_frame = ttk.LabelFrame(self.root, text="➕ Добавить книгу", padding=10)
        add_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(add_frame, text="Название:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.title_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.title_var, width=35).grid(row=0, column=1, sticky="w", padx=5)

        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.author_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.author_var, width=35).grid(row=1, column=1, sticky="w", padx=5)

        ttk.Label(add_frame, text="Жанр:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.genre_var = tk.StringVar()
        genres = ["Фантастика", "Детектив", "Роман", "Научпоп", "Классика", "Поэзия", "Другое"]
        ttk.Combobox(add_frame, textvariable=self.genre_var, values=genres, width=33, state="readonly").grid(row=2, column=1, sticky="w", padx=5)

        ttk.Label(add_frame, text="Кол-во страниц:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.pages_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.pages_var, width=35).grid(row=3, column=1, sticky="w", padx=5)

        ttk.Button(add_frame, text="Добавить книгу", command=self.add_book).grid(row=4, column=0, columnspan=2, padx=5, pady=10, sticky="ew")

        # --- Панель фильтрации ---
        filter_frame = ttk.LabelFrame(self.root, text="🔍 Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, sticky="w", padx=5)
        self.filter_genre_var = tk.StringVar(value="Все")
        ttk.Combobox(filter_frame, textvariable=self.filter_genre_var, values=["Все"] + genres, width=15, state="readonly").grid(row=0, column=1, sticky="w", padx=5)

        ttk.Label(filter_frame, text="Страниц > :").grid(row=0, column=2, sticky="w", padx=5)
        self.min_pages_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.min_pages_var, width=8).grid(row=0, column=3, sticky="w", padx=5)

        ttk.Button(filter_frame, text="Применить", command=self.apply_filter).grid(row=0, column=4, padx=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filter).grid(row=0, column=5, padx=5)

        self.info_label = ttk.Label(filter_frame, text="Всего книг: 0 | Всего страниц: 0", font=("Segoe UI", 11, "bold"))
        self.info_label.grid(row=1, column=0, columnspan=6, pady=8, sticky="w")

        # --- Таблица ---
        table_frame = ttk.LabelFrame(self.root, text="📚 Список книг", padding=10)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        cols = ("id", "title", "author", "genre", "pages")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Название")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страниц")
        
        self.tree.column("id", width=45, anchor="center")
        self.tree.column("title", width=220)
        self.tree.column("author", width=180)
        self.tree.column("genre", width=130, anchor="center")
        self.tree.column("pages", width=85, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- Кнопки управления ---
        btn_frame = ttk.Frame(self.root, padding=10)
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="💾 Сохранить в JSON", command=self.save_to_json).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📥 Загрузить из JSON", command=self.load_from_file).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🗑 Удалить выбранную", command=self.delete_selected).pack(side="right", padx=5)

    # ---------------- ЛОГИКА ----------------
    def validate_input(self, title, author, genre, pages_str):
        if not title.strip() or not author.strip() or not genre:
            messagebox.showwarning("Ошибка ввода", "Все поля должны быть заполнены.")
            return False, 0

        try:
            pages = int(pages_str.strip())
            if pages <= 0:
                messagebox.showerror("Ошибка ввода", "Количество страниц должно быть больше нуля.")
                return False, 0
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Количество страниц должно быть целым числом.")
            return False, 0

        return True, pages

    def add_book(self):
        title = self.title_var.get().strip()
        author = self.author_var.get().strip()
        genre = self.genre_var.get().strip()
        pages_str = self.pages_var.get().strip()

        if not pages_str:
            messagebox.showwarning("Внимание", "Укажите количество страниц.")
            return

        valid, pages = self.validate_input(title, author, genre, pages_str)
        if not valid:
            return

        new_book = {
            "id": len(self.books) + 1,
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }
        self.books.append(new_book)
        self.update_table()
        self.save_to_json()
        self.clear_inputs()
        messagebox.showinfo("Успех", f"Книга «{title}» успешно добавлена!")

    def clear_inputs(self):
        self.title_var.set("")
        self.author_var.set("")
        self.genre_var.set("")
        self.pages_var.set("")

    def update_table(self, data=None):
        for i in self.tree.get_children():
            self.tree.delete(i)
        display_data = data if data is not None else self.books
        for book in display_data:
            self.tree.insert("", "end", values=(book["id"], book["title"], book["author"], book["genre"], book["pages"]))
        self.update_info(display_data)

    def apply_filter(self):
        genre = self.filter_genre_var.get()
        min_pages_str = self.min_pages_var.get().strip()

        filtered = self.books[:]
        if genre != "Все":
            filtered = [b for b in filtered if b["genre"] == genre]

        if min_pages_str:
            try:
                min_pages = int(min_pages_str)
                filtered = [b for b in filtered if b["pages"] > min_pages]
            except ValueError:
                messagebox.showerror("Ошибка фильтра", "Минимальное количество страниц должно быть числом.")
                return

        self.update_table(filtered)

    def reset_filter(self):
        self.filter_genre_var.set("Все")
        self.min_pages_var.set("")
        self.update_table()

    def update_info(self, data):
        count = len(data)
        total_pages = sum(b["pages"] for b in data)
        self.info_label.config(text=f"Всего книг: {count} | Всего страниц: {total_pages:,}")

    def save_to_json(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_books(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        self.books = json.loads(content)
                    else:
                        self.books = []
            except Exception:
                self.books = []

    def load_from_file(self):
        self.load_books()
        self.reset_filter()
        messagebox.showinfo("Загрузка", "Данные успешно загружены из JSON.")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу для удаления.")
            return
        item = self.tree.item(selected[0])
        book_id = item["values"][0]
        self.books = [b for b in self.books if b["id"] != book_id]
        # Перенумерация ID
        for i, b in enumerate(self.books, 1):
            b["id"] = i
        self.update_table()
        self.save_to_json()

if __name__ == "__main__":
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()