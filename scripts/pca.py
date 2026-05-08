from pyspark.ml import Pipeline
from pyspark.ml.feature import StandardScaler, PCA
from pyspark.ml.functions import array_to_vector, vector_to_array
from pyspark.sql.functions import col


def run_pca(df_features, features_col="features", k=100, with_mean=True, with_std=True):
    # Conversion array<float> vers Vector MLlib
    df = df_features.withColumn("features_vec", array_to_vector(col(features_col)))

    # Standardisation avant PCA
    scaler = StandardScaler(
        inputCol="features_vec",
        outputCol="features_scaled",
        withMean=with_mean,
        withStd=with_std,
    )

    # PCA sur les features standardisées
    pca = PCA(k=k, inputCol="features_scaled", outputCol="pca_features")

    # Pipeline scaler + PCA
    pipeline = Pipeline(stages=[scaler, pca])
    model = pipeline.fit(df)
    df_pca = model.transform(df)

    # Conversion Vector vers array
    df_pca = df_pca.withColumn("pca_features_array", vector_to_array(col("pca_features")))

    return df_pca, model


def get_explained_variance(pca_model):
    # Variance expliquée par chaque composante principale
    pca_stage = pca_model.stages[-1]
    return pca_stage.explainedVariance.toArray()


def export_pca_to_csv(df_pca, output_path, k, array_col="pca_features_array"):
    # Éclatement de l'array en k colonnes feat_0, feat_1, ..., feat_{k-1}
    base_cols = [col("path"), col("label")]
    feat_cols = [col(array_col)[i].alias(f"feat_{i}") for i in range(k)]
    df_flat = df_pca.select(*base_cols, *feat_cols)

    # Écriture en un seul fichier CSV via coalesce
    df_flat.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_path)


def export_features_to_parquet(df_features, output_path):
    # Sauvegarde des features 1280 en parquet
    df_features.write.mode("overwrite").parquet(output_path)
