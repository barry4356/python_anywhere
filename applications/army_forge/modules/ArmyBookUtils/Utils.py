def book_name_to_json_name(name):
    if not name.endswith('.json'):
        name += '.json'
    return name.replace(' ','_')

def json_name_to_book_name(name):
    return name.replace("_", " ").replace('.json','')