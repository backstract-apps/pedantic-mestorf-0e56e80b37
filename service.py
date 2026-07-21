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


async def get_emergency_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.EmergencyAlerts)

    emergency_alerts_all = query.all()
    emergency_alerts_all = (
        [new_data.to_dict() for new_data in emergency_alerts_all]
        if emergency_alerts_all
        else emergency_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_alerts_all": emergency_alerts_all},
    }
    return res


async def get_emergency_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmergencyAlerts)
    query = query.filter(and_(models.EmergencyAlerts.id == id))

    emergency_alerts_one = query.first()

    emergency_alerts_one = (
        (
            emergency_alerts_one.to_dict()
            if hasattr(emergency_alerts_one, "to_dict")
            else vars(emergency_alerts_one)
        )
        if emergency_alerts_one
        else emergency_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_alerts_one": emergency_alerts_one},
    }
    return res


async def post_emergency_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmergencyAlerts,
):
    user_id: Union[int, float] = raw_data.user_id
    booking_id: Union[int, float] = raw_data.booking_id
    alert_type: str = raw_data.alert_type
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    is_resolved: Union[int, float] = raw_data.is_resolved
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "alert_type": alert_type,
        "booking_id": booking_id,
        "is_resolved": is_resolved,
        "location_lat": location_lat,
        "created_at_dt": created_at_dt,
        "location_long": location_long,
        "resolved_at_dt": resolved_at_dt,
    }
    new_emergency_alerts = models.EmergencyAlerts(**record_to_be_added)
    db.add(new_emergency_alerts)
    db.commit()
    db.refresh(new_emergency_alerts)
    emergency_alerts_inserted_record = new_emergency_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_alerts_inserted_record": emergency_alerts_inserted_record},
    }
    return res


async def put_emergency_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmergencyAlertsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    booking_id: Union[int, float] = raw_data.booking_id
    alert_type: str = raw_data.alert_type
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    is_resolved: Union[int, float] = raw_data.is_resolved
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EmergencyAlerts)
    query = query.filter(and_(models.EmergencyAlerts.id == id))
    emergency_alerts_edited_record = query.first()

    if emergency_alerts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "alert_type": alert_type,
            "booking_id": booking_id,
            "is_resolved": is_resolved,
            "location_lat": location_lat,
            "created_at_dt": created_at_dt,
            "location_long": location_long,
            "resolved_at_dt": resolved_at_dt,
        }.items():
            setattr(emergency_alerts_edited_record, key, value)

        db.commit()

        db.refresh(emergency_alerts_edited_record)

        emergency_alerts_edited_record = (
            emergency_alerts_edited_record.to_dict()
            if hasattr(emergency_alerts_edited_record, "to_dict")
            else vars(emergency_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_alerts_edited_record": emergency_alerts_edited_record},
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
    user_id: Union[int, float] = raw_data.user_id
    capsule_id: Union[int, float] = raw_data.capsule_id
    rating: Union[int, float] = raw_data.rating
    cleanliness_score: Union[int, float] = raw_data.cleanliness_score
    safety_score: Union[int, float] = raw_data.safety_score
    amenities_score: Union[int, float] = raw_data.amenities_score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "capsule_id": capsule_id,
        "safety_score": safety_score,
        "created_at_dt": created_at_dt,
        "amenities_score": amenities_score,
        "cleanliness_score": cleanliness_score,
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
    user_id: Union[int, float] = raw_data.user_id
    capsule_id: Union[int, float] = raw_data.capsule_id
    rating: Union[int, float] = raw_data.rating
    cleanliness_score: Union[int, float] = raw_data.cleanliness_score
    safety_score: Union[int, float] = raw_data.safety_score
    amenities_score: Union[int, float] = raw_data.amenities_score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "capsule_id": capsule_id,
            "safety_score": safety_score,
            "created_at_dt": created_at_dt,
            "amenities_score": amenities_score,
            "cleanliness_score": cleanliness_score,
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
    phone_number: str = raw_data.phone_number
    full_name: str = raw_data.full_name
    emergency_contact: str = raw_data.emergency_contact
    gov_id_type: str = raw_data.gov_id_type
    gov_id_number: str = raw_data.gov_id_number
    selfie_image_url: str = raw_data.selfie_image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "gov_id_type": gov_id_type,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "gov_id_number": gov_id_number,
        "selfie_image_url": selfie_image_url,
        "emergency_contact": emergency_contact,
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
    phone_number: str = raw_data.phone_number
    full_name: str = raw_data.full_name
    emergency_contact: str = raw_data.emergency_contact
    gov_id_type: str = raw_data.gov_id_type
    gov_id_number: str = raw_data.gov_id_number
    selfie_image_url: str = raw_data.selfie_image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "gov_id_type": gov_id_type,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "gov_id_number": gov_id_number,
            "selfie_image_url": selfie_image_url,
            "emergency_contact": emergency_contact,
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


async def get_capsules(
    request: Request,
    db: Session,
):

    query = db.query(models.Capsules)

    capsules_all = query.all()
    capsules_all = (
        [new_data.to_dict() for new_data in capsules_all]
        if capsules_all
        else capsules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"capsules_all": capsules_all},
    }
    return res


async def get_capsules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Capsules)
    query = query.filter(and_(models.Capsules.id == id))

    capsules_one = query.first()

    capsules_one = (
        (
            capsules_one.to_dict()
            if hasattr(capsules_one, "to_dict")
            else vars(capsules_one)
        )
        if capsules_one
        else capsules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"capsules_one": capsules_one},
    }
    return res


