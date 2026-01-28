"""
Core abstraction layer for Universal AI Data Framework
"""
from core.base_engine import IDataEngine
from core.base_connector import IBaseConnector
from core.base_plugin import IBaseComponent
from core.engine_factory import EngineFactory
from core.pipeline_manager import PipelineChainBuilder
from core.job_context import JobContext, JobType, SourceType
from core.connection_factory import ConnectionFactory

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