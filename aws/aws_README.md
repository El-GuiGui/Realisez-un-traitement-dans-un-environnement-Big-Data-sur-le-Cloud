# AWS — Mise en place de l'environnement Big Data

Ce dossier contient le script de bootstrap et la documentation pour déployer le pipeline PySpark sur AWS EMR.

---

## Vue d'ensemble

L'architecture cloud repose sur trois services AWS :

- **S3** — stockage des images d'entrée, du script de bootstrap, des notebooks et des résultats
- **EMR** — cluster Spark managé exécutant le pipeline PySpark
- **IAM** — rôles d'exécution et permissions

Tout est instancié en région **eu-west-3 (Paris)** pour respecter le RGPD.

---

## Préparation initiale

### 1. Créer une paire de clés EC2

Dans la console AWS :

- Région : eu-west-3 (Paris)
- Service EC2 → **Paires de clés** → **Créer une paire de clés**
- Nom : `proj11-key`
- Type : RSA, format `.pem`
- Télécharger le fichier `proj11-key.pem`

Sécurisation côté local :

```bash
mv ~/Downloads/proj11-key.pem ~/.ssh/
chmod 400 ~/.ssh/proj11-key.pem
```

### 2. Créer le bucket S3

- Service S3 → **Créer un bucket**
- Nom : `proj11-fruits-data`
- Région : **eu-west-3 (Paris)**
- Bloquer tous les accès publics : oui

### 3. Uploader le script de bootstrap

```bash
# Depuis WSL2, via la console AWS :
# S3 → bucket proj11-fruits-data → Charger → bootstrap-emr.sh
```

Le script doit être à la racine du bucket : `s3://proj11-fruits-data/bootstrap-emr.sh`.

### 4. Uploader le dataset

Depuis la console S3, créer un dossier `Test/` puis uploader le contenu de `data/Test/` (~22 700 images, 152 Mo).

L'arborescence des sous-dossiers (1 dossier par classe) doit être préservée — c'est elle qui contient le label.

---

## Création du cluster EMR

### Étape 1 — Initialiser le cluster

Console AWS → EMR → **Créer un cluster** → **Aller aux options avancées**

### Étape 2 — Logiciels

- Version EMR : `emr-7.13.0` (ou plus récente compatible)
- Logiciels à cocher : **Hadoop**, **Spark**, **JupyterHub**, **Livy**

**Configuration JSON** à ajouter pour la persistance JupyterHub :

```json
[
  {
    "Classification": "jupyter-s3-conf",
    "Properties": {
      "s3.persistence.enabled": "true",
      "s3.persistence.bucket": "proj11-fruits-data"
    }
  }
]
```

Cette configuration sauvegarde automatiquement les notebooks dans S3, ce qui permet de retrouver son travail même après résiliation du cluster.

### Étape 3 — Matériel

- Type d'instance Maître : **m5.xlarge** × 1
- Type d'instance Principal (workers) : **m5.xlarge** × 2
- Volume EBS racine : 10 GiB par noeud

### Étape 4 — Action d'amorçage

- **Ajouter une action d'amorçage** → Type : **Action personnalisée**
- Nom : `Install Python packages`
- Emplacement JAR : `s3://proj11-fruits-data/bootstrap-emr.sh`
- Sans arguments

### Étape 5 — Sécurité

- Paire de clés EC2 : `proj11-key` (créée précédemment)
- Rôles IAM : laisser les rôles par défaut (`EMR_DefaultRole` et `EMR_EC2_DefaultRole`) — AWS les crée automatiquement s'ils n'existent pas
- Configuration de la sécurité : laisser par défaut

### Étape 6 — Validation

Cliquer sur **Créer un cluster**. Le cluster met **10 à 15 minutes** à passer en état **En attente** (Waiting).

---

## Connexion au cluster

### Étape 1 — Autoriser son IP en SSH

1. Récupérer son IP publique :

   ```bash
   curl -s https://checkip.amazonaws.com
   ```

2. Console EMR → cluster → onglet **Récapitulatif** → cliquer sur le **groupe de sécurité du nœud principal**
3. **Modifier les règles entrantes** → **Ajouter une règle** :
   - Type : `SSH`
   - Source : `Mon IP` (normalement elle est auto-détecté par AWS)
4. **Enregistrer**

### Étape 2 — Récupérer le DNS du master

