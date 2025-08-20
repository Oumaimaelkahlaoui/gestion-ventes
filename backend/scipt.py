from models import RoleEnum  # importe ton Enum depuis ton fichier models

for r in RoleEnum:
    print("Nom :", r.name, " | Valeur :", r.value)
