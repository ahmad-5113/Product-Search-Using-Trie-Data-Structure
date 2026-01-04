import csv
import pickle
import os
from trie import build_trie, search_suggestions, simple_autocorrect
import user_manager

trie = None
product_count = 0

def load_csv_file(file_path):
    global trie, product_count
    
    try:
        # Try to load cached trie
        trie_file = file_path.replace('.csv', '.trie')
        if (os.path.exists(trie_file) and 
            os.path.getmtime(file_path) <= os.path.getmtime(trie_file)):
            with open(trie_file, 'rb') as f:
                trie = pickle.load(f)
        else:
            # Build new trie
            with open(file_path, 'r', encoding='utf-8') as f:
                products = list(csv.DictReader(f))
            trie = build_trie(products)
            # Cache it
            with open(trie_file, 'wb') as f:
                pickle.dump(trie, f)
        
        # Count products
        with open(file_path, 'r', encoding='utf-8') as f:
            product_count = len(list(csv.DictReader(f)))
        
        # Save last file
        with open('last_file.txt', 'w') as f:
            f.write(file_path)
        
        return True
    except:
        return False

def search_products(query):
    if not trie:
        return []
    
    # If no query, return empty (for favorites filtering)
    if not query:
        return []
    
    # Try exact search first
    results = search_suggestions(trie, query.strip(), 15)
    
    # If no results, try autocorrect
    if not results:
        results = simple_autocorrect(trie, query.strip(), 15)
    
    # Put favorites first
    if user_manager.get_current_user():
        favorites = user_manager.get_favorites()
        fav_results = []
        other_results = []
        
        for result in results:
            if result['name'] in favorites:
                fav_results.append(result)
            else:
                other_results.append(result)
        
        return fav_results + other_results
    
    return results

def load_last_file():
    try:
        with open('last_file.txt', 'r') as f:
            last_file = f.read().strip()
        if os.path.exists(last_file):
            return load_csv_file(last_file)
    except:
        pass
    return False

def get_current_filename():
    try:
        with open('last_file.txt', 'r') as f:
            return os.path.basename(f.read().strip())
    except:
        return None
