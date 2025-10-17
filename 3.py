from pyspark.sql import SparkSession
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import DecisionTreeClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.ml import Pipeline
spark = SparkSession.builder.appName("FB Live Decision Tree").getOrCreate()
FBLiveTH = spark.read.csv("fb_live_thailand.csv", header=True, inferSchema=True)
status_type_indexer = StringIndexer(
    inputCol="status_type", 
    outputCol="status_type_ind",
    handleInvalid="keep"
)
status_published_indexer = StringIndexer(
    inputCol="status_published", 
    outputCol="status_published_ind",
    handleInvalid="keep"
)
encoder = OneHotEncoder(
    inputCols=["status_type_ind", "status_published_ind"],
    outputCols=["status_type_vec", "status_published_vec"]
)
assembler = VectorAssembler(
    inputCols=["status_type_vec", "status_published_vec"],
    outputCol="features"
)
dt = DecisionTreeClassifier(
    labelCol="status_type_ind", 
    featuresCol="features"
)
pipeline = Pipeline(stages=[status_type_indexer, status_published_indexer, encoder, assembler, dt])
train_data, test_data = FBLiveTH.randomSplit([0.7, 0.3], seed=42)
pipeline_model = pipeline.fit(train_data)
predictions = pipeline_model.transform(test_data)
predictions.select("status_type", "status_published", "status_type_ind", "prediction", "probability").show(5, truncate=False)
evaluator = MulticlassClassificationEvaluator(
    labelCol="status_type_ind", 
    predictionCol="prediction"
)
accuracy = evaluator.evaluate(predictions, {evaluator.metricName: "accuracy"})
precision = evaluator.evaluate(predictions, {evaluator.metricName: "weightedPrecision"})
recall = evaluator.evaluate(predictions, {evaluator.metricName: "weightedRecall"})
f1 = evaluator.evaluate(predictions, {evaluator.metricName: "f1"})
test_error = 1.0 - accuracy
print(f"Accuracy: {accuracy}")
print(f"Precision: {precision}")
print(f"Recall: {recall}")
print(f"F1 Score: {f1}")
print(f"Test Error: {test_error}")
spark.stop()