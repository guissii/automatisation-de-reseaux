# test_validation.py

def valider_vlan_id(vlan_id):
    """
    Vérifie que le VLAN ID est un entier entre 1 et 4094
    """
    try:
        vlan_id = int(vlan_id)

        if 1 <= vlan_id <= 4094:
            return True
        else:
            print("❌ VLAN ID doit être entre 1 et 4094")
            return False

    except ValueError:
        print("❌ VLAN ID doit être un nombre")
        return False


def valider_nom(nom):
    """
    Vérifie que le nom du VLAN est valide
    """
    if nom.strip() == "":
        print("❌ Le nom ne peut pas être vide")
        return False

    if len(nom) > 20:
        print("❌ Le nom est trop long (max 20 caractères)")
        return False

    return True


# 🔥 Fonction bonus : validation globale
def valider_creation(vlan_id, nom):
    """
    Vérifie ID + nom ensemble
    """
    return valider_vlan_id(vlan_id) and valider_nom(nom)


# 🧪 Tests (optionnel)
if __name__ == "__main__":
    print("=== TEST VALIDATION ===")

    print(valider_vlan_id("10"))      # True
    print(valider_vlan_id("5000"))    # False
    print(valider_vlan_id("abc"))     # False

    print(valider_nom("Admin"))       # True
    print(valider_nom(""))            # False