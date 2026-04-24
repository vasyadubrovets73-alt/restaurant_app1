import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import models

class RestaurantApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ресторан - Меню и бронирование")
        self.root.geometry("900x650")
        self.root.configure(bg='#1a1a2e')
        self.current_user = None
        self.show_login()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_login(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='#1a1a2e')
        frame.pack(expand=True)
        
        tk.Label(frame, text="РЕСТОРАН", font=('Arial', 24, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=30)
        
        tk.Label(frame, text="Логин", fg='white', bg='#1a1a2e').pack()
        self.login_entry = tk.Entry(frame, width=30, bg='#2a2a2a', fg='white')
        self.login_entry.pack(pady=5)
        
        tk.Label(frame, text="Пароль", fg='white', bg='#1a1a2e').pack()
        self.password_entry = tk.Entry(frame, width=30, show="*", bg='#2a2a2a', fg='white')
        self.password_entry.pack(pady=5)
        
        tk.Button(frame, text="Войти", bg='#e94560', fg='white', width=20,
                 command=self.do_login).pack(pady=10)
        tk.Button(frame, text="Регистрация", bg='#533483', fg='white', width=20,
                 command=self.show_register).pack(pady=5)
    
    def do_login(self):
        user = models.User.login(self.login_entry.get(), self.password_entry.get())
        if user:
            self.current_user = user
            self.show_main_menu()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")
    
    def show_register(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg='#1a1a2e')
        frame.pack(expand=True, padx=30, pady=30)
        
        tk.Label(frame, text="РЕГИСТРАЦИЯ", font=('Arial', 18, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=20)
        
        fields = [
            ("Логин:", "username"),
            ("Пароль:", "password"),
            ("Повтор пароля:", "password2"),
            ("Email:", "email"),
            ("Телефон:", "phone")
        ]
        
        self.entries = {}
        for label, key in fields:
            tk.Label(frame, text=label, fg='white', bg='#1a1a2e').pack(anchor='w', pady=(10,0))
            entry = tk.Entry(frame, width=40, bg='#2a2a2a', fg='white')
            if "пароль" in label.lower():
                entry.config(show="*")
            entry.pack()
            self.entries[key] = entry
        
        def do_register():
            if self.entries['password'].get() != self.entries['password2'].get():
                messagebox.showerror("Ошибка", "Пароли не совпадают")
                return
            if models.User.register(
                self.entries['username'].get(),
                self.entries['password'].get(),
                self.entries['email'].get(),
                self.entries['phone'].get()
            ):
                messagebox.showinfo("Успех", "Регистрация прошла успешно")
                self.show_login()
            else:
                messagebox.showerror("Ошибка", "Пользователь уже существует")
        
        tk.Button(frame, text="Зарегистрироваться", bg='#e94560', fg='white',
                 width=25, command=do_register).pack(pady=20)
        tk.Button(frame, text="Назад", bg='#533483', fg='white',
                 width=25, command=self.show_login).pack()
    
    def show_main_menu(self):
        self.clear_window()
        
        # Верхняя панель
        header = tk.Frame(self.root, bg='#16213e', height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="РЕСТОРАН", font=('Arial', 16, 'bold'),
                fg='#e94560', bg='#16213e').pack(side='left', padx=20)
        
        tk.Label(header, text=f"Пользователь: {self.current_user['username']}",
                fg='white', bg='#16213e').pack(side='right', padx=20)
        
        self.cart_btn = tk.Button(header, text="КОРЗИНА (0)", bg='#e94560', fg='white',
                                   command=self.show_cart)
        self.cart_btn.pack(side='right', padx=10)
        
        tk.Button(header, text="ВЫХОД", bg='#533483', fg='white',
                 command=self.show_login).pack(side='right', padx=10)
        
        # Основная область
        main = tk.Frame(self.root, bg='#1a1a2e')
        main.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Категории
        categories = models.Category.get_all()
        cat_frame = tk.Frame(main, bg='#1a1a2e')
        cat_frame.pack(fill='x', pady=10)
        
        for cat_id, cat_name in categories:
            btn = tk.Button(cat_frame, text=cat_name, bg='#533483', fg='white',
                           padx=15, pady=5, command=lambda cid=cat_id: self.load_dishes(cid))
            btn.pack(side='left', padx=5)
        
        # Область блюд
        self.dishes_frame = tk.Frame(main, bg='#1a1a2e')
        self.dishes_frame.pack(fill='both', expand=True, pady=10)
        
        # Кнопка бронирования
        tk.Button(main, text="ЗАБРОНИРОВАТЬ СТОЛИК", bg='#e94560', fg='white',
                 font=('Arial', 12, 'bold'), command=self.show_booking).pack(pady=10)
        
        # Кнопка личного кабинета
        tk.Button(main, text="ЛИЧНЫЙ КАБИНЕТ", bg='#533483', fg='white',
                 font=('Arial', 10), command=self.show_profile).pack(pady=5)
        
        if categories:
            self.load_dishes(categories[0][0])
        self.update_cart_count()
    
    def load_dishes(self, category_id):
        for widget in self.dishes_frame.winfo_children():
            widget.destroy()
        
        dishes = models.Dish.get_by_category(category_id)
        for dish_id, name, price in dishes:
            card = tk.Frame(self.dishes_frame, bg='#16213e', relief='ridge', bd=1)
            card.pack(fill='x', pady=5, padx=10)
            
            tk.Label(card, text=name, font=('Arial', 12, 'bold'),
                    fg='#e94560', bg='#16213e').pack(side='left', padx=15, pady=10)
            tk.Label(card, text=f"{price} ₽", font=('Arial', 12),
                    fg='white', bg='#16213e').pack(side='left', padx=15)
            
            def add_callback(did=dish_id, dname=name):
                models.Cart.add(self.current_user['id'], did)
                self.update_cart_count()
                messagebox.showinfo("Добавлено", f"{dname} добавлен в корзину")
            
            tk.Button(card, text="+", bg='#e94560', fg='white', width=3,
                     command=add_callback).pack(side='right', padx=15)
    
    def update_cart_count(self):
        items = models.Cart.get_items(self.current_user['id'])
        count = sum(item[3] for item in items)
        self.cart_btn.config(text=f"КОРЗИНА ({count})")
    
    def show_cart(self):
        items = models.Cart.get_items(self.current_user['id'])
        if not items:
            messagebox.showinfo("Корзина", "Корзина пуста")
            return
        
        cart_window = tk.Toplevel(self.root)
        cart_window.title("Корзина")
        cart_window.geometry("600x450")
        cart_window.configure(bg='#1a1a2e')
        
        tk.Label(cart_window, text="КОРЗИНА", font=('Arial', 20, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=15)
        
        frame = tk.Frame(cart_window, bg='#1a1a2e')
        frame.pack(fill='both', expand=True, padx=20)
        
        total = 0
        for cart_id, name, price, qty in items:
            total += price * qty
            row = tk.Frame(frame, bg='#16213e')
            row.pack(fill='x', pady=5)
            
            tk.Label(row, text=name, fg='white', bg='#16213e', width=25, anchor='w').pack(side='left', padx=10)
            tk.Label(row, text=f"{price} ₽", fg='white', bg='#16213e').pack(side='left', padx=10)
            tk.Label(row, text=f"x{qty}", fg='white', bg='#16213e').pack(side='left', padx=10)
            tk.Label(row, text=f"{price * qty} ₽", fg='#e94560', bg='#16213e').pack(side='left', padx=10)
            
            def remove_callback(cid=cart_id):
                models.Cart.remove(cid)
                cart_window.destroy()
                self.show_cart()
                self.update_cart_count()
            
            tk.Button(row, text="Удалить", bg='#dc3545', fg='white', command=remove_callback).pack(side='right', padx=10)
        
        tk.Label(frame, text=f"ИТОГО: {total} ₽", font=('Arial', 14, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=15)
        
        def checkout():
            models.Cart.clear(self.current_user['id'])
            messagebox.showinfo("Заказ", f"Заказ оформлен на сумму {total} ₽")
            cart_window.destroy()
            self.update_cart_count()
        
        tk.Button(frame, text="ОФОРМИТЬ ЗАКАЗ", bg='#28a745', fg='white',
                 command=checkout).pack(pady=10)
    
    def show_booking(self):
        booking_window = tk.Toplevel(self.root)
        booking_window.title("Бронирование столика")
        booking_window.geometry("500x550")
        booking_window.configure(bg='#1a1a2e')
        
        tk.Label(booking_window, text="БРОНИРОВАНИЕ СТОЛИКА", font=('Arial', 16, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=20)
        
        frame = tk.Frame(booking_window, bg='#1a1a2e')
        frame.pack(pady=10)
        
        fields = [
            ("Ваше имя:", "entry_name"),
            ("Телефон:", "entry_phone"),
            ("Дата (ГГГГ-ММ-ДД):", "entry_date"),
            ("Время (ЧЧ:ММ):", "entry_time"),
            ("Количество гостей:", "entry_guests")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(frame, text=label, fg='white', bg='#1a1a2e').grid(row=i, column=0, padx=10, pady=8, sticky='e')
            entry = tk.Entry(frame, width=25, bg='#2a2a2a', fg='white')
            entry.grid(row=i, column=1, padx=10, pady=8)
            entries[key] = entry
        
        entries['entry_date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        entries['entry_time'].insert(0, "19:00")
        entries['entry_guests'].insert(0, "2")
        
        def save_booking():
            name = entries['entry_name'].get().strip()
            phone = entries['entry_phone'].get().strip()
            date = entries['entry_date'].get().strip()
            time = entries['entry_time'].get().strip()
            guests = entries['entry_guests'].get().strip()
            
            if not all([name, phone, date, time, guests]):
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            models.Booking.create(self.current_user['id'], name, phone, date, time, int(guests))
            messagebox.showinfo("Успех", "Столик забронирован!")
            booking_window.destroy()
        
        tk.Button(booking_window, text="ЗАБРОНИРОВАТЬ", bg='#e94560', fg='white',
                 font=('Arial', 12), command=save_booking).pack(pady=30)
    
    def show_profile(self):
        bookings = models.Booking.get_by_user(self.current_user['id'])
        
        profile_window = tk.Toplevel(self.root)
        profile_window.title("Личный кабинет")
        profile_window.geometry("600x400")
        profile_window.configure(bg='#1a1a2e')
        
        tk.Label(profile_window, text="ЛИЧНЫЙ КАБИНЕТ", font=('Arial', 18, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=20)
        
        info = tk.Frame(profile_window, bg='#16213e')
        info.pack(fill='x', padx=20, pady=10)
        
        tk.Label(info, text=f"Имя: {self.current_user['username']}", fg='white', bg='#16213e').pack(anchor='w', padx=10, pady=5)
        tk.Label(info, text=f"Email: {self.current_user['email']}", fg='white', bg='#16213e').pack(anchor='w', padx=10, pady=5)
        tk.Label(info, text=f"Телефон: {self.current_user['phone'] or 'Не указан'}", fg='white', bg='#16213e').pack(anchor='w', padx=10, pady=5)
        
        tk.Label(profile_window, text="МОИ БРОНИ:", font=('Arial', 14, 'bold'),
                fg='#e94560', bg='#1a1a2e').pack(pady=10)
        
        for booking in bookings:
            frame = tk.Frame(profile_window, bg='#16213e')
            frame.pack(fill='x', padx=20, pady=5)
            tk.Label(frame, text=f"{booking[2]} {booking[3]} - {booking[4]} чел.", fg='white', bg='#16213e').pack(side='left', padx=10)
            tk.Label(frame, text=f"Забронировано: {booking[5]}", fg='#aaa', bg='#16213e').pack(side='right', padx=10)