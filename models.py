from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Bookings(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    capsule_id = Column(Integer)
    booking_ref = Column(String)
    start_time_dt = Column(DateTime, server_default=text_sql("now()"))
    end_time_dt = Column(DateTime, server_default=text_sql("now()"))
    total_amount = Column(Float)
    access_otp = Column(String)
    qr_code_url = Column(String, nullable=True)
    status = Column(String, nullable=True)
    checked_in_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    checked_out_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Capsules(Base):
    __tablename__ = "capsules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    address = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    price_per_hour = Column(Float)
    safety_score = Column(Integer, nullable=True)
    is_female_only = Column(Integer, nullable=True)
    has_ac = Column(Integer, nullable=True)
    is_wheelchair_accessible = Column(Integer, nullable=True)
    has_cctv = Column(Integer, nullable=True)
    max_stay_hours = Column(Integer, nullable=True)
    photo_urls = Column(String, nullable=True)
    room_description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EmergencyAlerts(Base):
    __tablename__ = "emergency_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    booking_id = Column(Integer, nullable=True)
    alert_type = Column(String)
    location_lat = Column(Float, nullable=True)
    location_long = Column(Float, nullable=True)
    is_resolved = Column(Integer, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    phone_number = Column(String)
    full_name = Column(String)
    emergency_contact = Column(String)
    gov_id_type = Column(String, nullable=True)
    gov_id_number = Column(String, nullable=True)
    selfie_image_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    capsule_id = Column(Integer)
    rating = Column(Integer)
    cleanliness_score = Column(Integer, nullable=True)
    safety_score = Column(Integer, nullable=True)
    amenities_score = Column(Integer, nullable=True)
    comment = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


