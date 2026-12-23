"""
What happens when someone submits a community: the recaptcha and language
checks, storing the entry and its address, the copy on S3 and the signed audit
record.
"""

import base64
import hashlib
import hmac
import os

import boto3
import requests
import shapely.wkt
from django.conf import settings
from googleapiclient import discovery

from .models import AllowList, Report, Signature

# these states' census units are from 2010
STATES_USING_2010_CENSUS_UNITS = ["il", "ok"]

TESTIMONY_FIELDS_CHECKED_FOR_TOXICITY = (
    "entry_name",
    "user_name",
    "cultural_interests",
    "economic_interests",
    "comm_activities",
    "other_considerations",
)


def can_submit_to(user, drive):
    """A private drive takes entries only from its admins and allowlist."""
    return (
        not drive.private
        or user.is_org_admin(drive.organization_id)
        or AllowList.objects.filter(
            organization=drive.organization_id, email=user.email
        ).exists()
    )


def is_recaptcha_solved(recaptcha_response):
    if not settings.CHECK_CAPTCHA_SUBMIT:
        return True
    result = requests.post(
        "https://www.google.com/recaptcha/api/siteverify",
        data={"secret": settings.RECAPTCHA_PRIVATE, "response": recaptcha_response},
        timeout=10,
    ).json()
    return result["success"]


def is_text_flagged_as_toxic(text):
    perspective_api_key = os.environ.get("PERSPECTIVE_API_KEY")
    if not perspective_api_key and settings.SKIP_UNCONFIGURED_SERVICES:
        return False

    perspective_client = discovery.build(
        "commentanalyzer",
        "v1alpha1",
        developerKey=perspective_api_key,
        discoveryServiceUrl="https://commentanalyzer.googleapis.com/$discovery/rest?version=v1alpha1",
        static_discovery=False,
    )

    # API uses many different metrics to get toxicity. these were the best i found, and i closely
    # experimented with good thresholds for tolerance. changing these values changes the entire filter
    # note that IDENTITY_ATTACK is quite low, leading to some false-positives. however, any higher
    # value for that leads to some false-negatives, especially if people try to game the system with
    # special characters
    attribute_score_thresholds = [
        ("TOXICITY", 0.75),
        ("IDENTITY_ATTACK", 0.5),
        ("INSULT", 0.5),
        ("PROFANITY", 0.75),
        ("THREAT", 0.9),
    ]

    analyze_request = {
        "comment": {"text": text},
        "languages": ["en"],
        "requestedAttributes": {attribute: {} for attribute, _ in attribute_score_thresholds},
    }
    analysis_response = perspective_client.comments().analyze(body=analyze_request).execute()
    return any(
        analysis_response["attributeScores"][attribute]["summaryScore"]["value"] >= threshold
        for attribute, threshold in attribute_score_thresholds
    )


def save_community_entry(*, user, state, drive, community_form, address_form, make_feature):
    """Stores a valid CommunityForm, and everything that goes with it."""
    community_entry = community_form.save(commit=False)
    # never taken from the submitted data
    community_entry.user = user
    community_entry.state = state.abbr.lower()
    community_entry.state_obj = state
    if drive:
        community_entry.drive = drive
        community_entry.organization = drive.organization
        community_entry.private = drive.private

    # the trailing space keeps optional answers from being sent empty
    is_toxic = any(
        is_text_flagged_as_toxic(community_form.data.get(field_name, "") + " ")
        for field_name in TESTIMONY_FIELDS_CHECKED_FOR_TOXICITY
    )
    community_entry.admin_approved = not is_toxic
    # flagged text stays hidden in public drives unless an admin of the organization
    # wrote it; a private drive takes entries only from people it trusts
    if drive and (drive.private or user.is_org_admin(drive.organization_id)):
        community_entry.admin_approved = True

    upload_to_s3(community_entry, drive.slug if drive else state.abbr.lower(), make_feature)

    community_entry.save()
    community_form.save_m2m()
    if is_toxic:
        Report.objects.create(community_id=community_entry.id, email="AUTOMATIC PROFANITY CHECKER")

    address = None
    if address_form.is_valid():
        address = address_form.save(commit=False)
        address.entry = community_entry
        address.save()
    sign_audit_record(community_entry, address)
    return community_entry


def upload_to_s3(community_entry, folder_name, make_feature):
    # local development can run without AWS keys
    if settings.SKIP_UNCONFIGURED_SERVICES and not os.environ.get("AWS_ACCESS_KEY_ID"):
        return
    s3_resource = boto3.resource(
        "s3",
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
    )
    s3_resource.Bucket(os.environ.get("AWS_STORAGE_BUCKET_NAME")).put_object(
        Body=str(make_feature(community_entry)),
        Key=f"{folder_name}/{community_entry.entry_ID}.geojson",
        ServerSideEncryption="AES256",
        StorageClass="STANDARD_IA",
    )


def sign_audit_record(community_entry, address):
    """A signature over the entry as submitted, to show later if it was changed."""
    audit_record = {
        field.name: getattr(community_entry, field.name)
        for field in community_entry._meta.fields
    }
    audit_record["census_blocks_polygon"] = shapely.wkt.dumps(
        shapely.wkt.loads(community_entry.census_blocks_polygon.wkt), rounding_precision=10
    )
    audit_record["user"] = community_entry.user.email
    if community_entry.organization:
        audit_record["organization"] = community_entry.organization.name
    if community_entry.drive:
        audit_record["drive"] = community_entry.drive.name
    audit_record["state_obj"] = audit_record["state"]
    del audit_record["admin_approved"]
    if address:
        audit_record.update(
            {
                field.name: getattr(address, field.name)
                for field in address._meta.fields
                if field.name != "id"
            }
        )

    digest = hmac.new(
        bytes(os.environ.get("AUDIT_SECRET"), encoding="utf8"),
        msg=bytes(str(audit_record), encoding="utf8"),
        digestmod=hashlib.sha256,
    ).digest()
    Signature(entry=community_entry, hash=base64.b64encode(digest).decode()).save()
