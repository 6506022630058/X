import os
import sys
import tempfile
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql.functions import desc, col, lit
APP_NAME = "Graph Analysis Airline Routes"
def _safe_checkpoint_dir() -> str:
    cp_dir = Path(tempfile.mkdtemp(prefix="spark_checkpoints_"))
    return str(cp_dir)
print("=== GRAPHFRAME ANALYSIS ===")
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
print("\nCreating vertices and edges DataFrames...")
vertices = spark.createDataFrame([
    ("Alice", 45),
    ("Jacob", 43),
    ("Roy", 21),
    ("Ryan", 49),
    ("Emily", 24),
    ("Sheldon", 52)
], ["id", "age"])
edges = spark.createDataFrame([
    ("Sheldon", "Alice", "Sister"),
    ("Alice", "Jacob", "Husband"),
    ("Emily", "Jacob", "Father"),
    ("Ryan", "Alice", "Friend"),
    ("Alice", "Emily", "Daughter"),
    ("Alice", "Roy", "Son"),
    ("Jacob", "Roy", "Son")
], ["src", "dst", "relation"])
print("Vertices:")
vertices.show()
print("Edges:")
edges.show()
g = GraphFrame(vertices, edges)
spark.sparkContext.setCheckpointDir(_safe_checkpoint_dir())
print("\n GraphFrame created successfully!")
print("\n=== Group and order edges ===")
g.edges.groupBy("src", "dst").count().orderBy(desc("count")).show(5)
print("\n=== Filter GraphFrame (e.g., where src or dst = 'Alice') ===")
g.edges.where("src = 'Alice' OR dst = 'Alice'").show()
print("\n=== Subgraph Creation ===")
family_edges = g.edges.where("relation = 'Son' OR relation = 'Daughter'")
subgraph = GraphFrame(g.vertices, family_edges)
print("Family Subgraph (Son/Daughter relationships):")
subgraph.edges.show()
print("\n=== Motif Finding ===")
motifs = g.find("(a)-[ab]->(b)")
print("All motifs (a connected to b):")
motifs.show()
print("Filter motifs for family relations:")
motifs.filter("ab.relation = 'Son' OR ab.relation = 'Daughter'").show()
print("\n=== PageRank ===")
ranks = g.pageRank(resetProbability=0.15, maxIter=5)
print("Top 5 nodes by PageRank value:")
ranks.vertices.orderBy(desc("pagerank")).show(5)
print("\n=== In-Degree / Out-Degree ===")
print("In-Degrees:")
g.inDegrees.orderBy(desc("inDegree")).show()
print("Out-Degrees:")
g.outDegrees.orderBy(desc("outDegree")).show()
print("\n=== Connected Components ===")
cc = g.connectedComponents()
print("Connected Components:")
cc.show()
scc = g.stronglyConnectedComponents(maxIter=5)
print("Strongly Connected Components:")
scc.show()
print("\n=== Breadth-First Search (BFS) ===")
bfs_result = g.bfs(fromExpr="id = 'Alice'", toExpr="id = 'Roy'", maxPathLength=3)
bfs_result.show()
print("\n GRAPH SUMMARY:")
print(f"Vertices count: {vertices.count()}")
print(f"Edges count: {edges.count()}")
print("\n Analysis complete!")
spark.stop()