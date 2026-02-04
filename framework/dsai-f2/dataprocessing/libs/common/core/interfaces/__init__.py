"""
Core abstraction layer for Universal AI Data Framework
"""
from core.interfaces.base_engine import IDataEngine
from core.interfaces.base_connector import IBaseConnector
from core.interfaces.base_plugin import IBaseComponent
from core.interfaces.engine_factory import EngineFactory
from core.interfaces.pipeline_manager import PipelineChainBuilder
from core.interfaces.job_context import JobContext, JobType, SourceType
from core.interfaces.connection_factory import ConnectionFactory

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