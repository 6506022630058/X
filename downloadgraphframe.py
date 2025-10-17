import tempfile
from pathlib import Path
from pyspark.sql import SparkSession
spark = SparkSession.builder \
    .appName("GraphFrames Downloader") \
    .master("local[*]") \
    .config("spark.driver.bindAddress", "127.0.0.1") \
    .config("spark.driver.host", "127.0.0.1") \
    .config("spark.jars.packages", "graphframes:graphframes:0.8.3-spark3.5-s_2.12") \
    .config("spark.ui.enabled", "false") \
    .getOrCreate()
spark.stop()