from pyspark.sql import SparkSession
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml import Pipeline
from pyspark.sql.functions import col, desc
from pyspark.sql.types import IntegerType
import seaborn as sns
import matplotlib.pyplot as plt
spark = SparkSession.builder.appName("FB Live Linear Regression").getOrCreate()
FBLiveTH = spark.read.csv("fb_live_thailand.csv", header=True, inferSchema=True)
num_reactions_indexer = StringIndexer(inputCol="num_reactions", outputCol="num_reactions_ind", handleInvalid="keep")
num_loves_indexer = StringIndexer(inputCol="num_loves", outputCol="num_loves_ind", handleInvalid="keep")
FBLiveTH = num_reactions_indexer.fit(FBLiveTH).transform(FBLiveTH)
FBLiveTH = num_loves_indexer.fit(FBLiveTH).transform(FBLiveTH)
assembler = VectorAssembler(
    inputCols=["num_reactions_ind", "num_loves_ind"],
    outputCol="features"
)
lr = LinearRegression(
    labelCol="num_loves_ind",
    featuresCol="features"
).setMaxIter(10).setRegParam(0.3).setElasticNetParam(0.8)
pipeline = Pipeline(stages=[assembler, lr])
train_data, test_data = FBLiveTH.randomSplit([0.7, 0.3], seed=42)
pipeline_model = pipeline.fit(train_data)
predictions = pipeline_model.transform(test_data)
predictions.select("num_reactions", "num_loves", "num_reactions_ind", "num_loves_ind", "prediction").show(5)
evaluator = RegressionEvaluator(labelCol="num_loves_ind", predictionCol="prediction")
mse = evaluator.setMetricName("mse").evaluate(predictions)
r2 = evaluator.setMetricName("r2").evaluate(predictions)
print(f"Mean Squared Error (MSE): {mse}")
print(f"R2: {r2}")
plot_data = predictions.select(
    col("num_loves").cast(IntegerType()),
    col("prediction").cast(IntegerType())
).orderBy(desc("prediction"))
plot_pd = plot_data.toPandas()
sns.lmplot(x="num_loves", y="prediction", data=plot_pd, fit_reg=True)
plt.xlabel("Actual num_loves")
plt.ylabel("Predicted num_loves")
plt.title("Linear Regression: Actual vs Predicted num_loves")
plt.show()
spark.stop()