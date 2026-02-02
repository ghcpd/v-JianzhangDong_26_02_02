from prettytable import PrettyTable

CITY_DATA_HEADER = ["City name", "Area", "Population", "Annual Rainfall"]
CITY_DATA = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Sydney", 2058, 4336374, 1214.8],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
]

def build_table():
    t = PrettyTable(CITY_DATA_HEADER)
    for row in CITY_DATA:
        t.add_row(row)
    return t

if __name__ == "__main__":
    t = build_table()
    print("DEFAULT:\n" + t.get_string())

    t = build_table()
    t.align["Annual Rainfall"] = "l"
    t.max_width["City name"] = 10
    t.int_format["Area"] = "6"
    t.int_format["Population"] = "8"
    t.float_format["Annual Rainfall"] = "6.1"
    print("\nCUSTOM:\n" + t.get_string())
