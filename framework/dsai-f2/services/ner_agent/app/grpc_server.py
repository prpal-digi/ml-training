import grpc
from concurrent import futures
import logging

from app.proto import ner_pb2
from app.proto import ner_pb2_grpc
from app.streams.inference import run_ner_inference
from app.config.config import NER_MODEL_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NERService(ner_pb2_grpc.NERServiceServicer):

    async def ExtractEntities(self, request, context):
        logger.info(f"[➡️ NER] Received request for ID: {request.correlation_id}")

        try:
            raw_ner_data = await run_ner_inference(request.raw_query)
            logger.debug(f"[DEBUG] Raw NER output: {raw_ner_data}")

            extracted_entities = []
            expected = {x.upper() for x in NER_MODEL_CONFIG.expected_entity_types}

            for entity_type, word_list in raw_ner_data.items():
                etype = entity_type.upper()

                if etype not in expected:
                    continue

                for word in word_list:
                    if word and isinstance(word, str):
                        extracted_entities.append(
                            ner_pb2.EntityDetail(
                                entity_type=etype,
                                word=word.strip(),
                                score=1.0
                            )
                        )

            logger.info(f"[✅ NER] Extracted {len(extracted_entities)} entities for ID: {request.correlation_id}")

            response = ner_pb2.EntityOutput(
                correlation_id=request.correlation_id,
                extracted_entities=extracted_entities,
            )
            # ✅ map<string, float> must be set after construction
            response.metadata["entity_count"] = float(len(extracted_entities))

            return response

        except Exception as e:
            logger.error(f"❌ NER extraction failed: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"NER error: {str(e)}")
            return ner_pb2.EntityOutput()


def serve():
    server = grpc.aio.server()
    ner_pb2_grpc.add_NERServiceServicer_to_server(NERService(), server)
    server.add_insecure_port("0.0.0.0:50054")
    logger.info("🚀 NER gRPC Server starting on port 50054")
    return server


async def main():
    server = serve()
    await server.start()
    logger.info("✅ NER gRPC Server running on port 50054")
    await server.wait_for_termination()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())