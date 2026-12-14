def panels(data):
    return {key:sum(row[3] or 0 for row in data["rows"] if row[0]==rule[0])
            for key,rule in data["rules"].items()}
