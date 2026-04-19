
# ----------------------------- Import ---------------------------------------------------
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import pandas as pd
import time
import numpy as np
import itertools


# ----------------------------- Fonctions ---------------------------------------------------


# --- calculer_volume --------------------------------------------------------------
# Calculer le volume d'un objet à partir de ses dimensions.
# \param ligne (Series), contenant les dimensions Longueur, Largeur et Hauteur
# \return le volume calculé
def calculer_volume(ligne):
    return ligne['Longueur'] * ligne['Largeur'] * ligne['Hauteur']


# --- peut_placer_volume --------------------------------------------------------------
# Vérifier si un volume peut être placé dans un conteneur aux coordonnées spécifiées.
# \param conteneur (ndarray), matrice représentant le conteneur
# \param longueur, largeur, hauteur (float), dimensions de l'objet
# \param x, y, z (float), coordonnées où l'objet doit être placé
# \return True si l'objet peut être placé, False sinon
def generer_rotations(dimensions):
    l, w, h = dimensions
    return list(itertools.permutations([l, w, h], 3))


# --- placer_dans_volume --------------------------------------------------------------
# Placer un volume dans un conteneur aux coordonnées spécifiées.
# \param conteneur (ndarray), matrice représentant le conteneur
# \param longueur, largeur, hauteur (float), dimensions de l'objet
# \param x, y, z (float), coordonnées où l'objet doit être placé
# \no return
def peut_placer_volume(conteneur, longueur, largeur, hauteur, x, y, z):
    x_start = int(x * resolution)
    x_end = int((x + longueur) * resolution)
    y_start = int(y * resolution)
    y_end = int((y + largeur) * resolution)
    z_start = int(z * resolution)
    z_end = int((z + hauteur) * resolution)

    if x_end > conteneur.shape[0] or y_end > conteneur.shape[1] or z_end > conteneur.shape[2]:
        return False

    return np.all(conteneur[x_start:x_end, y_start:y_end, z_start:z_end] == 0)


# --- premier_ajustement_decroissant_3d --------------------------------------------------------------
# Algorithme de rangement des objets en utilisant le Premier Ajustement Dégressif (FFD) en 3D.
# \param donnees (DataFrame), contenant les objets à ranger avec leurs dimensions
# \param dimensions_conteneur (tuple), dimensions du conteneur
# \return cargaison (liste de dicts), nombre de conteneurs utilisés, volume total, volume utilisé, volume non utilisé, nombre total d'objets
def placer_dans_volume(conteneur, longueur, largeur, hauteur, x, y, z):
    x_start = int(x * resolution)
    x_end = int((x + longueur) * resolution)
    y_start = int(y * resolution)
    y_end = int((y + largeur) * resolution)
    z_start = int(z * resolution)
    z_end = int((z + hauteur) * resolution)

    conteneur[x_start:x_end, y_start:y_end, z_start:z_end] = 1


# --- premier_ajustement_decroissant_3d -----------------------------------------------------------
# Algorithme de premier ajustement en ordre décroissant pour placer des objets dans des conteneurs 3D.
# \param donnees (DataFrame), DataFrame contenant les informations des objets à placer
# \param dimensions_conteneur (tuple), dimensions (longueur, largeur, hauteur) du conteneur
# \return tuple, contenant les informations de la cargaison, le nombre de conteneurs utilisés, le volume total, le volume utilisé, le volume non utilisé et le nombre total d'objets
def premier_ajustement_decroissant_3d(donnees, dimensions_conteneur):
    donnees['Volume'] = donnees.apply(calculer_volume, axis=1)
    donnees_triees = donnees.sort_values(by='Volume', ascending=False)

    cargaison = []
    sauts = 1 / resolution  # Pour améliorer la vitesse, nous utilisons des sauts adaptés
    for _, item in donnees_triees.iterrows():
        dimensions_item = (item['Longueur'], item['Largeur'], item['Hauteur'])
        place = False

        for index_conteneur, conteneur in enumerate(cargaison):
            for rotation in generer_rotations(dimensions_item):
                if place:
                    break
                for x in np.arange(0, dimensions_conteneur[0] - rotation[0], sauts):
                    if place:
                        break
                    for y in np.arange(0, dimensions_conteneur[1] - rotation[1], sauts):
                        if place:
                            break
                        for z in np.arange(0, dimensions_conteneur[2] - rotation[2], sauts):
                            if peut_placer_volume(conteneur['matrice'], *rotation, x, y, z):
                                placer_dans_volume(conteneur['matrice'], *rotation, x, y, z)
                                conteneur['objets'].append({'dimensions': rotation, 'position': (x, y, z)})
                                place = True
                                break

        if not place:
            nouvelle_matrice_conteneur = np.zeros(
                (int(dimensions_conteneur[0] * resolution), int(dimensions_conteneur[1] * resolution), int(dimensions_conteneur[2] * resolution)))
            placer_dans_volume(nouvelle_matrice_conteneur, *dimensions_item, 0, 0, 0)
            cargaison.append({'matrice': nouvelle_matrice_conteneur, 'objets': [{'dimensions': dimensions_item, 'position': (0, 0, 0)}]})

    volume_total = len(cargaison) * np.prod(dimensions_conteneur)
    volume_utilise = sum(np.prod(objet['dimensions']) for conteneur in cargaison for objet in conteneur['objets'])
    volume_non_utilise = volume_total - volume_utilise
    total_objets = sum(len(conteneur['objets']) for conteneur in cargaison)
    return cargaison, len(cargaison), volume_total, volume_utilise, volume_non_utilise, total_objets


