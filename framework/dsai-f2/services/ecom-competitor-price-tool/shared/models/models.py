from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON
from datetime import datetime
from shared.db.db import Base

class SKU(Base):
    __tablename__ = "sku_master"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sku_id = Column(String(100), unique=True)
    display_name = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)

class InternalPrice(Base):
    __tablename__ = "internal_price"

    id = Column(Integer, primary_key=True)
    sku_id = Column(String(100))
    list_price = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)


class CompetitorPriceRaw(Base):
    __tablename__ = "competitor_price_raw"

    id = Column(Integer, primary_key=True)
    product_name = Column(String(255))
    platform = Column(String(100))
    price = Column(Float)
    stock = Column(Boolean)
    run_date = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)


class MatchedPrice(Base):
    __tablename__ = "matched_price"

    id = Column(Integer, primary_key=True)
    sku_id = Column(String(100))
    platform = Column(String(100))
    my_price = Column(Float)
    competitor_price = Column(Float)
    run_date = Column(DateTime, default=datetime.utcnow)


class ComparisonResult(Base):
    __tablename__ = "comparison_result"

    id = Column(Integer, primary_key=True)
    sku_id = Column(String(100))
    sku_name = Column(String(255))
    my_price = Column(Float)
    category_code = Column(Integer)  # 1,2,3,4
    details = Column(JSON)
    price_diff = Column(Float, nullable=True)
    run_date = Column(DateTime, default=datetime.utcnow)

class IgnoredSkuMapping(Base):
    __tablename__ = "ignored_sku_mapping"

    id = Column(Integer, primary_key=True, autoincrement=True)
    primary_sku_id = Column(String(100))
    ignored_sku_id = Column(String(100))

class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sku_id = Column(String(100))
    sku_name = Column(String(255))
    price = Column(Float)
    category_code = Column(Integer)
    recorded_at = Column(DateTime, default=datetime.utcnow)


