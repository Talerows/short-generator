import uuid, json , os

DIR = os.path.abspath(f"{os.path.dirname(__file__)}/atlas.json")
# print (DIR)

def add_atlas(uuid_value,name_value):
    with open(DIR, "r", encoding="utf-8") as source_file:
        atlas = json.load(source_file)
    if name_value in atlas["videos"]:
        print(f"El nombre '{name_value}' ya existe en atlas.json. No se realizará ninguna acción.")
        return False
    atlas[name_value] = {
        "uuid": str(uuid_value),
        "status": "processing"
    }
    atlas["videos"].append(name_value)
    save_atlas(atlas)
    return True
    
def save_atlas(atlas_data):
    with open(DIR, "w", encoding="utf-8") as atlas_file:
        atlas_file.write(json.dumps(atlas_data, indent=4))

def update_atlas_status(name_value, new_status, path = None):
    with open(DIR, "r", encoding="utf-8") as atlas_file:
        atlas = json.load(atlas_file)
    
    if name_value in atlas["videos"]:
        atlas[name_value]["status"] = new_status
        if path is not None:
            atlas[name_value]["local_path"] = path
        save_atlas(atlas)
    else:
        print(f"El nombre '{name_value}' no existe en atlas.json. No se puede actualizar el estado.")

def return_atlas_obj(name_value):
    with open(DIR, "r", encoding="utf-8") as atlas_file:
        atlas = json.load(atlas_file)
        try:
            value = atlas.get(name_value)
        except KeyError:
            print(f"El nombre '{name_value}' no existe en atlas.json.")
            return None
    return value