# --- ajustement_progressif_3d --------------------------------------------------------------
# Algorithme de rangement des objets en utilisant l'Ajustement Progressif en 3D.
# \param donnees (DataFrame), contenant les objets à ranger avec leurs dimensions
# \param dimensions_conteneur (tuple), dimensions du conteneur
# \return conteneurs (liste de dicts), nombre de conteneurs utilisés, volume total, volume utilisé, volume non utilisé, nombre total d'objets
def ajustement_progressif_3d(donnees, dimensions_conteneur):
    conteneurs = []
    sauts = 1 / resolution  # Pour améliorer la vitesse, nous utilisons des sauts adaptés

    for _, item in donnees.iterrows():
        dimensions_item = (item['Longueur'], item['Largeur'], item['Hauteur'])
        place = False

        for index_conteneur, conteneur in enumerate(conteneurs):
            for rotation in generer_rotations(dimensions_item):
                if place:
                    break
                for x in np.arange(0, dimensions_conteneur[0] - rotation[0], sauts):
                    if place:
                        break
                    for y in np.arange(0, dimensions_conteneur[1] - rotation[1], sauts):
                        if place:
                            break
                        for z in np.arange(0, dimensions_conteneur[2] - rotation[2], sauts):
                            if peut_placer_volume(conteneur['matrice'], *rotation, x, y, z):
                                placer_dans_volume(conteneur['matrice'], *rotation, x, y, z)
                                conteneur['objets'].append({'dimensions': rotation, 'position': (x, y, z)})
                                place = True
                                break

        if not place:
            nouvelle_matrice_conteneur = np.zeros(
                (int(dimensions_conteneur[0] * resolution), int(dimensions_conteneur[1] * resolution), int(dimensions_conteneur[2] * resolution)))
            placer_dans_volume(nouvelle_matrice_conteneur, *dimensions_item, 0, 0, 0)
            conteneurs.append({'matrice': nouvelle_matrice_conteneur, 'objets': [{'dimensions': dimensions_item, 'position': (0, 0, 0)}]})

    volume_total = len(conteneurs) * np.prod(dimensions_conteneur)
    volume_utilise = sum(np.prod(objet['dimensions']) for conteneur in conteneurs for objet in conteneur['objets'])
    volume_non_utilise = volume_total - volume_utilise
    total_objets = sum(len(conteneur['objets']) for conteneur in conteneurs)
    return conteneurs, len(conteneurs), volume_total, volume_utilise, volume_non_utilise, total_objets


# --- afficher_conteneurs --------------------------------------------------------------
# Afficher les conteneurs en 3D.
# \param conteneurs (liste de dicts), liste des conteneurs avec objets
# \param dimensions_conteneur (tuple), dimensions du conteneur
# \no return
def afficher_conteneurs(conteneurs, dimensions_conteneur, objet):

    for index_conteneur, conteneur in enumerate(conteneurs):
        fig = plt.figure(figsize=(8, 6))
        ax = fig.add_subplot(111, projection='3d')
        couleurs = plt.cm.tab20.colors
        index_couleur = 0

        for objet in conteneur['objets']:
            couleur = couleurs[index_couleur % len(couleurs)]
            afficher_objet(ax, objet['position'], objet['dimensions'], couleur, objet)
            index_couleur += 1

        ax.set_xlim(0, dimensions_conteneur[0])
        ax.set_ylim(0, dimensions_conteneur[1])
        ax.set_zlim(0, dimensions_conteneur[2])

        ax.set_xlabel('Longueur')
        ax.set_ylabel('Largeur')
        ax.set_zlabel('Hauteur')
        ax.set_title(f'Wagon {index_conteneur + 1} - Nombre d\'objets: {len(conteneur["objets"])}')

        plt.tight_layout()
        plt.show()  # Show the plot and wait until the window is closed


