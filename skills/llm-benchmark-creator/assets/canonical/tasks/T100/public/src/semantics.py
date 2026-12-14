def operations(doc):
    return {method.upper()+" "+path for path,methods in doc['paths'].items() for method in methods}
