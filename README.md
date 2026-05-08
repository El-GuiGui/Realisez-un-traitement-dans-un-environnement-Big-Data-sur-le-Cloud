# Projet 11 — Fruits!

Mise en place d'une chaîne de traitement Big Data sur AWS pour la classification d'images de fruits, dans le cadre du parcours OpenClassrooms AI Engineer.

Projet réalisé dans un contexte de start-up AgriTech fictive (Fruits!) qui prépare une application mobile grand public d'identification de fruits par photo. L'objectif de ce projet n'est pas d'entraîner un modèle, mais de poser les briques d'une chaîne de prétraitement Big Data prête à passer à l'échelle.

---

## Vue d'ensemble

La chaîne de traitement extrait les caractéristiques visuelles (embeddings) des images de fruits via MobileNetV2 pré-entraîné, puis applique une réduction de dimension par PCA. Tout est exécuté en distribué via PySpark, sur un cluster AWS EMR, avec stockage S3 conforme RGPD (région eu-west-3, Paris).

**Pipeline en 7 étapes :**

1. Lecture des images depuis S3 (format `binaryFile`)
2. Extraction du label depuis le chemin du fichier
3. Chargement de MobileNetV2 sur le driver (transfer learning)
4. Broadcast des poids du modèle vers les workers
5. Featurisation par pandas UDF de type `SCALAR_ITER`
6. Réduction de dimension par PCA (1 280 → 100)
7. Écriture des résultats sur S3 (parquet + CSV)

---

## Arborescence du projet

```
proj11/
├── aws/
│   └── bootstrap-emr.sh         # Script d'installation des packages sur le cluster EMR
│
├── data/
│   ├── Test/                    # Dataset Fruits-360 complet (~22 700 images) avec leur 131 sous dossiers respectifs représentant les différentes classes.
│   ├── sample/                  # Sous-échantillon utilisé en local (généré via scripts pour réduires)
│   └── Results/                 # Sorties du fichier de réduction de dimension sous forme de matrice écrite sur csv
│
├── notebooks/
│   ├── Notebook_00_eda.ipynb                    # Exploration du dataset
│   ├── Notebook_01_local_pyspark.ipynb          # Pipeline complet en local
│   ├── Notebook_02_emr_pyspark.ipynb            # Pipeline déployé sur EMR
│   ├── Notebook_03_analyse_embeddings.ipynb     # Validation qualitative des embeddings
│   └── Source original_P8_Notebook_*.ipynb      # Notebook de l'alternant (référence)
│
├── scripts/
│   ├── config.py                # Chemins et paramètres
│   ├── preprocessing.py         # Lecture S3 et extraction des labels
│   ├── pca.py                   # Pipeline PCA et exports
│   └── sample_dataset.py        # Sous-échantillonnage stratifié
│
├── out/                         # Sorties intermédiaires (parquet, CSV)
├── .gitignore
├── README.md
└── requirements.txt

```

---

## Prérequis

### Environnement local (via WSL2 Ubuntu)

| Composant | Version                |
| --------- | ---------------------- |
| Ubuntu    | 24.04 (WSL2)           |
| Python    | 3.11                   |
| Java      | 8 (requis par PySpark) |
| PySpark   | 3.5.x                  |

### Compte AWS

- Compte AWS actif
- Permissions IAM suffisantes pour créer des clusters EMR, des buckets S3 et des paires de clés EC2
- Région utilisée : **eu-west-3** (Paris) — (pour le RGPD ...)

---

## Installation locale

### 1. Création du virtual environment

```bash
cd ~/proj11
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Vérification Java

```bash
java -version
```

### 3. Téléchargement du dataset Fruits-360

Récupérer la branche 100×100 depuis Kaggle ou le lien fourni dans l'énoncé, puis extraire le dossier `Test/` dans `data/Test/`.

ici -> https://www.kaggle.com/moltean/fruits

et ici -> https://s3.eu-west-1.amazonaws.com/course.oc-static.com/projects/Data_Scientist_P8/fruits.zip

### 4. Génération de l'échantillon local

```bash
python scripts/sample_dataset.py
```

Cela créé data/sample/

---

## Utilisation

### Notebook 00 — Exploration

Vue d'ensemble du dataset (distribution des classes, exemples d'images, statistiques). À lancer en premier pour se familiariser avec les données.

### Notebook 01 — Pipeline en local

Exécute le pipeline complet sur l'échantillon local avec PySpark en mode `local[*]`. Génère les sorties dans `out/features/` et `out/pca/`. Permet de valider la chaîne avant déploiement cloud.

### Notebook 02 — Pipeline sur EMR

Version cloud du pipeline, à exécuter dans JupyterHub sur le cluster EMR. Lit les images depuis `s3://proj11-fruits-data/Test/` et écrit les résultats dans `s3://proj11-fruits-data/Results/`. Voir `aws/README.md` pour la procédure complète de déploiement.

### Notebook 03 — Analyse des embeddings

Notebook complémentaire qui charge la matrice PCA et évalue qualitativement les embeddings produits. Génère :

- Visualisations PCA 2D et 3D, colorées par classe
- Réductions non linéaires t-SNE et UMAP
- Métriques quantitatives (ratio inter/intra, ARI, silhouette, précision 5-NN)
- Grille des plus proches voisins pour 5 images aléatoires

---

## Résultats obtenus

### Pipeline (notebook 02 sur EMR)

| Indicateur                 | Valeur  |
| -------------------------- | ------- |
| Images traitées            | 22 688  |
| Classes distinctes         | 131     |
| Dimensions features brutes | 1 280   |
| Dimensions après PCA       | 100     |
| Format de sortie features  | parquet |
| Format de sortie PCA       | CSV     |

### Validation qualitative (notebook 03 sur sortie locale)

| Métrique                         | Valeur  | Interprétation                      |
| -------------------------------- | ------- | ----------------------------------- |
| Précision 5 plus proches voisins | 99,79 % | Embeddings très discriminants       |
| ARI K-Means vs vraies classes    | 0,47    | Bon alignement clustering / classes |
| Silhouette score                 | 0,28    | Structure raisonnable               |
| Ratio inter / intra-classes      | 1,63    | Bonne séparation                    |

---

Le fichier de réduction de dimension sous forme de matrice écrite sur csv se trouve dans -> data/Results/.
