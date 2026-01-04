def build_trie(products):
    """Build trie from products list"""
    trie = {}  
    
    for product in products:
        name = product.get('Name', '')
        if name:
            insert_into_trie(trie, name, product)
    return trie

def insert_into_trie(trie, word, product_data):
    """Insert word into trie"""
    current = trie
    word = word.lower()
    
    for char in word:
        if char not in current:
            current[char] = {}
        current = current[char]
    
    current['$'] = product_data

def search_suggestions(trie, prefix, max_suggestions=10):
    """Find products matching prefix"""
    current = trie
    prefix = prefix.lower()
    
    # Navigate to prefix
    for char in prefix:
        if char not in current:
            return []
        current = current[char]
    
    # Collect suggestions
    suggestions = []
    stack = [(current, prefix)]
    
    while stack and len(suggestions) < max_suggestions:
        node, current_word = stack.pop()
        
        if '$' in node:
            suggestions.append({
                'name': current_word,
                'data': node['$']
            })
        
        for char, child_node in node.items():
            if char != '$' and len(suggestions) < max_suggestions:
                stack.append((child_node, current_word + char))
    
    return suggestions

def simple_autocorrect(trie, query, max_suggestions=10):
    """Simple pattern-based autocorrection"""
    query = query.lower().strip()
    if not query:
        return []
    
    suggestions = []
    seen = set()
    
    # Simplified fixes
    fixes = [
        query[:-1],                    # Remove last char
        query + 'e',                   # Add 'e'
        query + 's',                   # Add 's'  
        query.replace('e', 'a'),       # e→a
        query.replace('a', 'e'),       # a→e
    ]
    
    # Add character swapping
    for i in range(len(query) - 1):
        swapped = query[:i] + query[i+1] + query[i] + query[i+2:]
        fixes.append(swapped)
    
    for fix in fixes:
        if len(suggestions) >= max_suggestions:
            break
        if fix:
            results = search_suggestions(trie, fix, 3)
            for r in results:
                if r['name'] not in seen and len(suggestions) < max_suggestions:
                    seen.add(r['name'])
                    suggestions.append(r)
    
    return suggestions
