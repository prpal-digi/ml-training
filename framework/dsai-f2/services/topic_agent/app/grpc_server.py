import grpc
from concurrent import futures
import logging

from app.proto import topic_pb2
from app.proto import topic_pb2_grpc
from app.streams.inference import run_zero_shot_classification
from app.config.config import MODEL_CONFIG
from app.config.constants import LABEL, SCORE, LABELS, SCORES, PORT      
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TopicService(topic_pb2_grpc.TopicServiceServicer):

    def ClassifyTopic(self, request, context):
        logger.info(f"Received classification request for correlation_id: {request.correlation_id}")
        
        try:
            result = run_zero_shot_classification(
                request.raw_query,
                MODEL_CONFIG,
                "candidate_labels"
            )

            if isinstance(result, list):
                labels = [r[LABEL] for r in result]
                scores = [r[SCORE] for r in result]
            else:
                labels = result.get(LABELS, [])
                scores = result.get(SCORES, [])
            logger.info("after calling") 
            response = topic_pb2.TopicModelOutput(
                correlation_id=request.correlation_id,
                primary_topic=labels[0] if labels else "",
                confidence_score=float(scores[0]) if scores else 0.0,
            )      
            
            logger.info(f"Classification successful: {response.primary_topic}")
            return response
            
        except Exception as e:
            logger.error(f"Classification failed: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Classification error: {str(e)}")
            return topic_pb2.TopicModelOutput()

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    topic_pb2_grpc.add_TopicServiceServicer_to_server(
        TopicService(), server
    )
    server.add_insecure_port(PORT)
    logger.info("🚀 Topic gRPC Server starting on port 50052")
    server.start()
    logger.info("✅ Topic gRPC Server running")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()