import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime
from PIL import Image, ImageTk
import io
import threading

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        self.search_var = tk.StringVar()
        self.favorites_file = "favorites.json"
        self.favorites = self.load_favorites()
        self.current_results = []
        
        self.create_widgets()
        self.update_favorites_list()
        
    def create_widgets(self):
        search_frame = tk.Frame(self.root, bg='#f0f0f0')
        search_frame.pack(pady=10, padx=10, fill='x')
        
        tk.Label(search_frame, text="Поиск пользователя GitHub:", 
                bg='#f0f0f0', font=('Arial', 12)).pack(side='left', padx=5)
        
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                     width=40, font=('Arial', 11))
        self.search_entry.pack(side='left', padx=5)
        self.search_entry.bind('<Return>', lambda e: self.search_user())
        
        self.search_btn = tk.Button(search_frame, text="Поиск", 
                                    command=self.search_user,
                                    bg='#2ecc71', fg='white',
                                    font=('Arial', 10, 'bold'))
        self.search_btn.pack(side='left', padx=5)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.results_frame = tk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="Результаты поиска")
        
        self.favorites_frame = tk.Frame(self.notebook)
        self.notebook.add(self.favorites_frame, text="Избранное")
        
        self.create_results_list()
        self.create_favorites_list()
        
    def create_results_list(self):
        list_frame = tk.Frame(self.results_frame)
        list_frame.pack(expand=True, fill='both', padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.results_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set,
                                          font=('Arial', 10), height=15)
        self.results_listbox.pack(side='left', expand=True, fill='both')
        scrollbar.config(command=self.results_listbox.yview)
        
        self.results_listbox.bind('<Double-Button-1>', self.show_user_details)
        
        btn_frame = tk.Frame(self.results_frame)
        btn_frame.pack(pady=10)
        
        self.details_btn = tk.Button(btn_frame, text="Показать детали", 
                                     command=lambda: self.show_user_details(),
                                     bg='#3498db', fg='white', padx=20)
        self.details_btn.pack(side='left', padx=5)
        
        self.add_fav_btn = tk.Button(btn_frame, text="В избранное",
                                     command=self.add_to_favorites,
                                     bg='#e67e22', fg='white', padx=20)
        self.add_fav_btn.pack(side='left', padx=5)
        
    def create_favorites_list(self):
        list_frame = tk.Frame(self.favorites_frame)
        list_frame.pack(expand=True, fill='both', padx=10, pady=10)
        
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.favorites_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set,
                                            font=('Arial', 10), height=15)
        self.favorites_listbox.pack(side='left', expand=True, fill='both')
        scrollbar.config(command=self.favorites_listbox.yview)
        
        self.favorites_listbox.bind('<Double-Button-1>', self.show_favorite_details)
        
        btn_frame = tk.Frame(self.favorites_frame)
        btn_frame.pack(pady=10)
        
        self.fav_details_btn = tk.Button(btn_frame, text="Показать детали",
                                         command=lambda: self.show_favorite_details(),
                                         bg='#3498db', fg='white', padx=20)
        self.fav_details_btn.pack(side='left', padx=5)
        
        self.remove_fav_btn = tk.Button(btn_frame, text="Удалить из избранного",
                                        command=self.remove_from_favorites,
                                        bg='#e74c3c', fg='white', padx=20)
        self.remove_fav_btn.pack(side='left', padx=5)
        
    def search_user(self):
        """Поиск пользователей GitHub"""
        username = self.search_var.get().strip()
        
        if not username:
            messagebox.showwarning("Предупреждение", "Поле поиска не может быть пустым!")
            return
        
        self.search_btn.config(state='disabled', text='Поиск...')
        
        thread = threading.Thread(target=self.perform_search, args=(username,))
        thread.daemon = True
        thread.start()
    
    def perform_search(self, username):
        """Выполнение API запроса"""
        try:
            url = f"https://api.github.com/search/users?q={username}&per_page=20"
            headers = {'Accept': 'application/vnd.github.v3+json'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.current_results = data.get('items', [])
                
                self.root.after(0, self.update_results_list)
            else:
                self.root.after(0, lambda: messagebox.showerror(
                    "Ошибка", f"Ошибка API: {response.status_code}"))
                
        except requests.exceptions.Timeout:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", "Превышено время ожидания!"))
        except requests.exceptions.ConnectionError:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", "Ошибка подключения!"))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.search_btn.config(state='normal', text='Поиск'))
    
    def update_results_list(self):
        """Обновление списка результатов"""
        self.results_listbox.delete(0, tk.END)
        
        if not self.current_results:
            self.results_listbox.insert(tk.END, "Пользователи не найдены")
            return
        
        for user in self.current_results:
            display_text = f"{user['login']} - {user.get('type', 'User')}"
            if user.get('score'):
                display_text += f" (Score: {user['score']:.1f})"
            self.results_listbox.insert(tk.END, display_text)
    
    def show_user_details(self, event=None):
        """Показать детали выбранного пользователя"""
        selection = self.results_listbox.curselection()
        if not selection:
            messagebox.showinfo("Информация", "Выберите пользователя из списка")
            return
        
        index = selection[0]
        if index >= len(self.current_results):
            return
        
        user = self.current_results[index]
        self.show_details_window(user['login'], user)
    
    def show_favorite_details(self, event=None):
        """Показать детали избранного пользователя"""
        selection = self.favorites_listbox.curselection()
        if not selection:
            messagebox.showinfo("Информация", "Выберите пользователя из списка")
            return
        
        index = selection[0]
        if index >= len(self.favorites):
            return
        
        favorite = self.favorites[index]
        self.show_details_window(favorite['login'], favorite)
    
    def show_details_window(self, username, user_data=None):
        """Окно с детальной информацией о пользователе"""
        details_window = tk.Toplevel(self.root)
        details_window.title(f"Детали пользователя: {username}")
        details_window.geometry("500x600")
        details_window.configure(bg='#f0f0f0')
        
        if not user_data or 'name' not in user_data:
            self.load_user_details(details_window, username)
        else:
            self.display_user_details(details_window, user_data)
    
    def load_user_details(self, window, username):
        """Загрузка деталей пользователя из API"""
        loading_label = tk.Label(window, text="Загрузка данных...", 
                                 font=('Arial', 12), bg='#f0f0f0')
        loading_label.pack(expand=True)
        
        def fetch_details():
            try:
                url = f"https://api.github.com/users/{username}"
                response = requests.get(url, timeout=10)
                
                if response.status_code == 200:
                    user_data = response.json()
                    window.after(0, lambda: self.display_user_details(window, user_data))
                else:
                    window.after(0, lambda: messagebox.showerror(
                        "Ошибка", f"Не удалось загрузить данные: {response.status_code}"))
                    window.after(0, window.destroy)
                    
            except Exception as e:
                window.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
                window.after(0, window.destroy)
            finally:
                window.after(0, loading_label.destroy)
        
        thread = threading.Thread(target=fetch_details)
        thread.daemon = True
        thread.start()
    
    def display_user_details(self, window, user_data):
        """Отображение детальной информации"""
        for widget in window.winfo_children():
            widget.destroy()
        
        main_frame = tk.Frame(window, bg='#f0f0f0')
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        info_text = f"""
        Логин: {user_data.get('login', 'N/A')}
        Имя: {user_data.get('name', 'N/A')}
        Компания: {user_data.get('company', 'N/A')}
        Локация: {user_data.get('location', 'N/A')}
        Email: {user_data.get('email', 'N/A')}
        Био: {user_data.get('bio', 'N/A')}
        
        Репозитории: {user_data.get('public_repos', 0)}
        Подписчики: {user_data.get('followers', 0)}
        Подписки: {user_data.get('following', 0)}
        
        Аккаунт создан: {user_data.get('created_at', 'N/A')[:10]}
        Последнее обновление: {user_data.get('updated_at', 'N/A')[:10]}
        """
        
        text_widget = tk.Text(main_frame, wrap='word', font=('Arial', 10), 
                              bg='white', padx=10, pady=10)
        text_widget.insert('1.0', info_text)
        text_widget.config(state='disabled')
        text_widget.pack(expand=True, fill='both')
        
        if user_data.get('html_url'):
            url_frame = tk.Frame(main_frame, bg='#f0f0f0')
            url_frame.pack(pady=10)
            
            tk.Label(url_frame, text="Профиль:", bg='#f0f0f0', 
                    font=('Arial', 10, 'bold')).pack(side='left')
            
            link_label = tk.Label(url_frame, text=user_data['html_url'], 
                                  fg='blue', cursor='hand2', bg='#f0f0f0')
            link_label.pack(side='left', padx=5)
            link_label.bind('<Button-1>', lambda e: self.open_url(user_data['html_url']))
        
        close_btn = tk.Button(main_frame, text="Закрыть", command=window.destroy,
                             bg='#95a5a6', fg='white', padx=20, pady=5)
        close_btn.pack(pady=10)
    
    def open_url(self, url):
        """Открыть URL в браузере"""
        import webbrowser
        webbrowser.open(url)
    
    def add_to_favorites(self):
        """Добавление пользователя в избранное"""
        selection = self.results_listbox.curselection()
        if not selection:
            messagebox.showinfo("Информация", "Выберите пользователя из списка")
            return
        
        index = selection[0]
        if index >= len(self.current_results):
            return
        
        user = self.current_results[index]
        
        for fav in self.favorites:
            if fav['login'] == user['login']:
                messagebox.showinfo("Информация", "Пользователь уже в избранном!")
                return
        
        favorite_user = {
            'login': user['login'],
            'avatar_url': user.get('avatar_url', ''),
            'type': user.get('type', 'User'),
            'added_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.favorites.append(favorite_user)
        self.save_favorites()
        self.update_favorites_list()
        messagebox.showinfo("Успех", f"Пользователь {user['login']} добавлен в избранное!")
    
    def remove_from_favorites(self):
        """Удаление пользователя из избранного"""
        selection = self.favorites_listbox.curselection()
        if not selection:
            messagebox.showinfo("Информация", "Выберите пользователя из списка")
            return
        
        index = selection[0]
        if index >= len(self.favorites):
            return
        
        removed_user = self.favorites.pop(index)
        self.save_favorites()
        self.update_favorites_list()
        messagebox.showinfo("Успех", f"Пользователь {removed_user['login']} удален из избранного!")
    
    def update_favorites_list(self):
        """Обновление списка избранного"""
        self.favorites_listbox.delete(0, tk.END)
        
        if not self.favorites:
            self.favorites_listbox.insert(tk.END, "Нет избранных пользователей")
            return
        
        for fav in self.favorites:
            display_text = f"{fav['login']} - {fav.get('type', 'User')}"
            if 'added_at' in fav:
                display_text += f" (добавлен: {fav['added_at']})"
            self.favorites_listbox.insert(tk.END, display_text)
    
    def load_favorites(self):
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_favorites(self):
        try:
            with open(self.favorites_file, 'w', encoding='utf-8') as f:
                json.dump(self.favorites, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить избранное: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()
    