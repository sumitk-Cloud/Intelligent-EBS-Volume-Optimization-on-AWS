
import boto3
import os
import logging
from datetime import datetime, timezone

logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")

table = dynamodb.Table(os.environ["TABLE_NAME"])
topic_arn = os.environ["SNS_TOPIC_ARN"]


def lambda_handler(event, context):

    volume_id = event["VolumeId"]
    status = event["Status"]

    previous_type = event.get("PreviousType", "gp2")
    new_type = "gp3" if status == "SUCCESS" else previous_type

    timestamp = datetime.now(timezone.utc).isoformat()

    table.put_item(
        Item={
            "VolumeId": volume_id,
            "Timestamp": timestamp,
            "PreviousType": previous_type,
            "NewType": new_type,
            "Status": status,
            "Region": event.get("Region", ""),
            "InstanceId": event.get("InstanceId") or "N/A",
            "Size": event.get("Size", 0),
            "Progress": event.get("Progress", 0)
        }
    )

    message = f"""
EBS Volume Optimization Report

Volume ID: {volume_id}
Previous Type: {previous_type}
New Type: {new_type}
Status: {status}
Region: {event.get("Region", "N/A")}
Timestamp: {timestamp}
"""

    sns.publish(
        TopicArn=topic_arn,
        Subject="EBS Volume Optimization Result",
        Message=message
    )

    logger.info(
        "Notification sent for %s",
        volume_id
    )

    return {
        "VolumeId": volume_id,
        "Status": status,
        "AuditLogged": True,
        "NotificationSent": True
    }
