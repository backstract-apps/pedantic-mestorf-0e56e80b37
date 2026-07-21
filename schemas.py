from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Bookings(BaseModel):
    user_id: int
    capsule_id: int
    booking_ref: str
    start_time_dt: Any
    end_time_dt: Any
    total_amount: float
    access_otp: str
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    checked_in_at_dt: Optional[Any]=None
    checked_out_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadBookings(BaseModel):
    user_id: int
    capsule_id: int
    booking_ref: str
    start_time_dt: Any
    end_time_dt: Any
    total_amount: float
    access_otp: str
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    checked_in_at_dt: Optional[Any]=None
    checked_out_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Capsules(BaseModel):
    name: str
    address: str
    latitude: float
    longitude: float
    price_per_hour: float
    safety_score: Optional[Union[int, float]]=None
    is_female_only: Optional[Union[int, float]]=None
    has_ac: Optional[Union[int, float]]=None
    is_wheelchair_accessible: Optional[Union[int, float]]=None
    has_cctv: Optional[Union[int, float]]=None
    max_stay_hours: Optional[Union[int, float]]=None
    photo_urls: Optional[str]=None
    room_description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCapsules(BaseModel):
    name: str
    address: str
    latitude: float
    longitude: float
    price_per_hour: float
    safety_score: Optional[Union[int, float]]=None
    is_female_only: Optional[Union[int, float]]=None
    has_ac: Optional[Union[int, float]]=None
    is_wheelchair_accessible: Optional[Union[int, float]]=None
    has_cctv: Optional[Union[int, float]]=None
    max_stay_hours: Optional[Union[int, float]]=None
    photo_urls: Optional[str]=None
    room_description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EmergencyAlerts(BaseModel):
    user_id: int
    booking_id: Optional[Union[int, float]]=None
    alert_type: str
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadEmergencyAlerts(BaseModel):
    user_id: int
    booking_id: Optional[Union[int, float]]=None
    alert_type: str
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    phone_number: str
    full_name: str
    emergency_contact: str
    gov_id_type: Optional[str]=None
    gov_id_number: Optional[str]=None
    selfie_image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    phone_number: str
    full_name: str
    emergency_contact: str
    gov_id_type: Optional[str]=None
    gov_id_number: Optional[str]=None
    selfie_image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: int
    capsule_id: int
    rating: int
    cleanliness_score: Optional[Union[int, float]]=None
    safety_score: Optional[Union[int, float]]=None
    amenities_score: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: int
    capsule_id: int
    rating: int
    cleanliness_score: Optional[Union[int, float]]=None
    safety_score: Optional[Union[int, float]]=None
    amenities_score: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostEmergencyAlerts(BaseModel):
    user_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    alert_type: str = Field(..., max_length=50)
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmergencyAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    booking_id: Optional[Union[int, float]]=None
    alert_type: str = Field(..., max_length=50)
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Union[int, float] = Field(...)
    capsule_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    cleanliness_score: Optional[Union[int, float]]=None
    safety_score: Optional[Union[int, float]]=None
    amenities_score: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    capsule_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    cleanliness_score: Optional[Union[int, float]]=None
    safety_score: Optional[Union[int, float]]=None
    amenities_score: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    phone_number: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=100)
    emergency_contact: str = Field(..., max_length=20)
    gov_id_type: Optional[str]=None
    gov_id_number: Optional[str]=None
    selfie_image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    phone_number: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=100)
    emergency_contact: str = Field(..., max_length=20)
    gov_id_type: Optional[str]=None
    gov_id_number: Optional[str]=None
    selfie_image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCapsules(BaseModel):
    name: str = Field(..., max_length=100)
    address: str = Field(..., max_length=100)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    price_per_hour: Any = Field(...)
    safety_score: Optional[Union[int, float]]=None
    is_female_only: Optional[Union[int, float]]=None
    has_ac: Optional[Union[int, float]]=None
    is_wheelchair_accessible: Optional[Union[int, float]]=None
    has_cctv: Optional[Union[int, float]]=None
    max_stay_hours: Optional[Union[int, float]]=None
    photo_urls: Optional[str]=None
    room_description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCapsulesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    address: str = Field(..., max_length=100)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    price_per_hour: Any = Field(...)
    safety_score: Optional[Union[int, float]]=None
    is_female_only: Optional[Union[int, float]]=None
    has_ac: Optional[Union[int, float]]=None
    is_wheelchair_accessible: Optional[Union[int, float]]=None
    has_cctv: Optional[Union[int, float]]=None
    max_stay_hours: Optional[Union[int, float]]=None
    photo_urls: Optional[str]=None
    room_description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    user_id: Union[int, float] = Field(...)
    capsule_id: Union[int, float] = Field(...)
    booking_ref: str = Field(..., max_length=50)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    total_amount: Any = Field(...)
    access_otp: str = Field(..., max_length=6)
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    checked_in_at_dt: Optional[str]=None
    checked_out_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    capsule_id: Union[int, float] = Field(...)
    booking_ref: str = Field(..., max_length=50)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: str = Field(..., max_length=100)
    total_amount: Any = Field(...)
    access_otp: str = Field(..., max_length=6)
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    checked_in_at_dt: Optional[str]=None
    checked_out_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetEmergencyAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_emergency_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCapsulesIdQueryParams(BaseModel):
    """Query parameter validation for get_capsules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmergencyAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_emergency_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCapsulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_capsules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
