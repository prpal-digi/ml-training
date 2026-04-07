import grpc
from concurrent import futures
import logging
import time

from app.proto import guardrail_pb2
from app.proto import guardrail_pb2_grpc
from app.gaurdrail.pipeline import GuardrailsPipeline
from google.protobuf.struct_pb2 import Struct
from otel import setup_otel, get_tracer,get_meter
from config.config import GUARDRAIL_CLIENT_PORT
setup_otel("gaurdrail-agent")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize once at startup — same as FastAPI does
pipeline = GuardrailsPipeline()
tracer = get_tracer(__name__)
meter  = get_meter(__name__)
# ✅ Define histogram once at module level — records response time distribution
request_duration = meter.create_histogram(
    name="grpc.server.duration",
    description="gRPC request duration in milliseconds",
    unit="ms"
)

# ✅ Optional — count total requests
request_counter = meter.create_counter(
    name="grpc.server.requests.total",
    description="Total number of gRPC requests received"
)

# ✅ Define histogram once at module level — records response time distribution
request_duration = meter.create_histogram(
    name="grpc.server.duration",
    description="gRPC request duration in milliseconds",
    unit="ms"
)

# ✅ Optional — count total requests
request_counter = meter.create_counter(
    name="grpc.server.requests.total",
    description="Total number of gRPC requests received"
)
class GuardrailService(guardrail_pb2_grpc.GuardrailServiceServicer):

    async def CheckGuardrails(self, request, context):
        start = time.time()

        logger.info(f"[➡️ Guardrail] Received request for ID: {request.correlation_id}")

        try:
            result = await pipeline.process(request.raw_query)

            # ✅ Build guardrail_results repeated field
            guardrail_results = []
            for gr in result.get("guardrail_results", []):
                gr_struct = Struct()
                gr_struct.update(gr.get("result", {}))
                guardrail_results.append(
                    guardrail_pb2.GuardrailResult(
                        guardrail=gr.get("guardrail", ""),
                        result=gr_struct
                    )
                )

            # ✅ Build issues repeated field
            issues = []
            for issue in result.get("issues", []) or []:
                issue_struct = Struct()
                if isinstance(issue, dict):
                    issue_struct.update(issue)
                else:
                    issue_struct.update({"value": str(issue)})
                issues.append(issue_struct)

            # ✅ Build LLMInfo
            llm_info = None
            if result.get("llm_info"):
                llm = result["llm_info"]
                usage_struct = Struct()
                if llm.get("usage"):
                    usage_struct.update(llm["usage"])
                llm_info = guardrail_pb2.LLMInfo(
                    provider=llm.get("provider", ""),
                    model=llm.get("model", ""),
                    usage=usage_struct,
                    error=llm.get("error", "")
                )

            response = guardrail_pb2.GuardrailResponse(
                correlation_id=request.correlation_id,
                allowed=result.get("allowed", False),
                response=result.get("response") or "",
                reason=result.get("reason") or "",
                message=result.get("message") or "",
                issues=issues,
                guardrail_results=guardrail_results,
                blocked_by=result.get("blocked_by") or "",
                llm_info=llm_info
            )
            logger.info(request_duration.record((time.time() - start) * 1000,
             {"method": "Guardrail", "status": "success"}))
            logger.info(f"[✅ Guardrail] allowed={response.allowed} for ID: {request.correlation_id}")
            return response

        except Exception as e:
            logger.error(f"❌ Guardrail processing failed: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Guardrail error: {str(e)}")
            return guardrail_pb2.GuardrailResponse()


def serve():
    server = grpc.aio.server()
    guardrail_pb2_grpc.add_GuardrailServiceServicer_to_server(GuardrailService(), server)
    server.add_insecure_port(GUARDRAIL_CLIENT_PORT)
    logger.info("🚀 Guardrail gRPC Server starting on port 50055")
    return server


async def main():
    server = serve()
    await server.start()
    logger.info("✅ Guardrail gRPC Server running on port 50055")
    await server.wait_for_termination()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())