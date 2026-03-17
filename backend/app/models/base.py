import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, ForeignKey, Enum as SAEnum, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import declarative_base, relationship
from geoalchemy2 import Geometry

Base = declarative_base()

class UserRole(str, enum.Enum):
    engineer = 'engineer'
    contractor = 'contractor'
    govt_official = 'govt_official'
    public = 'public'

class ProjectStatus(str, enum.Enum):
    active = 'active'
    completed = 'completed'
    suspended = 'suspended'

class TestType(str, enum.Enum):
    core_cutting = 'core_cutting'
    density = 'density'
    bitumen_content = 'bitumen_content'
    thickness = 'thickness'
    iri = 'iri'

class TestStatus(str, enum.Enum):
    pending = 'pending'
    in_progress = 'in_progress'
    completed = 'completed'
    missed = 'missed'

class AIVerificationStatus(str, enum.Enum):
    pending = 'pending'
    verified = 'verified'
    failed = 'failed'
    flagged = 'flagged'

class MediaType(str, enum.Enum):
    photo = 'photo'
    video = 'video'

class FlagStatus(str, enum.Enum):
    open = 'open'
    reviewed = 'reviewed'
    dismissed = 'dismissed'

class User(Base):
    __tablename__ = 'users'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(SAEnum(UserRole), nullable=False)
    phone = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    engineers = relationship("Engineer", back_populates="user")
    contractors = relationship("Contractor", back_populates="user")

class Engineer(Base):
    __tablename__ = 'engineers'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), unique=True)
    license_no = Column(String)
    digital_cert = Column(Text)
    fraud_risk_score = Column(Float, default=0.0)
    user = relationship("User", back_populates="engineers")

class Contractor(Base):
    __tablename__ = 'contractors'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), unique=True)
    gstin = Column(String)
    company_name = Column(String)
    quality_score = Column(Float, default=100.0)
    tests_passed = Column(Integer, default=0)
    tests_failed = Column(Integer, default=0)
    user = relationship("User", back_populates="contractors")

class Project(Base):
    __tablename__ = 'projects'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    district = Column(String)
    state = Column(String)
    contractor_id = Column(UUID(as_uuid=True), ForeignKey('contractors.id'))
    status = Column(SAEnum(ProjectStatus), default=ProjectStatus.active)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    contractor = relationship("Contractor")

class RoadStretch(Base):
    __tablename__ = 'road_stretches'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id'))
    geom = Column(Geometry('LINESTRING', srid=4326))
    length_km = Column(Float)
    segment_count = Column(Integer)
    road_type = Column(String)
    project = relationship("Project")

class TestAssignment(Base):
    __tablename__ = 'test_assignments'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    stretch_id = Column(UUID(as_uuid=True), ForeignKey('road_stretches.id'))
    engineer_id = Column(UUID(as_uuid=True), ForeignKey('engineers.id'))
    assigned_point = Column(Geometry('POINT', srid=4326))
    test_type = Column(SAEnum(TestType))
    assigned_at = Column(DateTime, default=datetime.utcnow)
    deadline = Column(DateTime)
    status = Column(SAEnum(TestStatus), default=TestStatus.pending)

class TestResult(Base):
    __tablename__ = 'test_results'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assignment_id = Column(UUID(as_uuid=True), ForeignKey('test_assignments.id'), unique=True)
    actual_point = Column(Geometry('POINT', srid=4326))
    deviation_meters = Column(Float)
    test_values = Column(JSONB)
    ai_verification_status = Column(SAEnum(AIVerificationStatus), default=AIVerificationStatus.pending)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    signature_hash = Column(String)
    is_tampered = Column(Boolean, default=False)
    assignment = relationship("TestAssignment")

class MediaFile(Base):
    __tablename__ = 'media_files'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    result_id = Column(UUID(as_uuid=True), ForeignKey('test_results.id'))
    s3_key = Column(String)
    media_type = Column(SAEnum(MediaType))
    gps_embed = Column(String)
    timestamp_embed = Column(DateTime)
    hash_sha256 = Column(String)
    result = relationship("TestResult")

class FraudFlag(Base):
    __tablename__ = 'fraud_flags'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    result_id = Column(UUID(as_uuid=True), ForeignKey('test_results.id'))
    flag_type = Column(String)
    risk_score = Column(Float)
    details = Column(JSONB)
    status = Column(SAEnum(FlagStatus), default=FlagStatus.open)
    created_at = Column(DateTime, default=datetime.utcnow)
    result = relationship("TestResult")

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor_id = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    action = Column(String)
    entity_type = Column(String)
    entity_id = Column(UUID(as_uuid=True))
    metadata_ = Column("metadata", JSONB) # 'metadata' is reserved by SQLAlchemy Base
    created_at = Column(DateTime, default=datetime.utcnow)
