from pyspark.sql.functions import element_at, split


def load_images(spark, path):
    # Lecture binaire récursive des jpg
    images = (
        spark.read.format("binaryFile")
        .option("pathGlobFilter", "*.jpg")
        .option("recursiveFileLookup", "true")
        .load(path)
    )
    # Extraction du label depuis le dossier parent
    images = images.withColumn("label", element_at(split(images["path"], "/"), -2))
    return images
