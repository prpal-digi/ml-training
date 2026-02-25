import sys
import os
import logging

# Add project root AND libs/common to path so imports work
# Supports 'from common.x' AND 'from core.x'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from common.engine.implementations.spark.spark_engine import SparkEngine
from pyspark.sql import SparkSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SparkValidation")

def validate_spark():
    logger.info("🚀 Starting Spark Validation...")
    
    logger.info(f"🐍 Python Version: {sys.version}")
    
    # Path to the config file created by the user
    config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../config/engine/spark_config.yml"))
    
    if not os.path.exists(config_path):
        logger.error(f"❌ Config file not found at {config_path}")
        return

    try:
        # 1. Initialize Engine
        engine = SparkEngine(config_path=config_path)
        engine.initialize()
        session: SparkSession = engine._session
        
        logger.info(f"✅ Spark Session Created: Version {session.version}")
        
        # 2. Verify Configuration
        conf = session.conf
        extensions = conf.get("spark.sql.extensions", "")
        catalog = conf.get("spark.sql.catalog.spark_catalog", "")
        packages = conf.get("spark.jars.packages", "")
        
        logger.info(f"🔍 Active Configuration:")
        logger.info(f"   - App Name: {conf.get('spark.app.name')}")
        logger.info(f"   - Master: {conf.get('spark.master')}")
        logger.info(f"   - Extensions: {extensions}")
        logger.info(f"   - Catalog: {catalog}")
        logger.info(f"   - Packages: {packages}")
        
        # 3. Validation Logic
        failures = []
        
        # Check Delta
        if "io.delta.sql.DeltaSparkSessionExtension" not in extensions:
            failures.append("❌ Delta Extensions NOT active")
        else:
            logger.info("✅ Delta Extensions Active")
            
        if "org.apache.spark.sql.delta.catalog.DeltaCatalog" not in catalog:
            failures.append("❌ Delta Catalog NOT configured")
        else:
            logger.info("✅ Delta Catalog Configured")
            
        # Check Packages
        if "delta" not in packages:
             failures.append("❌ Delta JARs missing from packages")
        if "kafka" not in packages:
             failures.append("❌ Kafka JARs missing from packages")
        if "hadoop-aws" not in packages:
             failures.append("❌ Hadoop-AWS JARs missing from packages")
             
        # 4. Functional Test: Create Delta Table
        logger.info("🧪 running Functional Test: Create Delta Table...")
        try:
            # Drop if exists
            session.sql("DROP TABLE IF EXISTS validation_test")
            
            # Create simple DF with explicit schema to avoid inference/serialization recursion issues
            from pyspark.sql.types import StructType, StructField, IntegerType, StringType
            schema = StructType([
                StructField("id", IntegerType(), True),
                StructField("status", StringType(), True)
            ])
            data = [(1, "valid"), (2, "check")]
            df = session.createDataFrame(data, schema=schema)
            df.show()
            # Write as Delta
            # using a temp path to avoid messing with real data
            temp_path = "/tmp/delta_validation"
            df.write.format("delta").mode("overwrite").save(temp_path)
            
            # Read back
            df_read = session.read.format("delta").load(temp_path)
            count = df_read.count()
            
            if count == 2:
                logger.info("✅ Delta Lake Write/Read SUCCESS")
            else:
                failures.append(f"❌ Delta Read count mismatch: {count} != 2")
                
        except Exception as e:
            failures.append(f"❌ Delta Functional Test FAILED: {str(e)}")
            
        # 5. Summary
        if failures:
            logger.error("🛑 Validation Failed with errors:")
            for f in failures:
                logger.error(f"  {f}")
            sys.exit(1)
        else:
            logger.info("🎉 ALL CHECKS PASSED: Spark Infrastructure is Production-Ready!")
            
    except Exception as e:
        error_msg = str(e)
        if "winutils.exe" in error_msg or "HADOOP_HOME" in error_msg:
            logger.error("🛑 CRITICAL: Missing Hadoop Dependencies on Windows")
            logger.error("   Spark on Windows requires 'winutils.exe' to function.")
            logger.error("   Please follow these steps:")
            logger.error("   1. Download 'winutils.exe' for Hadoop 3.3.0+")
            logger.error("      (Search for 'cdarlint/winutils' on GitHub)")
            logger.error(f"   2. Place it in: {os.path.join(os.getcwd(), 'hadoop', 'bin', 'winutils.exe')}")
            logger.error("      (Use the dummy folder I created for you)")
            logger.error("   3. Rerun this script.")
        else:
            logger.error(f"❌ specific Error during validation: {e}")
            import traceback
            traceback.print_exc()
        sys.exit(1)
    finally:
        if 'engine' in locals():
            engine.stop()

if __name__ == "__main__":
    validate_spark()
