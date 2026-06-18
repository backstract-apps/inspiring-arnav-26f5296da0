from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Dogs(BaseModel):
    owner_id: int
    name: str
    breed: Optional[str]=None
    age_years: Optional[Union[int, float]]=None
    weight_kg: Optional[float]=None
    temperament: Optional[str]=None
    medical_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDogs(BaseModel):
    owner_id: int
    name: str
    breed: Optional[str]=None
    age_years: Optional[Union[int, float]]=None
    weight_kg: Optional[float]=None
    temperament: Optional[str]=None
    medical_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: str
    message: str
    read_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: str
    message: str
    read_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    role: str
    display_name: str
    bio: Optional[str]=None
    price_per_walk_cents: Optional[Union[int, float]]=None
    service_radius_meters: Optional[Union[int, float]]=None
    availability_text: Optional[str]=None
    avatar_url: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    role: str
    display_name: str
    bio: Optional[str]=None
    price_per_walk_cents: Optional[Union[int, float]]=None
    service_radius_meters: Optional[Union[int, float]]=None
    availability_text: Optional[str]=None
    avatar_url: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    walk_id: int
    rating: int
    comment: Optional[str]=None
    behavior_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    walk_id: int
    rating: int
    comment: Optional[str]=None
    behavior_notes: Optional[str]=None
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


class WalkLocations(BaseModel):
    walk_id: int
    latitude: float
    longitude: float
    recorded_at_dt: Optional[Any]=None


class ReadWalkLocations(BaseModel):
    walk_id: int
    latitude: float
    longitude: float
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Walks(BaseModel):
    dog_id: int
    walker_id: int
    start_time_dt: Any
    end_time_dt: Optional[Any]=None
    duration_minutes: int
    status: str
    special_notes: Optional[str]=None
    route_summary: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWalks(BaseModel):
    dog_id: int
    walker_id: int
    start_time_dt: Any
    end_time_dt: Optional[Any]=None
    duration_minutes: int
    status: str
    special_notes: Optional[str]=None
    route_summary: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostNotifications(BaseModel):
    user_id: int = Field(...)
    notification_type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    read_status: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    notification_type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    read_status: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    display_name: str = Field(..., max_length=100)
    bio: Optional[str]=None
    price_per_walk_cents: Optional[Union[int, float]]=None
    service_radius_meters: Optional[Union[int, float]]=None
    availability_text: Optional[str]=None
    avatar_url: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    display_name: str = Field(..., max_length=100)
    bio: Optional[str]=None
    price_per_walk_cents: Optional[Union[int, float]]=None
    service_radius_meters: Optional[Union[int, float]]=None
    availability_text: Optional[str]=None
    avatar_url: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDogs(BaseModel):
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    breed: Optional[str]=None
    age_years: Optional[Union[int, float]]=None
    weight_kg: Optional[Any]=None
    temperament: Optional[str]=None
    medical_notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDogsId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    breed: Optional[str]=None
    age_years: Optional[Union[int, float]]=None
    weight_kg: Optional[Any]=None
    temperament: Optional[str]=None
    medical_notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWalkLocations(BaseModel):
    walk_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWalkLocationsId(BaseModel):
    id: str = Field(..., max_length=100)
    walk_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWalks(BaseModel):
    dog_id: Union[int, float] = Field(...)
    walker_id: Union[int, float] = Field(...)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: Optional[str]=None
    duration_minutes: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    special_notes: Optional[str]=None
    route_summary: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWalksId(BaseModel):
    id: str = Field(..., max_length=100)
    dog_id: Union[int, float] = Field(...)
    walker_id: Union[int, float] = Field(...)
    start_time_dt: str = Field(..., max_length=100)
    end_time_dt: Optional[str]=None
    duration_minutes: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    special_notes: Optional[str]=None
    route_summary: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    walk_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    behavior_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    walk_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    behavior_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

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

class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDogsIdQueryParams(BaseModel):
    """Query parameter validation for get_dogs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_dogs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWalkLocationsIdQueryParams(BaseModel):
    """Query parameter validation for get_walk_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWalkLocationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_walk_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWalksIdQueryParams(BaseModel):
    """Query parameter validation for get_walks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWalksIdQueryParams(BaseModel):
    """Query parameter validation for delete_walks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
