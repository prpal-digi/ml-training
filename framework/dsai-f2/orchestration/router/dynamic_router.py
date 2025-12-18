# router/dynamic_router.py
import json
from pyflink.datastream import KeyedProcessFunction
from typing import Dict, Any
from model.flink_event import FlinkEvent

class DynamicRouterProcessFunction(KeyedProcessFunction):
    """
    Emits a dict to the main output with a `route` key.
    Example emitted value:
        {"route": "RAG", "payload": {...}}
    """

    def process_element(self, event: FlinkEvent, ctx, out):
        # read intent
        intent = event.metadata.get('intent', 'UNKNOWN')

        # block/prohibited
        if intent == 'PROHIBITED':
            event.add_analysis("Router", {"verdict": "BLOCKED"})
            reply = self._create_reply_event(event, "Refusal: Request violates policy.")
            out.collect({"route": "REPLY", "payload": reply})
            return

        # action
        if "ORDER_STATUS" in intent or "CHECK_INVENTORY" in intent:
            action_cmd = self._create_action_command(event, "CHECK_STATUS")
            out.collect({"route": "ACTION", "payload": action_cmd})
            return

        # predict
        if "PREDICT" in intent or "FORECAST" in intent:
            predict_cmd = self._create_predict_command(event, "RUN_PREDICTION")
            out.collect({"route": "PREDICT", "payload": predict_cmd})
            return

        # faq / rag / default
        rag_cmd = self._create_rag_command(event, "RUN_RAG_SYNTHESIS")
        out.collect({"route": "RAG", "payload": rag_cmd})

    # helper functions (same as earlier)
    def _create_reply_event(self, event: FlinkEvent, content: str) -> Dict[str, Any]:
        return {"correlation_id": event.correlation_id, "user_id": event.user_id, "final_answer": content, "status": "COMPLETED"}

    def _create_rag_command(self, event: FlinkEvent, command: str) -> Dict[str, Any]:
        return {"correlation_id": event.correlation_id, "user_id": event.user_id, "user_roles": event.user_roles,
                "query": event.raw_query, "metadata": event.metadata}

    def _create_action_command(self, event: FlinkEvent, command: str) -> Dict[str, Any]:
        entities = event.metadata.get('extracted_entities', {})
        order_id = entities.get('order_id', event.raw_query)
        return {"correlation_id": event.correlation_id, "user_id": event.user_id, "command": command, "order_id": order_id}

    def _create_predict_command(self, event: FlinkEvent, command: str) -> Dict[str, Any]:
        entities = event.metadata.get('extracted_entities', {})
        customer_key = entities.get('customer_id', event.user_id)
        return {"correlation_id": event.correlation_id, "customer_key": customer_key, "command": command}
