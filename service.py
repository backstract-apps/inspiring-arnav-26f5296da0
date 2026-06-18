from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_dogs(
    request: Request,
    db: Session,
):

    query = db.query(models.Dogs)

    dogs_all = query.all()
    dogs_all = [new_data.to_dict() for new_data in dogs_all] if dogs_all else dogs_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dogs_all": dogs_all},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """kMsOIW40Rx2Lqmkh_OAuSW7NVAMASr0I317Mu94O1JI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_walks(
    request: Request,
    db: Session,
):

    query = db.query(models.Walks)

    walks_all = query.all()
    walks_all = (
        [new_data.to_dict() for new_data in walks_all] if walks_all else walks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walks_all": walks_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    message: str = raw_data.message
    read_status: Union[int, float] = raw_data.read_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "message": message,
        "user_id": user_id,
        "read_status": read_status,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    message: str = raw_data.message
    read_status: Union[int, float] = raw_data.read_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "user_id": user_id,
            "read_status": read_status,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def get_walk_locations(
    request: Request,
    db: Session,
):

    query = db.query(models.WalkLocations)

    walk_locations_all = query.all()
    walk_locations_all = (
        [new_data.to_dict() for new_data in walk_locations_all]
        if walk_locations_all
        else walk_locations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walk_locations_all": walk_locations_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    price_per_walk_cents: Union[int, float] = raw_data.price_per_walk_cents
    service_radius_meters: Union[int, float] = raw_data.service_radius_meters
    availability_text: str = raw_data.availability_text
    avatar_url: str = raw_data.avatar_url
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "location_lat": location_lat,
        "location_lng": location_lng,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "availability_text": availability_text,
        "price_per_walk_cents": price_per_walk_cents,
        "service_radius_meters": service_radius_meters,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    price_per_walk_cents: Union[int, float] = raw_data.price_per_walk_cents
    service_radius_meters: Union[int, float] = raw_data.service_radius_meters
    availability_text: str = raw_data.availability_text
    avatar_url: str = raw_data.avatar_url
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "location_lat": location_lat,
            "location_lng": location_lng,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "availability_text": availability_text,
            "price_per_walk_cents": price_per_walk_cents,
            "service_radius_meters": service_radius_meters,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrb21tb2p1LnByYWpuYW4yNEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIxNTIyNTc2ODJkYWQ0ZDIyYWQ5ZDU1ZTFkYTdhZGEyOCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJLb21tb2p1UHJham5hbiIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjM3MDQ5MywgImV4cGlyeV90aW1lIjogMTc4MjM3MDQ5M30tEkxdmMQqEnu49h008ULxmNqgXeKKJJ2OUvfYp_L4NU-49KPzL2mFnHeic5vPXvadwm066iajt81My-I7QDgO",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_5635b6e63f1a440bb42aa2253be18246",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_dogs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Dogs)
    query = query.filter(and_(models.Dogs.id == id))

    dogs_one = query.first()

    dogs_one = (
        (dogs_one.to_dict() if hasattr(dogs_one, "to_dict") else vars(dogs_one))
        if dogs_one
        else dogs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dogs_one": dogs_one},
    }
    return res


async def post_dogs(
    request: Request,
    db: Session,
    raw_data: schemas.PostDogs,
):
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    breed: str = raw_data.breed
    age_years: Union[int, float] = raw_data.age_years
    weight_kg: float = raw_data.weight_kg
    temperament: str = raw_data.temperament
    medical_notes: str = raw_data.medical_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "breed": breed,
        "owner_id": owner_id,
        "age_years": age_years,
        "weight_kg": weight_kg,
        "temperament": temperament,
        "created_at_dt": created_at_dt,
        "medical_notes": medical_notes,
        "updated_at_dt": updated_at_dt,
    }
    new_dogs = models.Dogs(**record_to_be_added)
    db.add(new_dogs)
    db.commit()
    db.refresh(new_dogs)
    dogs_inserted_record = new_dogs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dogs_inserted_record": dogs_inserted_record},
    }
    return res


async def put_dogs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDogsId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    breed: str = raw_data.breed
    age_years: Union[int, float] = raw_data.age_years
    weight_kg: float = raw_data.weight_kg
    temperament: str = raw_data.temperament
    medical_notes: str = raw_data.medical_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Dogs)
    query = query.filter(and_(models.Dogs.id == id))
    dogs_edited_record = query.first()

    if dogs_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "breed": breed,
            "owner_id": owner_id,
            "age_years": age_years,
            "weight_kg": weight_kg,
            "temperament": temperament,
            "created_at_dt": created_at_dt,
            "medical_notes": medical_notes,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(dogs_edited_record, key, value)

        db.commit()

        db.refresh(dogs_edited_record)

        dogs_edited_record = (
            dogs_edited_record.to_dict()
            if hasattr(dogs_edited_record, "to_dict")
            else vars(dogs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dogs_edited_record": dogs_edited_record},
    }
    return res


async def delete_dogs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Dogs)
    query = query.filter(and_(models.Dogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dogs_deleted = record_to_delete.to_dict()
    else:
        dogs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dogs_deleted": dogs_deleted},
    }
    return res


async def get_walk_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalkLocations)
    query = query.filter(and_(models.WalkLocations.id == id))

    walk_locations_one = query.first()

    walk_locations_one = (
        (
            walk_locations_one.to_dict()
            if hasattr(walk_locations_one, "to_dict")
            else vars(walk_locations_one)
        )
        if walk_locations_one
        else walk_locations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walk_locations_one": walk_locations_one},
    }
    return res


