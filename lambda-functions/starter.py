
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ec2 = boto3.client("ec2")


def lambda_handler(event, context):

    volume_id = event["VolumeId"]

    logger.info("Starting modification for %s", volume_id)

    response = ec2.describe_volumes(
        VolumeIds=[volume_id]
    )

    volume = response["Volumes"][0]

    tags = {
        t["Key"]: t["Value"]
        for t in volume.get("Tags", [])
    }

    if volume["VolumeType"] != "gp2":
        raise ValueError("Volume is no longer gp2")

    if tags.get("AutoConvert", "").lower() != "true":
        raise PermissionError("Volume is not opted in")

    previous = ec2.describe_volumes_modifications(
        VolumeIds=[volume_id]
    )

    for modification in previous.get("VolumesModifications", []):

        state = modification["ModificationState"]

        if state in ["modifying", "optimizing"]:
            raise RuntimeError(
                "Previous volume modification is still running"
            )

    result = ec2.modify_volume(
        VolumeId=volume_id,
        VolumeType="gp3"
    )

    logger.info(
        "Modification requested for %s", volume_id
    )

    return {
        "VolumeId": volume_id,
        "Status": result["VolumeModification"]["ModificationState"],
        "PreviousType": "gp2",
        "NewType": "gp3"
    }
