import database
import auth

class User:
    @staticmethod
    def register(username, password, email, phone):
        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            hashed = auth.hash_password(password)
            cursor.execute("INSERT INTO users (username, password, email, phone) VALUES (?, ?, ?, ?)",
                          (username, hashed, email, phone))
            conn.commit()
            return True
        except:
            return False
        finally:
            conn.close()
    
    @staticmethod
    def login(username, password):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password, email, phone FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()
        if user and auth.verify_password(password, user[2]):
            return {'id': user[0], 'username': user[1], 'email': user[3], 'phone': user[4]}
        return None

class Category:
    @staticmethod
    def get_all():
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM categories")
        categories = cursor.fetchall()
        conn.close()
        return categories

class Dish:
    @staticmethod
    def get_by_category(category_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, price FROM dishes WHERE category_id=?", (category_id,))
        dishes = cursor.fetchall()
        conn.close()
        return dishes

class Cart:
    @staticmethod
    def add(user_id, dish_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, quantity FROM cart WHERE user_id=? AND dish_id=?", (user_id, dish_id))
        existing = cursor.fetchone()
        if existing:
            cursor.execute("UPDATE cart SET quantity = quantity + 1 WHERE id=?", (existing[0],))
        else:
            cursor.execute("INSERT INTO cart (user_id, dish_id, quantity) VALUES (?, ?, 1)", (user_id, dish_id))
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_items(user_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.id, d.name, d.price, c.quantity 
            FROM cart c
            JOIN dishes d ON c.dish_id = d.id
            WHERE c.user_id = ?
        ''', (user_id,))
        items = cursor.fetchall()
        conn.close()
        return items
    
    @staticmethod
    def remove(cart_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cart WHERE id=?", (cart_id,))
        conn.commit()
        conn.close()
    
    @staticmethod
    def clear(user_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cart WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()

class Booking:
    @staticmethod
    def create(user_id, name, phone, date, time, guests):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO bookings (user_id, customer_name, phone, date, time, guests)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, name, phone, date, time, guests))
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_by_user(user_id):
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT customer_name, phone, date, time, guests, created_at
            FROM bookings WHERE user_id=?
            ORDER BY created_at DESC
        ''', (user_id,))
        bookings = cursor.fetchall()
        conn.close()
        return bookings