from vlan import lister, voir, creer, modifier, supprimer


# ===== Couleurs =====
RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
BLUE = "\033[94m"
YELLOW = "\033[93m"
RED = "\033[91m"
WHITE = "\033[97m"
BOLD = "\033[1m"


def afficher_menu():
    print("\n")
    print(CYAN + "╔══════════════════════════════════════╗")
    print("║        GESTIONNAIRE DE VLANs         ║")
    print("╠══════════════════════════════════════╣" + RESET)

    print(WHITE + "║  1. Lister tous les VLANs            ║")
    print("║  2. Voir un VLAN spécifique          ║" + RESET)
    print(GREEN + "║  3. Créer un VLAN                    ║" + RESET)
    print(BLUE + "║  4. Modifier un VLAN                 ║" + RESET)
    print(RED + "║  5. Supprimer un VLAN                ║" + RESET)
    print(YELLOW + "║  0. Quitter                          ║" + RESET)

    print(CYAN + "╚══════════════════════════════════════╝" + RESET)


def lancer_menu():
    while True:
        afficher_menu()

        choix = input(BOLD + "\n👉 Votre choix : " + RESET)

        if choix not in ["0", "1", "2", "3", "4", "5"]:
            print(RED + "\n❌ Choix invalide !" + RESET)
            continue

        if choix == "1":
            lister()

        elif choix == "2":
            vlan_id = input("\nID VLAN : ")
            voir(vlan_id)

        elif choix == "3":
            vlan_id = input("\nID VLAN : ")
            nom = input("Nom VLAN : ")
            creer(vlan_id, nom)

        elif choix == "4":
            vlan_id = input("\nID VLAN : ")
            nom = input("Nouveau nom : ")
            modifier(vlan_id, nom)

        elif choix == "5":
            vlan_id = input("\nID VLAN : ")
            supprimer(vlan_id)

        elif choix == "0":
            print(YELLOW + "\n👋 Fermeture du programme..." + RESET)
            break


if __name__ == "__main__":
    lancer_menu() 