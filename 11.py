from pyspark.sql import SparkSession
from pyspark.sql.types import IntegerType
from pyspark.sql.functions import *
from pyspark.ml.feature import HashingTF, Tokenizer, StopWordsRemover
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
spark = SparkSession.builder \
    .appName("Text Analysis Reviews") \
    .config("spark.hadoop.io.native.lib.available", "false") \
    .config("spark.sql.adaptive.enabled", "false") \
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
    .getOrCreate()
reviews_df = spark.read.option("header", True).csv("reviews_rated.csv")
processed_df = reviews_df.select(
    trim(col("Review Text")).alias("review_text"),
    col("Rating").cast(IntegerType()).alias("rating")
).filter(col("review_text").isNotNull() & col("rating").isNotNull())
processed_df.show()
tokenizer = Tokenizer(inputCol="review_text", outputCol="review_text_words")
stop_word_remover = StopWordsRemover(inputCol=tokenizer.getOutputCol(), outputCol="meaningful_words")
hashing_tf = HashingTF(inputCol=stop_word_remover.getOutputCol(), outputCol="features")
pipeline = Pipeline(stages=[tokenizer, stop_word_remover, hashing_tf])
train_data, test_data = processed_df.randomSplit([0.7, 0.3], seed=42)
train_data.show()
pipeline_model = pipeline.fit(train_data)
train_transformed = pipeline_model.transform(train_data)
test_transformed = pipeline_model.transform(test_data)
lr = LogisticRegression(featuresCol="features", labelCol="rating")
lr_model = lr.fit(train_transformed)
predictions = lr_model.transform(test_transformed)
predictions.select("meaningful_words", "rating", "prediction").show(truncate=False)
evaluator = MulticlassClassificationEvaluator(labelCol="rating", predictionCol="prediction", metricName="accuracy")
accuracy = evaluator.evaluate(predictions)
print(f"Accuracy: {accuracy}")
spark.stop()