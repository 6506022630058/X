from pyspark.sql import SparkSession
from pyspark import SparkContext
from pyspark.ml.fpm import FPGrowth
from pyspark.sql.functions import collect_set
spark = SparkSession.builder \
    .appName("Association Rules Analysis") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
sc = spark.sparkContext
print("=== ASSOCIATION RULE MINING ANALYSIS ===")
df = spark.read.csv("groceries_data.csv", header=True, inferSchema=True)
print("\n1. Original data:")
df.show(5)
basket_df = df.groupBy("Member_number").agg(collect_set("itemDescription").alias("basket"))
print("\n2. Grouped data with baskets:")
basket_df.show(5, truncate=False)
fp = FPGrowth(minSupport=0.01, minConfidence=0.6, itemsCol='basket', predictionCol='prediction')
model = fp.fit(basket_df)
print("\n3. Frequent Itemsets:")
frequent_items = model.freqItemsets
frequent_items.show(10, truncate=False)
print("\n4. Association Rules (confidence > 0.6):")
filtered_rules = model.associationRules.filter(model.associationRules.confidence > 0.6)
filtered_rules.show(10, truncate=False)
prediction_data = [
    (['vegetable juice', 'frozen fruits', 'packaged fruit'],),
    (['mayonnaise', 'butter', 'buns'],)
]
prediction_rdd = sc.parallelize(prediction_data)
prediction_df = spark.createDataFrame(prediction_rdd, ['basket'])
print("\n5. Prediction Input Data Structure:")
prediction_df.show(truncate=False)
print("\n Key Insights:")
print(f"   - Total frequent itemsets generated: {frequent_items.count()}")
print(f"   - Association rules with confidence > 0.6: {filtered_rules.count()}")
print("\n Analysis completed successfully!")
spark.stop()