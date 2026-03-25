import json
p = json.load(open('data/products.json', encoding='utf-8'))
x = [x for x in p if 'WES Formals Black Solid Slim' in x.get('title','')][0]
print(f"Title: {x.get('title')}")
print(f"Type: {x.get('product_type')}")
print(f"Gender: {x.get('gender')}")
print(f"Tags: {x.get('tags')}")
print(f"Price: {x.get('price')}")