async def post_capsules(
    request: Request,
    db: Session,
    raw_data: schemas.PostCapsules,
):
    name: str = raw_data.name
    address: str = raw_data.address
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    price_per_hour: float = raw_data.price_per_hour
    safety_score: Union[int, float] = raw_data.safety_score
    is_female_only: Union[int, float] = raw_data.is_female_only
    has_ac: Union[int, float] = raw_data.has_ac
    is_wheelchair_accessible: Union[int, float] = raw_data.is_wheelchair_accessible
    has_cctv: Union[int, float] = raw_data.has_cctv
    max_stay_hours: Union[int, float] = raw_data.max_stay_hours
    photo_urls: str = raw_data.photo_urls
    room_description: str = raw_data.room_description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "has_ac": has_ac,
        "address": address,
        "has_cctv": has_cctv,
        "latitude": latitude,
        "longitude": longitude,
        "photo_urls": photo_urls,
        "safety_score": safety_score,
        "created_at_dt": created_at_dt,
        "is_female_only": is_female_only,
        "max_stay_hours": max_stay_hours,
        "price_per_hour": price_per_hour,
        "room_description": room_description,
        "is_wheelchair_accessible": is_wheelchair_accessible,
    }
    new_capsules = models.Capsules(**record_to_be_added)
    db.add(new_capsules)
    db.commit()
    db.refresh(new_capsules)
    capsules_inserted_record = new_capsules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"capsules_inserted_record": capsules_inserted_record},
    }
    return res


