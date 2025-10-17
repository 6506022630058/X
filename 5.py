from pyspark.sql import SparkSession
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.regression import DecisionTreeRegressor
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml import Pipeline
spark = SparkSession.builder.appName("FB Live Decision Tree Regression").getOrCreate()
FBLiveTH = spark.read.csv("fb_live_thailand.csv", header=True, inferSchema=True)
num_reactions_indexer = StringIndexer(
    inputCol="num_reactions", outputCol="num_reactions_ind", handleInvalid="keep"
)
num_loves_indexer = StringIndexer(
    inputCol="num_loves", outputCol="num_loves_ind", handleInvalid="keep"
)
encoder = OneHotEncoder(
    inputCols=["num_reactions_ind", "num_loves_ind"],
    outputCols=["num_reactions_vec", "num_loves_vec"]
)
assembler = VectorAssembler(
    inputCols=["num_reactions_vec", "num_loves_vec"], outputCol="features"
)
dt = DecisionTreeRegressor(
    labelCol="num_loves_ind", featuresCol="features"
)
pipeline = Pipeline(stages=[num_reactions_indexer, num_loves_indexer, encoder, assembler])
pipeline_model = pipeline.fit(FBLiveTH)
dataset = pipeline_model.transform(FBLiveTH)
train_data, test_data = dataset.randomSplit([0.7, 0.3], seed=42)
dt_model = dt.fit(train_data)
predictions = dt_model.transform(test_data)
predictions.select("num_reactions", "num_loves", "num_loves_ind", "prediction").show(5, truncate=False)
evaluator = RegressionEvaluator(
    labelCol="num_loves_ind", predictionCol="prediction"
)
r2 = evaluator.setMetricName("r2").evaluate(predictions)
print(f"R2: {r2}")
spark.stop()