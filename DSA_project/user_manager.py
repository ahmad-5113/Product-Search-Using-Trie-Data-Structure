import os
import json

users_file = 'user_favorites.json'
current_user = None
users_data = {}

def load_users():
    global users_data
    users_data = {}
    
    if os.path.exists(users_file):
        try:
            with open(users_file, 'r', encoding='utf-8') as f:
                users_data = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            users_data = {}

def save_users():
    with open(users_file, 'w', encoding='utf-8') as f:
        json.dump(users_data, f, indent=2, ensure_ascii=False)

def create_user(username):
    if username and username not in users_data:
        users_data[username] = []
        save_users()
        return True
    return False

def get_users():
    return list(users_data.keys())

def set_current_user(username):
    global current_user
    if username in users_data:
        current_user = username
        return True
    return False

def get_current_user():
    return current_user

def add_favorite(product_name):
    if current_user and product_name not in users_data[current_user]:
        users_data[current_user].append(product_name)
        save_users()
        return True
    return False

def remove_favorite(product_name):
    if current_user and product_name in users_data[current_user]:
        users_data[current_user].remove(product_name)
        save_users()
        return True
    return False

def is_favorite(product_name):
    return current_user and product_name in users_data[current_user]

def get_favorites():
    return users_data[current_user].copy() if current_user else []

def delete_user(username):
    """Bonus: Easy user deletion"""
    if username in users_data:
        del users_data[username]
        save_users()
        return True
    return False

# Initialize
load_users()
