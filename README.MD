# Intelligent EBS Volume Optimization on AWS

## Project Overview

The **Intelligent EBS Volume Optimization** project automates the identification and conversion of AWS EBS volumes from General Purpose SSD (gp2) to General Purpose SSD (gp3).

The solution uses AWS Lambda and Step Functions to identify eligible volumes, initiate modifications, verify conversion status, and send notifications. DynamoDB stores optimization audit records.

## Objectives

- Identify EBS volumes using the `gp2` volume type.
- Filter volumes using the `AutoConvert=true` tag.
- Automatically convert eligible volumes from gp2 to gp3.
- Verify the modification status.
- Store optimization history in DynamoDB.
- Send email notifications using Amazon SNS.
- Monitor execution using CloudWatch Logs.

## AWS Services Used

| AWS Service | Purpose |
|---|---|
| Amazon EC2 / EBS | Storage volume management |
| AWS Lambda | Automation functions |
| AWS Step Functions | Workflow orchestration |
| Amazon DynamoDB | Audit history storage |
| Amazon SNS | Email notifications |
| Amazon CloudWatch | Logs and monitoring |
| AWS IAM | Roles and permissions |
| Amazon EventBridge Scheduler | Planned daily automation |

## Architecture

```text
       EventBridge Scheduler
       (Scheduled Trigger)
                |
                v
       AWS Step Functions
                |
                v
        EBSVolumeScanner
                |
        Find gp2 Volumes
        AutoConvert=true
                |
                v
        EBSVolumeStarter
                |
        Modify gp2 to gp3
                |
                v
       Wait Before Verification
                |
                v
       EBSVolumeVerifier
                |
         Check Status
                |
          SUCCESS?
                |
                v
        EBSVolumeNotifier
                |
          +-----+-----+
          |           |
          v           v
      DynamoDB       SNS
     Audit Logs   Email Alert

       CloudWatch Logs
       (Monitoring)
```
### Architecture Diagram

![digram](architecture/img1.png)

## Lambda Functions

### 1. EBSVolumeScanner
- Scans available EBS volumes.
- Identifies gp2 volumes.
- Checks the `AutoConvert=true` tag.
- Returns eligible volume information.

### 2. EBSVolumeStarter
- Receives the EBS Volume ID.
- Validates the volume type and tag.
- Initiates gp2-to-gp3 modification using `ModifyVolume`.

### 3. EBSVolumeVerifier
- Checks the current volume type.
- Monitors modification progress.
- Returns SUCCESS, IN_PROGRESS, or FAILED.

### 4. EBSVolumeNotifier
- Saves optimization details in DynamoDB.
- Sends email notifications through SNS.
- Returns notification and audit status.

## Step Functions Workflow

The workflow consists of the following states:

1. ScanVolumes
2. ProcessVolumes
3. StartModification
4. WaitBeforeVerification
5. VerifyModification
6. CheckStatus
7. Notify

The Map state allows multiple eligible volumes to be processed with controlled concurrency.

## DynamoDB Configuration

**Table name:** `EBSOptimizationLogs`

| Attribute | Description |
|---|---|
| VolumeId | Partition key |
| Timestamp | Sort key |
| PreviousType | Original volume type |
| NewType | Updated volume type |
| Status | Optimization result |
| Region | AWS region |
| InstanceId | Attached EC2 instance |
| Size | Volume size |
| Progress | Modification progress |

## SNS Notification

Amazon SNS sends an email report containing:

- Volume ID
- Previous volume type
- New volume type
- Optimization status
- AWS region
- Timestamp

## IAM Security

IAM roles provide least-privilege access for the automation components.

Required permissions include:
- EC2: DescribeVolumes
- EC2: DescribeVolumesModifications
- EC2: ModifyVolume
- Lambda: InvokeFunction
- DynamoDB: PutItem
- SNS: Publish
- CloudWatch Logs permissions


## screenshots
### EBS Volume Details
![EBS Volume Details](screenshots/img1.png)

### Lambda Functions
![Lambda Functions](screenshots/img4.png)

### Step Functions Workflow
![Step Functions Workflow](screenshots/img2.png)

### Verification Output
![Verification Output](screenshots/img6.png)

### DynamoDB Audit Record
![DynamoDB Audit Record](screenshots/img8.png)

### SNS Email Notification
![SNS Email Notification](screenshots/img3.jpeg)

### CloudWatch Logs
![CloudWatch Logs](screenshots/img9.png)

### EventBridge Scheduler
![EventBridge Scheduler](screenshots/img7.png)

## Testing and Results
The project was tested using a tagged EBS test volume.

**Test configuration:**
- AWS Region: Mumbai (`ap-south-1`)
- Volume size: 10 GiB
- Initial volume type: gp2
- Target volume type: gp3
- Tag: `AutoConvert=true`

**Observed results:**
- Eligible volume detected.
- Modification initiated successfully.
- EBS volume type changed to gp3.
- Verification returned SUCCESS.
- Step Functions execution completed successfully.
- SNS email notification was previously tested successfully.

## Benefits

- Automates EBS storage optimization.
- Reduces manual administration.
- Provides centralized audit history.
- Improves visibility through notifications and logs.
- Supports controlled processing of multiple volumes.

## Future Enhancements

- Configure EventBridge Scheduler for daily execution.
- Add maximum verification retries and failure handling.
- Implement CloudWatch alarms and dashboards.
- Generate cost-saving reports.
- Add support for additional EBS volume types.

## Skills Demonstrated

AWS | EC2 | EBS | Lambda | Step Functions | DynamoDB | SNS | IAM | CloudWatch | Python | Serverless Automation

## Conclusion

This project demonstrates an automated AWS storage optimization workflow using serverless services. It identifies opted-in gp2 volumes, converts them to gp3, verifies the modification, records audit information, and sends notifications.