import itertools
import time

# Données
objets = [
        {"nom": "Pompe", "masse": 0.2, "utilite": 1.5},
        {"nom": "Démonte-pneus", "masse": 0.1, "utilite": 1.5},
        {"nom": "Gourde", "masse": 1, "utilite": 2},
        {"nom": "Chambre à air", "masse": 0.2, "utilite": 0.5},
        {"nom": "Clé de 15", "masse": 0.3, "utilite": 1},
        {"nom": "Multi-tool", "masse": 0.2, "utilite": 1.7},
        {"nom": "Pince multiprise", "masse": 0.4, "utilite": 0.8},
        {"nom": "Couteau suisse", "masse": 0.2, "utilite": 1.5},
        {"nom": "Compresses", "masse": 0.1, "utilite": 0.4},
        {"nom": "Désinfectant", "masse": 0.2, "utilite": 0.6},
        {"nom": "Veste de pluie", "masse": 0.4, "utilite": 1},
        {"nom": "Pantalon de pluie", "masse": 0.4, "utilite": 0.75},
        {"nom": "Crème solaire", "masse": 0.4, "utilite": 1.75},
        {"nom": "Carte IGN", "masse": 0.1, "utilite": 0.2},
        {"nom": "Batterie Portable", "masse": 0.5, "utilite": 0.4},
        {"nom": "Téléphone mobile", "masse": 0.4, "utilite": 2},
        {"nom": "Lampes", "masse": 0.3, "utilite": 1.8},
        {"nom": "Arrache Manivelle", "masse": 0.4, "utilite": 0},
        {"nom": "Bouchon valve chromé bleu", "masse": 0.01, "utilite": 0.1},
        {"nom": "Maillon rapide", "masse": 0.05, "utilite": 1.4},
        {"nom": "Barre de céréales", "masse": 0.4, "utilite": 0.8},
        {"nom": "Fruits", "masse": 0.6, "utilite": 1.3},
        {"nom": "Rustines", "masse": 0.05, "utilite": 1.5},
    ]

# --- knapsack_exact --------------------------------------------------------------
# Algorithme exact de sac à dos pour une capacité donnée.
# \param C (float), capacité maximale du sac à dos
# \param M (int), facteur de discrétisation pour améliorer la précision (par défaut 1000)
# \return tuple, contenant la valeur maximale des objets sélectionnés et la liste des objets sélectionnés
def knapsack_exact(C, M=1000):
    n = len(objets)

    # Extraire les poids et valeurs des objets
    masse = [obj["masse"] for obj in objets]
    utilite = [obj["utilite"] for obj in objets]

    # Discrétiser la capacité et les poids
    C_dis = int(C * M)
    masse_dis = [int(m * M) for m in masse]

    # Initialiser la table dp et keep
    dp = [[0] * (C_dis + 1) for _ in range(n + 1)]
    keep = [[False] * (C_dis + 1) for _ in range(n + 1)]

    # Remplir la table dp
    for i in range(1, n + 1):
        for m in range(C_dis + 1):
            if masse_dis[i - 1] <= m:
                if dp[i - 1][m] < dp[i - 1][m - masse_dis[i - 1]] + utilite[i - 1]:
                    dp[i][m] = dp[i - 1][m - masse_dis[i - 1]] + utilite[i - 1]
                    keep[i][m] = True
                else:
                    dp[i][m] = dp[i - 1][m]
            else:
                dp[i][m] = dp[i - 1][m]

    # La valeur maximale se trouve à dp[n][C_discretized]
    max_value = dp[n][C_dis]

    # Trouver les objets inclus dans le sac à dos
    items_selected = []
    for i in range(n, 0, -1):
        if keep[i][C_dis]:
            items_selected.append(objets[i - 1])
            C_dis -= masse_dis[i - 1]

    items_selected.reverse()
    return max_value, items_selected

# --- knapsack_heuristic --------------------------------------------------------------
# Algorithme heuristique de sac à dos basé sur une sélection gloutonne.
# \param C (float), capacité maximale du sac à dos
# \return tuple, contenant la liste des objets sélectionnés et leur utilité totale
def knapsack_heuristic(C):
    # Trier les objets par rapport à leur rapport utilité sur masse (décroissant)
    sorted_objects = sorted(objets, key=lambda x: x["utilite"] / x["masse"], reverse=True)

    current_weight = 0
    selected_objects = []

    # Sélection gloutonne des objets
    for obj in sorted_objects:
        if current_weight + obj["masse"] <= C:
            selected_objects.append(obj)
            current_weight += obj["masse"]

    total_utility = sum(obj["utilite"] for obj in selected_objects)

    return selected_objects, total_utility

# --- knapsack_greedy --------------------------------------------------------------
# Algorithme glouton de sac à dos basé sur le rapport utilité/masse.
# \param C (float), capacité maximale du sac à dos
# \return int, utilité totale des objets sélectionnés
def knapsack_greedy(C):
    # Calculer le rapport utilité/masse pour chaque objet
    for obj in objets:
        obj['utilite_par_masse'] = obj['utilite'] / obj['masse']

    # Trier les objets par rapport utilité/masse décroissant
    objets_tries = sorted(objets, key=lambda x: x['utilite_par_masse'], reverse=True)
    print(objets_tries)

    utilite_totale = 0
    masse_totale = 0

    for obj in objets_tries:
        if masse_totale + obj['masse'] <= C:
            utilite_totale += obj['utilite']
            masse_totale += obj['masse']
            print(obj['nom'])
    return utilite_totale


"""print(knapsack_greedy(0.6))
print(knapsack_greedy(2))
print(knapsack_greedy(3))
print(knapsack_greedy(4))
print(knapsack_greedy(5))"""


# Technique A
"""
start = time.time()
# MON SUPER PROGRAMME
max_value, items_selected = knapsack_exact(objets, 5)
end = time.time()

print(f"Temps du programme {end-start}")

print("Valeur maximale:", max_value)
print("Objets sélectionnés:")
for item in items_selected:
    print(item["nom"], "(masse:", item["masse"], ", utilité:", item["utilite"], ")")

"""
# Technique B

start = time.perf_counter()
selected_objects, total_utility = knapsack_heuristic(5)
end = time.perf_counter()
print(f"Temps du programme {end-start}")

print("Objets sélectionnés:")
for obj in selected_objects:
    print(obj["nom"], "(masse:", obj["masse"], ", utilité:", obj["utilite"], ")")
print("Utilité totale:", total_utility)