# --- afficher_objet --------------------------------------------------------------
# Afficher un objet dans les conteneurs en 3D.
# \param ax (Axes3DSubplot), subplot 3D de Matplotlib où l'objet sera affiché
# \param position (tuple), coordonnées (x, y, z) de la position de l'objet
# \param dimensions (tuple), dimensions (dx, dy, dz) de l'objet
# \param couleur (str), couleur de l'objet
# \no return
def afficher_objet(ax, position, dimensions, couleur, objet):
    x, y, z = position
    dx, dy, dz = dimensions
    sommets = [
        [x, y, z],
        [x + dx, y, z],
        [x + dx, y + dy, z],
        [x, y + dy, z],
        [x, y, z + dz],
        [x + dx, y, z + dz],
        [x + dx, y + dy, z + dz],
        [x, y + dy, z + dz]
    ]
    faces = [
        [sommets[0], sommets[1], sommets[2], sommets[3]],
        [sommets[4], sommets[5], sommets[6], sommets[7]],
        [sommets[0], sommets[1], sommets[5], sommets[4]],
        [sommets[2], sommets[3], sommets[7], sommets[6]],
        [sommets[1], sommets[2], sommets[6], sommets[5]],
        [sommets[4], sommets[7], sommets[3], sommets[0]]
    ]
    poly3d = Poly3DCollection(faces, facecolors=couleur, linewidths=1, edgecolors='r', alpha=.25, label=objet['designation'])
    ax.add_collection3d(poly3d)


# --- encNorm --------------------------------------------------------------
# Encodage des données qualitatives et normalisation des données quantitatives.
# \param arbres_data_qual (df), liste des colonnes qualitatives
# \param arbres_data_quant (df), liste des colonnes quantitatives
# \no return
def online(donnees, dimensions_conteneur):
    # Utiliser FFD pour une solution initiale en online
    temps_debut = time.time()
    conteneurs_online, nombre_conteneurs_online, volume_total_online, volume_utilise_online, volume_non_utilise_online, total_objets_online = ajustement_progressif_3d(donnees, dimensions_conteneur)
    temps_fin = time.time()

    # Affichage des résultats online
    print("Résultats pour le rangement online :")
    print(f"Nombre de conteneurs : {nombre_conteneurs_online}")
    print(f"Volume total : {volume_total_online:.2f} mètres cubes")
    print(f"Volume utilisé : {volume_utilise_online:.2f} mètres cubes")
    print(f"Volume non utilisé : {volume_non_utilise_online:.2f} mètres cubes")
    print(f"Temps d'exécution : {temps_fin - temps_debut:.2f} secondes")

    # Affichage des conteneurs pour le rangement online
    afficher_conteneurs(conteneurs_online, dimensions_conteneur)


    # --- encNorm --------------------------------------------------------------
# Encodage des données qualitatives et normalisation des données quantitatives.
# \param arbres_data_qual (df), liste des colonnes qualitatives
# \param arbres_data_quant (df), liste des colonnes quantitatives
# \no return
def offline(donnees, dimensions_conteneur):
    # Temps de début du calcul
    temps_debut = time.time()
    # Utiliser FFD pour une solution initiale en offline
    conteneurs_offline, nombre_conteneurs_offline, volume_total_offline, volume_utilise_offline, volume_non_utilise_offline, total_objets_offline = premier_ajustement_decroissant_3d(
        donnees, dimensions_conteneur)
    # Temps de fin du calcul
    temps_fin = time.time()

    # Affichage des résultats offline
    print("Résultats pour le rangement offline :")
    print(f"Nombre de conteneurs : {nombre_conteneurs_offline}")
    print(f"Volume total : {volume_total_offline:.2f} mètres cubes")
    print(f"Volume utilisé : {volume_utilise_offline:.2f} mètres cubes")
    print(f"Volume non utilisé : {volume_non_utilise_offline:.2f} mètres cubes")
    print(f"Temps d'exécution : {temps_fin - temps_debut:.2f} secondes")

    # Affichage des conteneurs pour le rangement offline
    afficher_conteneurs(conteneurs_offline, dimensions_conteneur)

# ----------------------------- Main ---------------------------------------------------
def main():
    # Importation des données depuis Excel
    donnees = pd.read_excel('données_marchandises.xlsx')
    donnees.columns = donnees.columns.str.strip()

    # Définition des dimensions maximales du conteneur (en mètres)
    dimensions_conteneur = (11.583, 2.294, 2.569)
    longueur_maximale, largeur_maximale, hauteur_maximale = dimensions_conteneur

    # Résolution de la grille (précision pour le placement des objets)
    global resolution
    resolution = 12

    offline(donnees, dimensions_conteneur)
    # online(donnees, dimensions_conteneur)

main()



