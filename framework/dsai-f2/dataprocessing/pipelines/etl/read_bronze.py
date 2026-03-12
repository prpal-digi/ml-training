# read_bronze.py
import os, sys
sys.setrecursionlimit(10000)
if os.name == 'nt':
    hadoop_dir = os.path.join(os.getcwd(), "hadoop")
    os.environ['HADOOP_HOME'] = hadoop_dir
    os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'

from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("BronzeExplorer") \
    .config("spark.jars.packages",
            "io.delta:delta-spark_2.12:3.1.0,"
            "org.apache.hadoop:hadoop-aws:3.3.4,"
            "com.amazonaws:aws-java-sdk-bundle:1.12.262") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
    .config("spark.hadoop.fs.s3a.endpoint",              "http://localhost:9878") \
    .config("spark.hadoop.fs.s3a.access.key",            "ozone_access") \
    .config("spark.hadoop.fs.s3a.secret.key",            "ozone_secret") \
    .config("spark.hadoop.fs.s3a.path.style.access",     "true") \
    .config("spark.hadoop.fs.s3a.impl",                  "org.apache.hadoop.fs.s3a.S3AFileSystem") \
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled","false") \
    .config("spark.hadoop.fs.s3a.multiobjectdelete.enable", "false") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

print("\n" + "="*60)
print("📦 BRONZE LAYER — s3a://bronze/orders")
print("="*60)

df = spark.read.format("delta").load("s3a://bronze/orders")

print(f"\n📊 Total rows : {df.count()}")
print(f"📋 Schema     : {df.schema.simpleString()}\n")
df.show(20, truncate=False)

print("\n📜 Delta History (audit trail):")
from delta.tables import DeltaTable
dt = DeltaTable.forPath(spark, "s3a://bronze/orders")
dt.history().select("version","timestamp","operation","operationParameters") \
  .show(10, truncate=False)

print("\n📁 Partitions:")
df.select("ingestion_date").distinct().orderBy("ingestion_date").show()

spark.stop()