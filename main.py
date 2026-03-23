import sqlite3
import requests

#zum erstellen der datei
con = sqlite3.connect("pokemon.db")
#alles was ich tun will laeuft ueber den cursor
cur = con.cursor()
# """ """ um sql befehle in python zu usen
create_table_pokemon = """CREATE TABLE IF NOT EXISTS pokemon(
    id INTEGER PRIMARY KEY,
    name TEXT,
    type TEXT,
    hp NUMBER,
    atk NUMBER,
    def NUMBER,
    sp_atk NUMBER,
    sp_def NUMBER,
    speed NUMBER,
    height NUMBER,
    weight NUMBER 
)"""
cur.execute(create_table_pokemon)
con.commit()


def get_pokemon(name):
    url =  f"https://pokeapi.co/api/v2/pokemon/{name}"
    response = requests.get(url)
    # um auch 404 abzufangen oder ein anderes problem
    if response.status_code == 200: 
        cleanedData = filterData(response.json())
        return cleanedData
    elif response.status_code == 404:
        print(f"Fehler: Das Pokemon '{name}' wurde nicht gefunden.")
        return None
    else:
        print("Server-Probleme bei der PokeAPI")
        return None
    
    # reminder an mich mit try except auch internetprobleme abzufangen

def filterData(raw_json):
    namen_liste = []
    
    for element in raw_json["types"]:
        namen_liste.append(element["type"]["name"])
    
    typen_string = ", ".join(namen_liste)# falls 2 typen existieren um sie zusammen stehen zu haben

    # dictionary erstellen um nur das zu filtern was ich auch verwenden moechte 
    filtered_data = {
        "id": raw_json["id"],
        "name": raw_json["name"],
        "type": typen_string,
        "hp": raw_json["stats"][0]["base_stat"],
        "atk": raw_json["stats"][1]["base_stat"],
        "def": raw_json["stats"][2]["base_stat"],
        "sp_atk": raw_json["stats"][3]["base_stat"],
        "sp_def": raw_json["stats"][4]["base_stat"],
        "speed": raw_json["stats"][5]["base_stat"],
        "height": raw_json["height"],
        "weight": raw_json["weight"]
    }
    return filtered_data

def save_pokemon_data(data):
    save_data = """ INSERT INTO pokemon (id, name, type, hp, atk, def, sp_atk, sp_def, speed, height, weight)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""" # ? wird verwendet um sich vor SQL Injections zu schuetzen
    values = (
        data["id"], data["name"], data["type"], data["hp"], data["atk"], data["def"], data["sp_atk"],
        data["sp_def"], data["speed"], data["height"], data["weight"]
    )
    cur.execute(save_data, values)
    con.commit()


def use_pokemon_data(pokemon):# <---- erwartet ein Dictionary als Argument
    print("===========================================================================================")
    print(f"pokemon         : {pokemon['name']}  ID: {pokemon['id']} \n")
    print(f"types           : {pokemon['type']}\n")
    print(f"hitpoints       : {pokemon['hp']}\n")
    print(f"attack          : {pokemon['atk']}\n")
    print(f"defense         : {pokemon['def']}\n")
    print(f"special attack  : {pokemon['sp_atk']}\n")
    print(f"special defense : {pokemon['sp_def']}\n")
    print(f"speed           : {pokemon['speed']}\n")
    print(f"height          : {(pokemon['height'] /10)} m\n")
    print(f"weight          : {(pokemon['weight'] / 10)} kg \n")
    print("===========================================================================================")

def transform_db_to_dict(db_output):
    # wandelt den database output in ein Dictionary
    return {
        "id": db_output[0],
        "name": db_output[1],
        "type": db_output[2],  
        "hp": db_output[3],   
        "atk": db_output[4],  
        "def": db_output[5],
        "sp_atk": db_output[6],
        "sp_def": db_output[7],
        "speed": db_output[8],
        "height": db_output[9],
        "weight": db_output[10] 
    }







pokemon_name = input("What pokemon do you want to search? (english name only)\n").lower()

while True:
    cur.execute("SELECT * FROM pokemon WHERE name = ?", (pokemon_name,))
    output = cur.fetchone()
    if output is None:
        fetched_pokemon_data = get_pokemon(pokemon_name)

        if fetched_pokemon_data is not None:
            save_pokemon_data(fetched_pokemon_data)
            use_pokemon_data(fetched_pokemon_data) 
                     
    else:
        pokemon_db_output = transform_db_to_dict(output)
        use_pokemon_data(pokemon_db_output) 

    pokemon_name = input("Type another pokemon if you want to continue or type x to close this program. \n")
    if pokemon_name.lower() == "x":
        con.close() #schliesst die database  --> macht den ram frei
        break

 