async def put_capsules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCapsulesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    address: str = raw_data.address
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    price_per_hour: float = raw_data.price_per_hour
    safety_score: Union[int, float] = raw_data.safety_score
    is_female_only: Union[int, float] = raw_data.is_female_only
    has_ac: Union[int, float] = raw_data.has_ac
    is_wheelchair_accessible: Union[int, float] = raw_data.is_wheelchair_accessible
    has_cctv: Union[int, float] = raw_data.has_cctv
    max_stay_hours: Union[int, float] = raw_data.max_stay_hours
    photo_urls: str = raw_data.photo_urls
    room_description: str = raw_data.room_description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Capsules)
    query = query.filter(and_(models.Capsules.id == id))
    capsules_edited_record = query.first()

    if capsules_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "has_ac": has_ac,
            "address": address,
            "has_cctv": has_cctv,
            "latitude": latitude,
            "longitude": longitude,
            "photo_urls": photo_urls,
            "safety_score": safety_score,
            "created_at_dt": created_at_dt,
            "is_female_only": is_female_only,
            "max_stay_hours": max_stay_hours,
            "price_per_hour": price_per_hour,
            "room_description": room_description,
            "is_wheelchair_accessible": is_wheelchair_accessible,
        }.items():
            setattr(capsules_edited_record, key, value)

        db.commit()

        db.refresh(capsules_edited_record)

        capsules_edited_record = (
            capsules_edited_record.to_dict()
            if hasattr(capsules_edited_record, "to_dict")
            else vars(capsules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"capsules_edited_record": capsules_edited_record},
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


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    user_id: Union[int, float] = raw_data.user_id
    capsule_id: Union[int, float] = raw_data.capsule_id
    booking_ref: str = raw_data.booking_ref
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    total_amount: float = raw_data.total_amount
    access_otp: str = raw_data.access_otp
    qr_code_url: str = raw_data.qr_code_url
    status: str = raw_data.status
    checked_in_at_dt: str = convert_to_datetime(raw_data.checked_in_at_dt)
    checked_out_at_dt: str = convert_to_datetime(raw_data.checked_out_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "access_otp": access_otp,
        "capsule_id": capsule_id,
        "booking_ref": booking_ref,
        "end_time_dt": end_time_dt,
        "qr_code_url": qr_code_url,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "start_time_dt": start_time_dt,
        "checked_in_at_dt": checked_in_at_dt,
        "checked_out_at_dt": checked_out_at_dt,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def delete_emergency_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmergencyAlerts)
    query = query.filter(and_(models.EmergencyAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        emergency_alerts_deleted = record_to_delete.to_dict()
    else:
        emergency_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_alerts_deleted": emergency_alerts_deleted},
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


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    capsule_id: Union[int, float] = raw_data.capsule_id
    booking_ref: str = raw_data.booking_ref
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    total_amount: float = raw_data.total_amount
    access_otp: str = raw_data.access_otp
    qr_code_url: str = raw_data.qr_code_url
    status: str = raw_data.status
    checked_in_at_dt: str = convert_to_datetime(raw_data.checked_in_at_dt)
    checked_out_at_dt: str = convert_to_datetime(raw_data.checked_out_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "access_otp": access_otp,
            "capsule_id": capsule_id,
            "booking_ref": booking_ref,
            "end_time_dt": end_time_dt,
            "qr_code_url": qr_code_url,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "start_time_dt": start_time_dt,
            "checked_in_at_dt": checked_in_at_dt,
            "checked_out_at_dt": checked_out_at_dt,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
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

    secret_key = """qXkQrveGblFAWUWWveF_1FqnJ1NcOe9wkFYQ4xNTtCo="""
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
            """qXkQrveGblFAWUWWveF_1FqnJ1NcOe9wkFYQ4xNTtCo=""",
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


async def delete_capsules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Capsules)
    query = query.filter(and_(models.Capsules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        capsules_deleted = record_to_delete.to_dict()
    else:
        capsules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"capsules_deleted": capsules_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJjYW1wYWlnbkBtYXlzb24uZGV2IiwgInVzZXJfaWQiOiAiZmJhYjYyYWNkYWIxNDUxNDhlM2M1MjY4MDM2NmFmZTIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExMiIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiZmJhYjYyYWNkYWIxNDUxNDhlM2M1MjY4MDM2NmFmZTIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODUyMzkwMjksICJleHBpcnlfdGltZSI6IDE3ODUyMzkwMjl9FzfgelMePt4gQ50lLPY4-kN8-T0GalUJOA7qf893Sz7pTCzmtBK8l_cWERTgnXi3RobOTgTP2tODVLC76IAOBw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_c3c29972f0924e408c161d2559da0b11",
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

    secret_key = """qXkQrveGblFAWUWWveF_1FqnJ1NcOe9wkFYQ4xNTtCo="""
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
