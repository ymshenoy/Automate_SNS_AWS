import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsgluedq.transforms import EvaluateDataQuality
from awsglue.dynamicframe import DynamicFrame
from pyspark.sql import functions as SqlFuncs

args = getResolvedOptions(sys.argv, ['JOB_NAME'])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# Default ruleset used by all target nodes with data quality enabled
DEFAULT_DATA_QUALITY_RULESET = """
    Rules = [
        ColumnCount > 0
    ]
"""

# Script generated for node Amazon S3
AmazonS3_node1774865467528 = glueContext.create_dynamic_frame.from_options(format_options={"quoteChar": "\"", "withHeader": True, "separator": ",", "optimizePerformance": False}, connection_type="s3", format="csv", connection_options={"paths": ["s3://email-etl-project/extract/"], "recurse": True}, transformation_ctx="AmazonS3_node1774865467528")

# Script generated for node Drop Duplicates
DropDuplicates_node1774866015568 =  DynamicFrame.fromDF(AmazonS3_node1774865467528.toDF().dropDuplicates(), glueContext, "DropDuplicates_node1774866015568")

# Script generated for node Amazon S3
EvaluateDataQuality().process_rows(frame=DropDuplicates_node1774866015568, ruleset=DEFAULT_DATA_QUALITY_RULESET, publishing_options={"dataQualityEvaluationContext": "EvaluateDataQuality_node1774865880484", "enableDataQualityResultsPublishing": True}, additional_options={"dataQualityResultsPublishing.strategy": "BEST_EFFORT", "observations.scope": "ALL"})
if (DropDuplicates_node1774866015568.count() >= 1):
   DropDuplicates_node1774866015568 = DropDuplicates_node1774866015568.coalesce(1)
AmazonS3_node1774866049884 = glueContext.getSink(path="s3://email-etl-project/load/", connection_type="s3", updateBehavior="LOG", partitionKeys=[], enableUpdateCatalog=True, transformation_ctx="AmazonS3_node1774866049884")
AmazonS3_node1774866049884.setCatalogInfo(catalogDatabase="project2_etl_s3_glue_s3",catalogTableName="output_project2")
AmazonS3_node1774866049884.setFormat("csv")
AmazonS3_node1774866049884.writeFrame(DropDuplicates_node1774866015568)
job.commit()