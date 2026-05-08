from pathlib import Path

# Racine du projet : scripts/config.py -> proj11/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Chemins locaux
PATH_DATA_LOCAL = str(PROJECT_ROOT / "data" / "sample")
PATH_FEATURES_LOCAL = str(PROJECT_ROOT / "out" / "features")
PATH_PCA_LOCAL = str(PROJECT_ROOT / "out" / "pca")

# Chemins S3 (cloud AWS)
S3_BUCKET = "proj11-fruits-data"
PATH_S3 = f"s3://{S3_BUCKET}"
PATH_DATA_S3 = f"{PATH_S3}/Test"
PATH_FEATURES_S3 = f"{PATH_S3}/Results/features"
PATH_PCA_S3 = f"{PATH_S3}/Results/pca"

# Région AWS (RGPD zone Europe)
AWS_REGION = "eu-west-3"

# Paramètres modèle MobileNetV2
IMG_SIZE = (224, 224)
IMG_SHAPE = (224, 224, 3)
FEATURE_DIM = 1280

# Paramètres PCA
PCA_K = 100
PCA_WITH_MEAN = True
PCA_WITH_STD = True

# Paramètres Spark
SPARK_APP_NAME = "P11_Fruits"
REPARTITION_LOCAL = 4
REPARTITION_CLOUD = 24