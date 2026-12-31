
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ec2 = boto3.client("ec2")


def lambda_handler(event, context):

    logger.info("Starting EBS volume scanning")

    eligible_volumes = []

    paginator = ec2.get_paginator("describe_volumes")

    for page in paginator.paginate():

        for volume in page["Volumes"]:

            volume_id = volume["VolumeId"]
            volume_type = volume["VolumeType"]

            tags = {
                tag["Key"]: tag["Value"]
                for tag in volume.get("Tags", [])
            }

            auto_convert = tags.get("AutoConvert", "false")

            if volume_type == "gp2" and auto_convert.lower() == "true":

                attachments = volume.get("Attachments", [])

                instance_id = (
                    attachments[0]["InstanceId"]
                    if attachments else None
                )

                volume_data = {
                    "VolumeId": volume_id,
                    "InstanceId": instance_id,
                    "PreviousType": volume_type,
                    "Size": volume["Size"],
                    "Region": ec2.meta.region_name,
                    "VolumeState": volume["State"]
                }

                eligible_volumes.append(volume_data)

                logger.info(
                    "Eligible volume found: %s", volume_id
                )

    logger.info(
        "Total eligible volumes: %s",
        len(eligible_volumes)
    )

    return {
        "volumes": eligible_volumes,
        "total_volumes": len(eligible_volumes)
    }
