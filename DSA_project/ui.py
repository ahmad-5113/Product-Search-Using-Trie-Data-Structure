import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QFileDialog, QInputDialog, QMessageBox, QPushButton
from PyQt6 import uic
import search_manager
import user_manager

window = None

def update_table(table, results):
    table.setRowCount(len(results))
    for row, result in enumerate(results):
        name = result['name']
        product = result['data']
        
        table.setItem(row, 0, QTableWidgetItem(name))
        table.setItem(row, 1, QTableWidgetItem(product.get('Price', 'N/A')))
        table.setItem(row, 2, QTableWidgetItem(product.get('Company', 'N/A')))
        
        btn = QPushButton("★" if user_manager.is_favorite(name) else "☆")
        btn.setStyleSheet("color: gold;" if user_manager.is_favorite(name) else "color: gray;")
        btn.clicked.connect(lambda checked, n=name: toggle_favorite(n))
        table.setCellWidget(row, 3, btn)

def toggle_favorite(product_name):
    if not user_manager.get_current_user():
        QMessageBox.warning(window, "No User", "Select a user first!")
        return
    
    if user_manager.is_favorite(product_name):
        user_manager.remove_favorite(product_name)
    else:
        user_manager.add_favorite(product_name)
    
    # Refresh both tables
    search_products()
    update_favorites()

def load_file():
    file_path, _ = QFileDialog.getOpenFileName(window, "Select CSV", "", "CSV (*.csv)")
    if file_path and search_manager.load_csv_file(file_path):
        window.search_box.setEnabled(True)
        window.search_box.clear()
        window.search_box.setPlaceholderText(f"Search {search_manager.product_count} products")
        window.load_btn.setText(f"Change CSV ({os.path.basename(file_path)})")
        update_favorites()

def search_products():
    query = window.search_box.text().strip()
    results = search_manager.search_products(query) if query else []
    update_table(window.search_table, results)
    
    # Simple autocorrect indication
    if query and results and query.lower() not in results[0]['name'].lower():
        window.search_box.setStyleSheet("background-color: #fffacd;")
    else:
        window.search_box.setStyleSheet("")

def update_favorites():
    if user_manager.get_current_user():
        # Get all favorite products by searching for each favorite name
        favorites = user_manager.get_favorites()
        fav_results = []
        
        for fav_name in favorites:
            # Search for exact match
            matches = search_manager.search_suggestions(search_manager.trie, fav_name, 1) if search_manager.trie else []
            if matches and matches[0]['name'].lower() == fav_name.lower():
                fav_results.append(matches[0])
        
        update_table(window.favorites_table, fav_results)
    else:
        window.favorites_table.setRowCount(0)

def create_user():
    username, ok = QInputDialog.getText(window, "Create User", "Enter username:")
    if ok and username and user_manager.create_user(username):
        window.user_combo.addItem(username)
        window.user_combo.setCurrentText(username)
        user_manager.set_current_user(username)
        update_favorites()

def switch_user():
    username = window.user_combo.currentText()
    if username != "Select User...":
        user_manager.set_current_user(username)
        update_favorites()

def main():
    global window
    app = QApplication(sys.argv)
    
    window = QMainWindow()
    uic.loadUi('mainwindow.ui', window)
    
    # Add existing users and setup tables
    window.user_combo.addItems(user_manager.get_users())
    window.search_table.setColumnWidth(3, 60)
    window.favorites_table.setColumnWidth(3, 60)
    
    # Connect buttons
    window.load_btn.clicked.connect(load_file)
    window.search_box.textChanged.connect(search_products)
    window.create_btn.clicked.connect(create_user)
    window.user_combo.currentTextChanged.connect(switch_user)
    
    # Load last file if exists
    if search_manager.load_last_file():
        window.search_box.setEnabled(True)
        window.search_box.clear()
        window.search_box.setPlaceholderText(f"Search {search_manager.product_count} products")
        window.load_btn.setText(f"Change CSV ({search_manager.get_current_filename()})")
    
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
