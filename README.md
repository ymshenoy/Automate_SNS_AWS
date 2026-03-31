# S3 → Lambda → Glue → EventBridge → SNS ETL Pipeline

## Overview

This project demonstrates a **serverless ETL pipeline** on AWS that processes CSV files uploaded to S3. The pipeline automatically:

1. Detects new CSV files in S3 (`extract` folder)  
2. Triggers a Lambda function  
3. Executes a Glue ETL job to drop duplicates and store processed data (`load` folder)  
4. Updates AWS Glue Data Catalog  
5. Sends status notifications via EventBridge → SNS and logs to CloudWatch

This architecture showcases **serverless automation, data catalog integration, and event-driven notifications**.

---

## Architecture Diagram

```text
S3 Bucket
├── extract/  <-- Upload CSV files here
└── load/     <-- Processed CSV output

Flow:

S3 (extract/) 
   ↓ [S3 PUT Event]
Lambda Function (Orchestration via IAM Role)
   ↓
Glue ETL Job
   - Reads CSV from S3
   - Drops duplicates
   - Writes output to S3 (single file)
   - Updates Glue Data Catalog
   ↓
EventBridge Rule
   - Triggered by Glue Job state change
   - Default bus or custom event pattern
   ↓
SNS Topic (email subscription)
CloudWatch Log Group
```

---

## Components

### 1. **S3 Bucket**
- Folder `extract/` → upload raw CSV files  
- Folder `load/` → processed CSV files output  
- Trigger: **S3 PUT event** triggers Lambda  

### 2. **Lambda Function**
- Reads S3 event details  
- Calls Glue ETL job via `boto3`  
- IAM Role must allow:
  - `glue:StartJobRun`
  - `s3:GetObject` / `s3:PutObject`
  - `logs:CreateLogGroup` / `logs:CreateLogStream` / `logs:PutLogEvents`

### 3. **Glue ETL Job**
- Input: CSV files from S3 `extract/`  
- Transformations:
  - Drop duplicates  
  - Flatten CSV if needed  
- Output: CSV file in `load/` folder **(single file)**  
- Stores schema in **Glue Data Catalog**  
- IAM Role must allow:
  - `glue:GetTable` / `glue:UpdateTable` / `glue:CreateTable`  
  - `s3:GetObject` / `s3:PutObject`  

---

### 4. **EventBridge**
- Default bus / custom event pattern  
- Trigger: Glue Job state change (`SUCCEEDED` / `FAILED`)  
- Targets:
  - **SNS Topic** → email notifications  
  - **CloudWatch Log Group** → logging  
- Assign **separate IAM roles** for EventBridge rule

---

### 5. **SNS**
- Topic created for Glue job notifications  
- Subscription:
  - Protocol: Email  
  - Enter your email for notifications  
- Confirm subscription from email inbox  

---

## Example Workflow

1. Upload `sales.csv` to `s3://your-bucket/extract/`  
2. Lambda automatically triggers Glue job  
3. Glue reads the CSV, drops duplicates, writes processed CSV to `s3://your-bucket/load/`  
4. Glue updates the Data Catalog table `project_etl_table`  
5. EventBridge detects Glue job completion  
6. SNS sends notification email  
7. CloudWatch logs store Glue job execution logs  

---

## Folder Structure

```text
etl-pipeline/
├── lambda/
│   └── lambda_function.py
├── glue/
│   └── glue_job_script.py
├── athena/
│   └── sql_script
├── eventbridge/
│   └── event_pattern
├── README.md
└── .gitignore
```

---

## IAM Roles Summary

| Component | Required IAM Permissions                                                                             |
|-----------|------------------------------------------------------------------------------------------------------|
| Lambda    | glue:StartJobRun, s3:GetObject, s3:PutObject, logs:PutLogEvents          (activate_s3-role-bx3jskud) | 
| Glue Job  | s3:GetObject, s3:PutObject, glue:GetTable, glue:UpdateTable, glue:CreateTable (s3_glue_s3_acivate)   | 
| EventBridge → SNS | sns:Publish/ logs:PutLogEvents       (Amazon_EventBridge_Invoke_Sns_for_glue_status_rule)    | 

---

## Getting Started

1. Create an S3 bucket with folders `extract/` and `load/`.  
2. Upload CSV file to `extract/`.  
3. Deploy Lambda function with proper IAM role and S3 trigger and an lambda function that complete the glue job trigger 
4. Configure Glue ETL job:
   - Input path: `extract/`  
   - Output path: `load/`  
   - Format: CSV, coalesce to 1 file  
   - Update Glue Data Catalog  
   - use an IAM role for glue eetl job, which has access to S3, glue and eventbridge too.
   - Set the Delay Notification as 1 , since glue too has to send status to eventbridge
5. Create EventBridge rule:
   - Trigger on Glue job state change  
   - Event pattern for glue state change
   - Target: SNS topic + CloudWatch Log Group  
6. Create SNS topic and subscription (email).  
7. Upload test CSV → check `load/` folder, Data Catalog, SNS notifications, and CloudWatch logs.  

---

## Author

Madhavi Shenoy | Data Engineering Portfolio

---

## Notes

- **Single CSV file** is achieved by using `coalesce(1)` in Glue script  
- Event-driven architecture ensures **automation without manual intervention**  
- Logging via CloudWatch allows **monitoring and debugging**  
- Notifications via SNS ensures **you always know job status**  
