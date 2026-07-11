# -*- coding: utf-8 -*-
"""
CHECKPOINT 3 - PARTE 3: Analytics Service (4h)

Rastreamento de uso, métricas de performance, adoção de features, agregação de erros.
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import sqlite3
from collections import defaultdict
from enum import Enum

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """Event types"""
    CODE_GENERATED = "code_generated"
    CODE_ANALYZED = "code_analyzed"
    CODE_REFACTORED = "code_refactored"
    TEST_GENERATED = "test_generated"
    DOC_GENERATED = "doc_generated"
    PROJECT_CREATED = "project_created"
    PROJECT_DELETED = "project_deleted"
    USER_LOGGED_IN = "user_logged_in"
    API_CALL = "api_call"
    ERROR_OCCURRED = "error_occurred"


@dataclass
class UsageEvent:
    """Usage event"""
    event_id: str
    user_id: str
    event_type: EventType
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class PerformanceMetric:
    """Performance metric"""
    metric_name: str
    value: float
    unit: str
    timestamp: datetime
    source: str  # agent, api, system


@dataclass
class FeatureAdoption:
    """Feature adoption stats"""
    feature_name: str
    users_count: int
    usage_count: int
    adoption_rate: float
    last_used: datetime


class AnalyticsStore:
    """Store analytics data"""
    
    def __init__(self, db_path: str = "/data/analytics.db"):
        self.db_path = db_path
        self._init_db()
        self.logger = logging.getLogger("AnalyticsStore")
    
    def _init_db(self):
        """Initialize analytics database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Usage events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usage_events (
                event_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                metadata TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Performance metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                metric_id TEXT PRIMARY KEY,
                metric_name TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT,
                timestamp DATETIME NOT NULL,
                source TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Error events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS error_events (
                error_id TEXT PRIMARY KEY,
                user_id TEXT,
                error_type TEXT NOT NULL,
                message TEXT NOT NULL,
                stack_trace TEXT,
                timestamp DATETIME NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Feature usage table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feature_usage (
                feature_id TEXT PRIMARY KEY,
                feature_name TEXT NOT NULL,
                user_id TEXT NOT NULL,
                usage_count INTEGER DEFAULT 1,
                last_used DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    async def track_event(self, event: UsageEvent) -> Dict[str, Any]:
        """Track usage event"""
        try:
            import json
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO usage_events (event_id, user_id, event_type, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?)
            """, (
                event.event_id,
                event.user_id,
                event.event_type.value,
                event.timestamp.isoformat(),
                json.dumps(event.metadata)
            ))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Event tracked: {event.event_type.value}")
            
            return {
                "event_id": event.event_id,
                "status": "tracked"
            }
        except Exception as e:
            self.logger.error(f"Failed to track event: {e}")
            raise
    
    async def record_metric(self, metric: PerformanceMetric) -> Dict[str, Any]:
        """Record performance metric"""
        try:
            import uuid
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            metric_id = str(uuid.uuid4())
            
            cursor.execute("""
                INSERT INTO performance_metrics (metric_id, metric_name, value, unit, timestamp, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                metric_id,
                metric.metric_name,
                metric.value,
                metric.unit,
                metric.timestamp.isoformat(),
                metric.source
            ))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Metric recorded: {metric.metric_name}")
            
            return {
                "metric_id": metric_id,
                "status": "recorded"
            }
        except Exception as e:
            self.logger.error(f"Failed to record metric: {e}")
            raise
    
    async def track_error(
        self,
        error_id: str,
        error_type: str,
        message: str,
        user_id: str = None,
        stack_trace: str = None
    ) -> Dict[str, Any]:
        """Track error event"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO error_events (error_id, user_id, error_type, message, stack_trace, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                error_id,
                user_id,
                error_type,
                message,
                stack_trace,
                datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            
            self.logger.warning(f"Error tracked: {error_type}")
            
            return {
                "error_id": error_id,
                "status": "tracked"
            }
        except Exception as e:
            self.logger.error(f"Failed to track error: {e}")
            raise
    
    async def track_feature_usage(
        self,
        feature_name: str,
        user_id: str
    ) -> Dict[str, Any]:
        """Track feature usage"""
        try:
            import uuid
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if feature usage exists
            cursor.execute(
                "SELECT feature_id FROM feature_usage WHERE feature_name = ? AND user_id = ?",
                (feature_name, user_id)
            )
            
            result = cursor.fetchone()
            
            if result:
                feature_id = result[0]
                cursor.execute(
                    "UPDATE feature_usage SET usage_count = usage_count + 1, last_used = ? WHERE feature_id = ?",
                    (datetime.now().isoformat(), feature_id)
                )
            else:
                feature_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO feature_usage (feature_id, feature_name, user_id, usage_count, last_used)
                    VALUES (?, ?, ?, 1, ?)
                """, (feature_id, feature_name, user_id, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            
            return {
                "feature_name": feature_name,
                "status": "tracked"
            }
        except Exception as e:
            self.logger.error(f"Failed to track feature: {e}")
            raise


class AnalyticsReporter:
    """Generate analytics reports"""
    
    def __init__(self, store: AnalyticsStore):
        self.store = store
        self.logger = logging.getLogger("AnalyticsReporter")
    
    async def get_usage_stats(
        self,
        days: int = 30,
        user_id: str = None
    ) -> Dict[str, Any]:
        """Get usage statistics"""
        try:
            conn = sqlite3.connect(self.store.db_path)
            cursor = conn.cursor()
            
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            if user_id:
                cursor.execute("""
                    SELECT event_type, COUNT(*) as count
                    FROM usage_events
                    WHERE timestamp >= ? AND user_id = ?
                    GROUP BY event_type
                """, (since_date, user_id))
            else:
                cursor.execute("""
                    SELECT event_type, COUNT(*) as count
                    FROM usage_events
                    WHERE timestamp >= ?
                    GROUP BY event_type
                """, (since_date,))
            
            rows = cursor.fetchall()
            conn.close()
            
            stats = {
                "period_days": days,
                "events": {}
            }
            
            for row in rows:
                stats["events"][row[0]] = row[1]
            
            return stats
        except Exception as e:
            self.logger.error(f"Failed to get usage stats: {e}")
            return {}
    
    async def get_performance_stats(
        self,
        metric_name: str = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get performance statistics"""
        try:
            conn = sqlite3.connect(self.store.db_path)
            cursor = conn.cursor()
            
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            if metric_name:
                cursor.execute("""
                    SELECT metric_name, AVG(value) as avg_value, MIN(value) as min_value, MAX(value) as max_value
                    FROM performance_metrics
                    WHERE timestamp >= ? AND metric_name = ?
                    GROUP BY metric_name
                """, (since_date, metric_name))
            else:
                cursor.execute("""
                    SELECT metric_name, AVG(value) as avg_value, MIN(value) as min_value, MAX(value) as max_value
                    FROM performance_metrics
                    WHERE timestamp >= ?
                    GROUP BY metric_name
                """, (since_date,))
            
            rows = cursor.fetchall()
            conn.close()
            
            stats = {
                "period_days": days,
                "metrics": {}
            }
            
            for row in rows:
                stats["metrics"][row[0]] = {
                    "average": round(row[1], 2),
                    "min": round(row[2], 2),
                    "max": round(row[3], 2)
                }
            
            return stats
        except Exception as e:
            self.logger.error(f"Failed to get performance stats: {e}")
            return {}
    
    async def get_error_summary(self, days: int = 30) -> Dict[str, Any]:
        """Get error summary"""
        try:
            conn = sqlite3.connect(self.store.db_path)
            cursor = conn.cursor()
            
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            # Get error types
            cursor.execute("""
                SELECT error_type, COUNT(*) as count
                FROM error_events
                WHERE timestamp >= ?
                GROUP BY error_type
                ORDER BY count DESC
            """, (since_date,))
            
            error_types = cursor.fetchall()
            
            # Get top errors
            cursor.execute("""
                SELECT error_type, message, COUNT(*) as count
                FROM error_events
                WHERE timestamp >= ?
                GROUP BY error_type, message
                ORDER BY count DESC
                LIMIT 10
            """, (since_date,))
            
            top_errors = cursor.fetchall()
            conn.close()
            
            return {
                "period_days": days,
                "total_errors": sum(e[1] for e in error_types),
                "error_types": [
                    {"type": e[0], "count": e[1]} for e in error_types
                ],
                "top_errors": [
                    {"type": e[0], "message": e[1], "count": e[2]} for e in top_errors
                ]
            }
        except Exception as e:
            self.logger.error(f"Failed to get error summary: {e}")
            return {}
    
    async def get_feature_adoption(self) -> Dict[str, Any]:
        """Get feature adoption stats"""
        try:
            conn = sqlite3.connect(self.store.db_path)
            cursor = conn.cursor()
            
            # Get total users
            cursor.execute("SELECT COUNT(DISTINCT user_id) FROM feature_usage")
            total_users = cursor.fetchone()[0]
            
            # Get feature stats
            cursor.execute("""
                SELECT feature_name, COUNT(DISTINCT user_id) as users, SUM(usage_count) as total_usage, MAX(last_used) as last_used
                FROM feature_usage
                GROUP BY feature_name
                ORDER BY users DESC
            """)
            
            features = cursor.fetchall()
            conn.close()
            
            adoption = {
                "total_users": total_users,
                "features": []
            }
            
            for feature in features:
                adoption["features"].append({
                    "name": feature[0],
                    "users": feature[1],
                    "usage_count": feature[2],
                    "adoption_rate": round((feature[1] / max(total_users, 1)) * 100, 2),
                    "last_used": feature[3]
                })
            
            return adoption
        except Exception as e:
            self.logger.error(f"Failed to get feature adoption: {e}")
            return {}


class AnalyticsService:
    """Complete analytics service"""
    
    def __init__(self, db_path: str = "/data/analytics.db"):
        self.store = AnalyticsStore(db_path)
        self.reporter = AnalyticsReporter(self.store)
        self.logger = logging.getLogger("AnalyticsService")
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle analytics request"""
        action = request.get("action")
        
        try:
            if action == "track_event":
                event = UsageEvent(
                    event_id=request.get("event_id"),
                    user_id=request.get("user_id"),
                    event_type=EventType(request.get("event_type")),
                    timestamp=datetime.now(),
                    metadata=request.get("metadata", {})
                )
                return await self.store.track_event(event)
            
            elif action == "record_metric":
                metric = PerformanceMetric(
                    metric_name=request.get("metric_name"),
                    value=float(request.get("value", 0)),
                    unit=request.get("unit", ""),
                    timestamp=datetime.now(),
                    source=request.get("source", "system")
                )
                return await self.store.record_metric(metric)
            
            elif action == "track_error":
                return await self.store.track_error(
                    request.get("error_id"),
                    request.get("error_type"),
                    request.get("message"),
                    request.get("user_id"),
                    request.get("stack_trace")
                )
            
            elif action == "track_feature":
                return await self.store.track_feature_usage(
                    request.get("feature_name"),
                    request.get("user_id")
                )
            
            elif action == "get_usage_stats":
                return await self.reporter.get_usage_stats(
                    request.get("days", 30),
                    request.get("user_id")
                )
            
            elif action == "get_performance_stats":
                return await self.reporter.get_performance_stats(
                    request.get("metric_name"),
                    request.get("days", 30)
                )
            
            elif action == "get_error_summary":
                return await self.reporter.get_error_summary(request.get("days", 30))
            
            elif action == "get_feature_adoption":
                return await self.reporter.get_feature_adoption()
            
            else:
                return {"error": f"Unknown action: {action}"}
        
        except Exception as e:
            self.logger.error(f"Analytics request error: {e}")
            return {"error": str(e), "status": "error"}


# Export
__all__ = [
    "AnalyticsService",
    "AnalyticsStore",
    "AnalyticsReporter",
    "UsageEvent",
    "PerformanceMetric",
    "FeatureAdoption",
    "EventType"
]
