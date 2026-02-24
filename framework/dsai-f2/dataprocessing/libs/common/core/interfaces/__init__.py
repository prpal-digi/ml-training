"""
Core abstraction layer for Universal AI Data Framework
"""
from .base_engine import IDataEngine
from .base_connector import IBaseConnector
from .base_plugin import IBaseComponent
from .engine_factory import EngineFactory
from .pipeline_manager import PipelineChainBuilder
from .job_context import JobContext, JobType, SourceType
from .connection_factory import ConnectionFactory

__all__ = [
    'IDataEngine',
    'IBaseConnector',
    'IBaseComponent',
    'EngineFactory',
    'PipelineChainBuilder',
    'JobContext',
    'JobType',
    'SourceType',
    'ConnectionFactory'
]