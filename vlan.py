from api import BASE_URL, get_request, post_request, put_request, delete_request
from test_validation import valider_vlan_id, valider_nom

VLAN_URL = f"{BASE_URL}/Cisco-IOS-XE-native:native/vlan"


def lister():
    print("⏳ Récupération de la liste des VLANs...")
    try:
        reponse = get_request(VLAN_URL)
        print("\n=== Liste des VLANs ===")

        if reponse is None:
            print("❌ Aucune réponse reçue.")
            return

        vlan_data = reponse.get("Cisco-IOS-XE-native:vlan", {})
        vlan_list = vlan_data.get("Cisco-IOS-XE-vlan:vlan-list", [])

        if not vlan_list:
            print("Aucun VLAN trouvé.")
            return

        for vlan in vlan_list:
            vlan_id = vlan.get("id", "inconnu")
            vlan_name = vlan.get("name", "(sans nom)")
            print(f"VLAN {vlan_id} : {vlan_name}")

    except Exception as e:
        print(f"❌ Erreur lors de la récupération des VLANs : {e}")
def voir(vlan_id):
    if not valider_vlan_id(vlan_id):
        return

    print(f"⏳ Récupération du VLAN {vlan_id}...")
    try:
        reponse = get_request(f"{VLAN_URL}/vlan-list={vlan_id}")
        print(f"\n=== Détails du VLAN {vlan_id} ===")

        if reponse is None:
            print("❌ Aucune réponse reçue.")
            return

        vlan_list = reponse.get("Cisco-IOS-XE-vlan:vlan-list", [])

        if not vlan_list:
            print("❌ VLAN introuvable.")
            return

        vlan = vlan_list[0]
        print(f"ID   : {vlan['id']}")
        print(f"Nom  : {vlan['name']}")

    except Exception as e:
        print(f"❌ Erreur lors de la récupération du VLAN {vlan_id} : {e}")
def creer(vlan_id, nom):
    if not valider_vlan_id(vlan_id):
        return
    if not valider_nom(nom):
        return

    data = {
        "Cisco-IOS-XE-vlan:vlan-list": [
            {
                "id": int(vlan_id),
                "name": nom
            }
        ]
    }

    print("⏳ Envoi de la requête de création...")
    try:
        reponse = post_request(VLAN_URL, data)
        if reponse is None:
            print(f"❌ Échec de création du VLAN {vlan_id}.")
        else:
            print(f"✅ VLAN {vlan_id} créé avec succès.")
            print(reponse)
    except Exception as e:
        print(f"❌ Erreur lors de la création du VLAN {vlan_id} : {e}")


def modifier(vlan_id, nom):
    if not valider_vlan_id(vlan_id):
        return
    if not valider_nom(nom):
        return

    data = {
        "Cisco-IOS-XE-vlan:vlan-list": [
            {
                "id": int(vlan_id),
                "name": nom
            }
        ]
    }

    print(f"⏳ Modification du VLAN {vlan_id}...")
    try:
        reponse = put_request(f"{VLAN_URL}/vlan-list={vlan_id}", data)

        if reponse is None:
            print(f"❌ Échec de modification du VLAN {vlan_id}.")
        else:
            print(f"✅ VLAN {vlan_id} modifié avec succès.")
            print(reponse)

    except Exception as e:
        print(f"❌ Erreur lors de la modification du VLAN {vlan_id} : {e}")
def supprimer(vlan_id):
    if not valider_vlan_id(vlan_id):
        return

    print(f"⏳ Suppression du VLAN {vlan_id}...")

    try:
        reponse = delete_request(f"{VLAN_URL}/vlan-list={vlan_id}")

        if reponse is None:
            print(f"❌ Échec de suppression du VLAN {vlan_id}.")
        else:
            print(f"✅ VLAN {vlan_id} supprimé avec succès.")
            print(reponse)

    except Exception as e:
        print(f"❌ Erreur lors de la suppression du VLAN {vlan_id} : {e}")