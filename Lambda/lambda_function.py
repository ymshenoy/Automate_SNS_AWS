import json
import boto3
import os

glue = boto3.client('glue')


def lambda_handler(event, context):
    job_name = "s3-glue-s3"

    try:
        response = glue.start_job_run(
            JobName=job_name)

        print("Glue job started:", response['JobRunId'])

        return {
            'statusCode': 200,
            'body': json.dumps('Glue job triggered successfully!')
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': f"Error starting Glue job: {str(e)}"
        }