async def post_walk_locations(
    request: Request,
    db: Session,
    raw_data: schemas.PostWalkLocations,
):
    walk_id: Union[int, float] = raw_data.walk_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "walk_id": walk_id,
        "latitude": latitude,
        "longitude": longitude,
        "recorded_at_dt": recorded_at_dt,
    }
    new_walk_locations = models.WalkLocations(**record_to_be_added)
    db.add(new_walk_locations)
    db.commit()
    db.refresh(new_walk_locations)
    walk_locations_inserted_record = new_walk_locations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walk_locations_inserted_record": walk_locations_inserted_record},
    }
    return res


async def put_walk_locations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWalkLocationsId,
):
    id: str = raw_data.id
    walk_id: Union[int, float] = raw_data.walk_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.WalkLocations)
    query = query.filter(and_(models.WalkLocations.id == id))
    walk_locations_edited_record = query.first()

    if walk_locations_edited_record:
        for key, value in {
            "id": id,
            "walk_id": walk_id,
            "latitude": latitude,
            "longitude": longitude,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(walk_locations_edited_record, key, value)

        db.commit()

        db.refresh(walk_locations_edited_record)

        walk_locations_edited_record = (
            walk_locations_edited_record.to_dict()
            if hasattr(walk_locations_edited_record, "to_dict")
            else vars(walk_locations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walk_locations_edited_record": walk_locations_edited_record},
    }
    return res


async def delete_walk_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalkLocations)
    query = query.filter(and_(models.WalkLocations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        walk_locations_deleted = record_to_delete.to_dict()
    else:
        walk_locations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walk_locations_deleted": walk_locations_deleted},
    }
    return res


async def get_walks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Walks)
    query = query.filter(and_(models.Walks.id == id))

    walks_one = query.first()

    walks_one = (
        (walks_one.to_dict() if hasattr(walks_one, "to_dict") else vars(walks_one))
        if walks_one
        else walks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walks_one": walks_one},
    }
    return res


async def post_walks(
    request: Request,
    db: Session,
    raw_data: schemas.PostWalks,
):
    dog_id: Union[int, float] = raw_data.dog_id
    walker_id: Union[int, float] = raw_data.walker_id
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    status: str = raw_data.status
    special_notes: str = raw_data.special_notes
    route_summary: str = raw_data.route_summary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "dog_id": dog_id,
        "status": status,
        "walker_id": walker_id,
        "end_time_dt": end_time_dt,
        "created_at_dt": created_at_dt,
        "route_summary": route_summary,
        "special_notes": special_notes,
        "start_time_dt": start_time_dt,
        "updated_at_dt": updated_at_dt,
        "duration_minutes": duration_minutes,
    }
    new_walks = models.Walks(**record_to_be_added)
    db.add(new_walks)
    db.commit()
    db.refresh(new_walks)
    walks_inserted_record = new_walks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walks_inserted_record": walks_inserted_record},
    }
    return res


async def put_walks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWalksId,
):
    id: str = raw_data.id
    dog_id: Union[int, float] = raw_data.dog_id
    walker_id: Union[int, float] = raw_data.walker_id
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    status: str = raw_data.status
    special_notes: str = raw_data.special_notes
    route_summary: str = raw_data.route_summary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Walks)
    query = query.filter(and_(models.Walks.id == id))
    walks_edited_record = query.first()

    if walks_edited_record:
        for key, value in {
            "id": id,
            "dog_id": dog_id,
            "status": status,
            "walker_id": walker_id,
            "end_time_dt": end_time_dt,
            "created_at_dt": created_at_dt,
            "route_summary": route_summary,
            "special_notes": special_notes,
            "start_time_dt": start_time_dt,
            "updated_at_dt": updated_at_dt,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(walks_edited_record, key, value)

        db.commit()

        db.refresh(walks_edited_record)

        walks_edited_record = (
            walks_edited_record.to_dict()
            if hasattr(walks_edited_record, "to_dict")
            else vars(walks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walks_edited_record": walks_edited_record},
    }
    return res


async def delete_walks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Walks)
    query = query.filter(and_(models.Walks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        walks_deleted = record_to_delete.to_dict()
    else:
        walks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"walks_deleted": walks_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """kMsOIW40Rx2Lqmkh_OAuSW7NVAMASr0I317Mu94O1JI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    walk_id: Union[int, float] = raw_data.walk_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    behavior_notes: str = raw_data.behavior_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "walk_id": walk_id,
        "created_at_dt": created_at_dt,
        "behavior_notes": behavior_notes,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    walk_id: Union[int, float] = raw_data.walk_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    behavior_notes: str = raw_data.behavior_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "walk_id": walk_id,
            "created_at_dt": created_at_dt,
            "behavior_notes": behavior_notes,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """kMsOIW40Rx2Lqmkh_OAuSW7NVAMASr0I317Mu94O1JI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