Console EMR → cluster → onglet **Récapitulatif** → noter le **DNS public du nœud principal**

Format type : `ec2-XX-XX-XX-XX.eu-west-3.compute.amazonaws.com`

### Étape 3 — Ouvrir le tunnel SSH

Dans un terminal WSL2 (à laisser ouvert pendant toute la session) :

```bash
ssh -i ~/.ssh/proj11-key.pem -N -D 8157 hadoop@ec2-XX-XX-XX-XX.eu-west-3.compute.amazonaws.com
```

Au premier appel, on doit taper `yes` quand demandé. Le terminal reste figé sans rien afficher : c'est normal, le tunnel tourne en arrière-plan.

### Étape 4 — Configurer FoxyProxy (extension navigateur)

Installer l'extension **FoxyProxy Standard** dans Firefox ou Chrome.

**Configuration du proxy** :

- Type : `SOCKS5`
- Hôte : `localhost`
- Port : `8157`
- Mode : **Proxy by Patterns**

**Patterns à autoriser** :

- `*ec2*.amazonaws.com*`
- `*ec2*.compute*`
- `*.compute.internal*`
- `10.*`

Activer le mode **Proxy by Patterns** dans FoxyProxy quand on souhaite se connecter au cluster. (sur l'icone du plugin)

### Étape 5 — Accès à JupyterHub

Console EMR → cluster → section **Interfaces utilisateur d'application** → cliquer sur **JupyterHub**

URL type : `https://ec2-XX-XX-XX-XX.eu-west-3.compute.amazonaws.com:9443`

- Avertissement de certificat → **Avancé** → **Accepter le risque et continuer**
- Identifiants par défaut : `jovyan` / `jupyter`

---

## Exécution du pipeline

1. Dans JupyterHub, ouvrir `Notebook_02_emr_pyspark.ipynb` (présent automatiquement grâce à la persistance S3)(ou uploader le notebook choisit)
2. Vérifier que le kernel sélectionné est **PySpark** (pas Python 3)
3. Menu **Kernel** → **Restart Kernel** pour partir d'une session propre
4. Menu **Cell** → **Run All**
5. La première cellule prend 1-2 min (création de la session Spark via Livy)
6. La featurisation prend 5-10 min sur le dataset complet
7. La PCA prend 2-3 min
8. À la fin, vérifier la présence des sorties dans la console S3 : `s3://proj11-fruits-data/Results/features/` et `Results/pca/`

---

## Résiliation après usage

**Attention** pour ne pas être facturé continuellement.

Console EMR → cluster → **Résilier**

Confirmer la résiliation. Le cluster passe en état **En cours de résiliation**, puis **Résilié** au bout de quelques minutes.

Vérifier ensuite côté EC2 que toutes les instances associées (3 au total) sont bien à l'état **Terminated**.

**À retenir :**

- Les données sur S3 sont conservées (S3 est indépendant du cluster)
- Les notebooks JupyterHub sont conservés grâce à la persistance S3
- Le bucket S3 reste disponible pour la prochaine session

---

## Reconnexion ultérieure

Pour relancer une session après résiliation :

1. **Cloner le cluster** : Console EMR → cluster terminé → **Cloner** → la config est reprise → **Créer un cluster**
2. Attendre l'état **Waiting** (10-15 min)
3. Vérifier que la règle SSH est toujours valide (sinon, refaire l'étape 1 de la connexion ci-dessus avec sa nouvelle IP)
4. Récupérer le nouveau DNS du master
5. Refaire le tunnel SSH avec ce nouveau DNS
6. Activer FoxyProxy et se reconnecter à JupyterHub
7. Le notebook 02 et toutes ses sorties précédentes sont déjà là

---

## Dépannage

### En cas de problème :

Vérifier les logs de bootstrap dans S3 : `s3://aws-logs-XXX/elasticmapreduce/<cluster-id>/node/<instance-id>/bootstrap-actions/1/stderr.gz`

Et aviser en conséquences.

## Au niveau de la conformité RGPD

- Toutes les ressources (S3, EMR, IAM) sont créées en région eu-west-3 (Paris)
- Les logs CloudWatch et de bootstrap sont stockés dans le bucket S3, donc également en France
- L'accès au cluster est restreint par paire de clés EC2 (chiffrement RSA)
- Les communications entre client et JupyterHub passent par le tunnel SSH chiffré
