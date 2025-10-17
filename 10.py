import os
import sys
import tempfile
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql.functions import desc, col, lit
import pandas as pd
APP_NAME = "Graph Analysis Airline Routes"
def _safe_checkpoint_dir() -> str:
    cp_dir = Path(tempfile.mkdtemp(prefix="spark_checkpoints_"))
    return str(cp_dir)
print("=== GRAPHFRAME ANALYSIS - AIRLINE ROUTES ===")
print("=== Preparing Spark environment ===")
print("Info: Downloading GraphFrames from Maven Central...")
spark = SparkSession.builder \
    .appName(APP_NAME) \
    .master("local[*]") \
    .config("spark.driver.bindAddress", "127.0.0.1") \
    .config("spark.driver.host", "127.0.0.1") \
    .config("spark.jars.packages", "graphframes:graphframes:0.8.3-spark3.5-s_2.12") \
    .config("spark.ui.enabled", "false") \
    .config("spark.sql.shuffle.partitions", "4") \
    .config("spark.driver.memory", "2g") \
    .getOrCreate()
print("Info: GraphFrames loaded successfully from Maven Central")
from graphframes import GraphFrame
spark.sparkContext.setCheckpointDir(_safe_checkpoint_dir())
print("\nLoading airline routes data...")
routes_df = spark.read.option("header", True).csv("airline_routes.csv")
routes_df.show()
source_vertices = routes_df.select(col("source_airport").alias("id")).distinct()
dest_vertices = routes_df.select(col("destination_airport").alias("id")).distinct()
vertices_df = source_vertices.union(dest_vertices).distinct()
edges_df = routes_df.withColumnRenamed("source_airport", "src") \
    .withColumnRenamed("destination_airport", "dst")
vertices_df.show()
edges_df.show()
graph = GraphFrame(vertices_df, edges_df)
print("Number of vertices:", graph.vertices.count())
print("Number of edges:", graph.edges.count())
grouped_edges = graph.edges.groupBy("src", "dst") \
    .count() \
    .filter(col("count") > 5) \
    .orderBy(desc("count")) \
    .withColumn("source_color", lit("#3358FF")) \
    .withColumn("destination_color", lit("#FF3F33"))
grouped_edges.show()
print("Converting Spark DataFrame to Pandas and saving as CSV...")
pandas_df = grouped_edges.toPandas()
output_file = "grouped_edges_output.csv"
if os.path.exists(output_file):
        os.remove(output_file)
        print(f"Removed existing {output_file}")
output_file = f"airline_routes_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
pandas_df.to_csv(output_file, index=False)
print(f"CSV file '{output_file}' written successfully using Pandas!")
print(f"File contains {len(pandas_df)} rows")
print(f"Output columns: {list(pandas_df.columns)}")
spark.stop()