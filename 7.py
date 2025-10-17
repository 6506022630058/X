from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql.functions import col, count, avg, desc
import logging
import pandas as pd
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)
def create_spark_session():
    """Create and configure Spark session"""
    return SparkSession.builder \
        .appName("BookRecommendationSystem2") \
        .master("local[*]") \
        .config("spark.sql.shuffle.partitions", "10") \
        .getOrCreate()
def main():
    USER_COL = "user_id"
    ITEM_COL = "book_id"
    RATING_COL = "rating"
    try:
        spark = create_spark_session()
        spark.sparkContext.setLogLevel("WARN")
        logger.info("Loading dataset...")
        ratings_df = spark.read.csv('book_ratings.csv', header=True, inferSchema=True)
        ratings_df.cache()
        als = ALS(
            maxIter=10,
            regParam=0.1,
            rank=50,
            userCol=USER_COL,
            itemCol=ITEM_COL,
            ratingCol=RATING_COL,
            coldStartStrategy="drop"
        )
        train, test = ratings_df.randomSplit([0.8, 0.2], seed=42)
        logger.info("Training ALS model...")
        model = als.fit(train)
        predictions = model.transform(test)
        evaluator = RegressionEvaluator(
            metricName="rmse",
            labelCol=RATING_COL,
            predictionCol="prediction"
        )
        rmse = evaluator.evaluate(predictions)
        logger.info(f"\nModel Evaluation:")
        logger.info(f"Root Mean Square Error (RMSE) = {rmse:.4f}")
        logger.info("\nDataFrame 1: Top 20 Most Active Users")
        df1 = ratings_df.groupBy(USER_COL).agg(
            count(RATING_COL).alias("total_ratings"),
            avg(RATING_COL).alias("avg_rating")
        ).orderBy(desc("total_ratings"))
        logger.info("\nTop 20 Most Active Users:")
        df1.show(20, truncate=False)
        logger.info("\nDataFrame 2: Top 20 Most Rated Books")
        df2 = ratings_df.groupBy(ITEM_COL).agg(
            count(RATING_COL).alias("total_ratings"),
            avg(RATING_COL).alias("avg_rating")
        ).orderBy(desc("total_ratings"))
        
        logger.info("\nTop 20 Most Rated Books:")
        df2.show(20, truncate=False)
        logger.info("\nDataFrame 3: Rating Distribution Analysis")
        df3 = ratings_df.groupBy(RATING_COL).agg(
            count("*").alias("count"),
        ).orderBy(RATING_COL)
        total_ratings = ratings_df.count()
        df3 = df3.withColumn(
            "percentage", 
            (col("count") / total_ratings * 100)
        )
        logger.info("\nRating Distribution:")
        df3.show(truncate=False)
        logger.info("\nSummary of Results:")
        logger.info(f"1. Model RMSE: {rmse:.4f}")
        logger.info(f"2. Total number of users: {df1.count()}")
        logger.info(f"3. Total number of books: {df2.count()}")
        logger.info(f"4. Total number of ratings: {total_ratings}")
        most_common_rating = df3.orderBy(desc("count")).first()
        logger.info(f"5. Most common rating: {most_common_rating['rating']} "
                   f"(Count: {most_common_rating['count']}, "
                   f"Percentage: {most_common_rating['percentage']:.2f}%)")
    except Exception as e:
        logger.error(f"Error in recommendation system: {str(e)}")
        raise e
    finally:
        if 'spark' in locals():
            spark.stop()
            logger.info("\nSpark session stopped")
if __name__ == "__main__":
    main()