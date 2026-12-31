
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ec2 = boto3.client("ec2")


def lambda_handler(event, context):

    volume_id = event["VolumeId"]

    volume_response = ec2.describe_volumes(
        VolumeIds=[volume_id]
    )

    current_type = volume_response["Volumes"][0]["VolumeType"]

    response = ec2.describe_volumes_modifications(
        VolumeIds=[volume_id]
    )

    modifications = response.get("VolumesModifications", [])

    if not modifications:

        if current_type == "gp3":
            return {
                "VolumeId": volume_id,
                "Status": "SUCCESS",
                "Progress": 100
            }

        return {
            "VolumeId": volume_id,
            "Status": "FAILED",
            "Progress": 0
        }

    modification = modifications[0]

    status = modification["ModificationState"]

    if status == "completed" and current_type == "gp3":
        result = "SUCCESS"

    elif status in ["modifying", "optimizing"]:
        result = "IN_PROGRESS"

    else:
        result = "FAILED"

    logger.info(
        "Volume %s status: %s",
        volume_id,
        result
    )

    return {
        "VolumeId": volume_id,
        "Status": result,
        "Progress": modification.get("Progress", 0)
    }
