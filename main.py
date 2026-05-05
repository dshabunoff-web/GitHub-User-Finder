import tkinter as tk
from tkinter import messagebox, ttk
import requests
import json
import os

# Конфигурация
FAVORITES_FILE = "favorites.json"
GITHUB_API_URL = "https://api.github.com/users/"

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("600x500")

        # Загрузка избранных пользователей
        self.favorites = self.load_favorites()

        self.setup_ui()

    def setup_ui(self):
        # Поле ввода
        tk.Label(self.root, text="Введите имя пользователя GitHub:").pack(pady=5)
        self.search_entry = tk.Entry(self.root, width=50)
        self.search_entry.pack(pady=5)

        # Кнопка поиска
        search_btn = tk.Button(self.root, text="Найти", command=self.search_user)
        search_btn.pack(pady=5)

        # Список результатов
        tk.Label(self.root, text="Результаты поиска:").pack(pady=(10, 5))
        self.results_listbox = tk.Listbox(self.root, height=10, width=70)
        self.results_listbox.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

        # Кнопки управления избранным
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        add_fave_btn = tk.Button(btn_frame, text="Добавить в избранное", command=self.add_to_favorites)
        add_fave_btn.pack(side=tk.LEFT, padx=5)

        show_fave_btn = tk.Button(btn_frame, text="Показать избранное", command=self.show_favorites)
        show_fave_btn.pack(side=tk.LEFT, padx=5)

        # Область отображения информации о пользователе
        self.info_label = tk.Label(self.root, text="", justify=tk.LEFT)
        self.info_label.pack(pady=10)

    def search_user(self):
        username = self.search_entry.get().strip()
        if not username:
            messagebox.showerror("Ошибка", "Поле поиска не должно быть пустым!")
            return

        try:
            response = requests.get(f"{GITHUB_API_URL}{username}")
            if response.status_code == 200:
                user_data = response.json()
                self.display_user_info(user_data)
                self.results_listbox.delete(0, tk.END)
                self.results_listbox.insert(tk.END, f"{user_data['login']} - {user_data.get('name', 'No name')}")
            else:
                messagebox.showerror("Ошибка", f"Пользователь не найден (код: {response.status_code})")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {e}")

    def display_user_info(self, user_data):
        info_text = f"""
Имя: {user_data.get('name', 'Не указано')}
Логин: {user_data['login']}
Местоположение: {user_data.get('location', 'Не указано')}
Публичных репозиториев: {user_data.get('public_repos', 0)}
Подписчики: {user_data.get('followers', 0)}
Ссылка: {user_data['html_url']}
        """
        self.info_label.config(text=info_text)

    def add_to_favorites(self):
        selection = self.results_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите пользователя из списка!")
            return

        user_info = self.results_listbox.get(selection[0])
        if user_info not in self.favorites:
            self.favorites.append(user_info)
            self.save_favorites()
            messagebox.showinfo("Успех", "Пользователь добавлен в избранное!")
        else:
            messagebox.showinfo("Информация", "Этот пользователь уже в избранном!")

    def show_favorites(self):
        self.results_listbox.delete(0, tk.END)
        for user in self.favorites:
            self.results_listbox.insert(tk.END, user)
        self.info_label.config(text="Отображены избранные пользователи")

    def load_favorites(self):
        if os.path.exists(FAVORITES_FILE):
            try:
                with open(FAVORITES_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
            return []

    def save_favorites(self):
        with open(FAVORITES_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()