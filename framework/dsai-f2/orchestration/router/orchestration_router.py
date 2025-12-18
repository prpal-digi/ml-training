# # router/orchestration_router.py
# import re
# import aiohttp
# import yaml
# import json
# from typing import Dict, Any, List, Tuple, Optional
# from pathlib import Path
# import os
# from datetime import datetime
# from model.response_model import ResponseModel, FileItem
# import time

# ROOT_DIR = Path(os.getcwd())
# CONFIG_PATH = ROOT_DIR / "config" / "api_config.yaml"

# def load_config(path=CONFIG_PATH) -> Dict[str, Any]:
#     with open(path, "r") as fh:
#         return yaml.safe_load(fh)

# class OrchestrationRouter:
#     def __init__(self, config_path: Optional[Path] = None):
#         self.config = load_config(config_path or CONFIG_PATH)
#         self.agents_cfg = self.config.get("agents", {})
#         self.routing_cfg = self.config.get("routing", {})
#         self.behavior = self.config.get("behavior", {"concurrent_calls": True, "single_intent_mode": False})

#         # build label->intent mapping for quick lookup
#         self.label_to_intent = {}
#         for intent_name, iconf in self.routing_cfg.items():
#             for label in iconf.get("labels", []):
#                 self.label_to_intent[label.lower()] = intent_name

#     async def _call_agent(self, session: aiohttp.ClientSession, agent_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
#         """
#         Call configured agent endpoint if present, otherwise return a dummy 'called' response.
#         """
#         url = self.agents_cfg.get(agent_name)
#         # If no endpoint configured, return dummy success noting agent was called
#         if not url:
#             return {"status": "success", "result": {"message": f"{agent_name} called (no endpoint configured)"}}

#         try:
#             async with session.post(url, json=payload, timeout=10) as resp:
#                 try:
#                     resp.raise_for_status()
#                 except Exception:
#                     # try to collect body even on non-2xx
#                     text = await resp.text()
#                     return {"status": "failed", "error": f"HTTP {resp.status}", "body": text}
#                 # try parse JSON
#                 try:
#                     data = await resp.json()
#                 except Exception:
#                     data = {"raw": await resp.text()}
#                 return {"status": "success", "result": data}
#         except Exception as e:
#             # network/timeout/etc -> return failed but keep processing
#             return {"status": "failed", "error": str(e)}

#     def _labels_from_topic_output(self, agent_metadata: Dict[str, Any]) -> List[str]:
#         topic = agent_metadata.get("topic_model") or {}
#         # agent metadata may be in form {"status":"success","result": {...}}
#         candidate_labels = []
#         if isinstance(topic, dict):
#             res = topic.get("result") or topic
#             # try multiple shapes: result.candidate_labels or candidate_labels
#             candidate_labels = res.get("candidate_labels") or res.get("labels") or []
#         return [str(l).lower() for l in candidate_labels]

#     def _intent_from_labels(self, labels: List[str]) -> List[str]:
#         intents = []
#         for lab in labels:
#             intent = self.label_to_intent.get(lab)
#             if intent:
#                 intents.append(intent)
#         return intents

#     async def process_message_async_orchestration(self, request: Any) -> Dict[str, Any]:
#         """
#         request should be RequestModel-like object or dict containing:
#           - raw_text_query or raw_query
#           - correlation_id
#           - user_id
#           - execution_params.agent_metadata (topic_model, ner, etc.)
#         """
#         start_time = time.time()
#         # normalize incoming request
#         if isinstance(request, dict):
#             raw_query = (request.get("raw_text_query") or request.get("raw_query") or "").strip()
#             correlation_id = request.get("correlation_id")
#             user_id = request.get("user_id")
#             exec_params = (request.get("execution_params") or request.get("metadata") or {})
#         else:
#             # likely a Pydantic RequestModel
#             raw_query = (getattr(request, "raw_text_query", None) or getattr(request, "raw_query", "") or "").strip()
#             correlation_id = getattr(request, "correlation_id", None)
#             user_id = getattr(request, "user_id", None)
#             exec_params = getattr(request, "execution_params", None) or getattr(request, "metadata", None) or {}

#         agent_metadata = exec_params.get("agent_metadata", {}) if isinstance(exec_params, dict) else {}

#         lower_query = (raw_query or "").lower()

#         # 1) detect intents from topic_model labels first
#         candidate_labels = self._labels_from_topic_output(agent_metadata)
#         detected_intents = self._intent_from_labels(candidate_labels)

#         # 2) explicit keyword override for predict/forecast (highest priority)
#         if re.search(r"\b(predict|forecast)\b", lower_query):
#             detected_intents.insert(0, "prediction_forecast")

#         # 3) if no detected intent from labels try fallback by scanning labels in routing cfg
#         if not detected_intents:
#             for label, intent_name in self.label_to_intent.items():
#                 if label in lower_query:
#                     detected_intents.append(intent_name)

#         # 4) Build routing decisions (simple for now, you will expand in config)
#         route_rag = False
#         route_api = False
#         route_custom = False

#         # If prediction intent present -> custom model only
#         if "prediction_forecast" in detected_intents:
#             route_custom = True
#         else:
#             # if order_status present and 'refund' in raw query -> both
#             if "order_status" in detected_intents or "order_status" in [i.lower() for i in detected_intents]:
#                 if re.search(r"\b(refund|refunds|returned|return)\b", lower_query):
#                     route_api = True
#                     route_rag = True
#                 else:
#                     route_api = True
#             elif "general_inquiry" in detected_intents:
#                 route_rag = True
#             else:
#                 # fallback: if any label is present and mapping says both, respect it
#                 # simple default: fallback to RAG
#                 route_rag = True

#         tasks_executed = []
#         calls = []
#         results: Dict[str, Any] = {}
#         async with aiohttp.ClientSession() as session:
#             # call API
#             if route_api:
#                 tasks_executed.append("api")
#                 payload = {
#                     "correlation_id": correlation_id,
#                     "user_id": user_id,
#                     "raw_query": raw_query,
#                     "agent_metadata": agent_metadata
#                 }
#                 api_res = await self._call_agent(session, "api", payload)
#                 calls.append({"task": "api", "result": api_res})
#                 results["api"] = api_res

#             # call RAG
#             if route_rag:
#                 tasks_executed.append("rag")
#                 payload = {
#                     "correlation_id": correlation_id,
#                     "user_id": user_id,
#                     "raw_query": raw_query,
#                     "agent_metadata": agent_metadata
#                 }
#                 rag_res = await self._call_agent(session, "rag", payload)
#                 calls.append({"task": "rag", "result": rag_res})
#                 results["rag"] = rag_res

#             # call custom model
#             if route_custom:
#                 tasks_executed.append("custom_model")
#                 payload = {
#                     "correlation_id": correlation_id,
#                     "user_id": user_id,
#                     "raw_query": raw_query,
#                     "agent_metadata": agent_metadata
#                 }
#                 custom_res = await self._call_agent(session, "custom_model", payload)
#                 calls.append({"task": "custom_model", "result": custom_res})
#                 results["custom_model"] = custom_res

#         # 5) Smart Merge (Option C)
#         # Prefer structured API data for `data`, append RAG explanatory message to `message`.
#         merged_data = {}
#         merged_message_parts: List[str] = []
#         merged_files: List[Any] = []
#         merged_errors: List[Any] = []
#         merged_source_citations: List[Any] = []

#         # API contributes structured data if present
#         api_r = results.get("api")
#         if api_r and api_r.get("status") == "success":
#             api_result = api_r.get("result", {})
#             # copy any dict content into data (if result is dict)
#             if isinstance(api_result, dict):
#                 merged_data.update(api_result)
#             else:
#                 merged_message_parts.append(str(api_result))

#         # RAG contributes explanatory text and citations
#         rag_r = results.get("rag")
#         if rag_r and rag_r.get("status") == "success":
#             rag_result = rag_r.get("result", {})
#             # common shapes: {"message": "...", "summary": "...", "source_citations": [...]}
#             if isinstance(rag_result, dict):
#                 # message-like fields
#                 msg = rag_result.get("message") or rag_result.get("summary") or rag_result.get("text")
#                 if msg:
#                     merged_message_parts.append(str(msg))
#                 # append extracted fields if any into data but avoid overwriting api keys
#                 possible_data = rag_result.get("extracted_fields") or rag_result.get("data") or {}
#                 if isinstance(possible_data, dict):
#                     for k, v in possible_data.items():
#                         if k not in merged_data:
#                             merged_data[k] = v
#                 # files and citations
#                 files = rag_result.get("files") or []
#                 if isinstance(files, list):
#                     merged_files.extend(files)
#                 citations = rag_result.get("source_citations") or []
#                 if isinstance(citations, list):
#                     merged_source_citations.extend(citations)
#             else:
#                 merged_message_parts.append(str(rag_result))

#         # custom model result handling
#         custom_r = results.get("custom_model")
#         if custom_r and custom_r.get("status") == "success":
#             custom_result = custom_r.get("result", {})
#             if isinstance(custom_result, dict):
#                 # merge prediction results under 'prediction' key
#                 merged_data.setdefault("prediction", custom_result)
#                 # also message
#                 msg = custom_result.get("message") or custom_result.get("summary")
#                 if msg:
#                     merged_message_parts.append(str(msg))
#             else:
#                 merged_message_parts.append(str(custom_result))

#         # collect errors from any failed calls
#         for task_name, call_info in results.items():
#             if call_info.get("status") != "success":
#                 merged_errors.append({"task": task_name, "error": call_info.get("error")})

#         # Final assembled message: join message parts, try to prefer API text first then rag
#         # Use some heuristics: if api returned explicit 'message' prefer it first
#         api_msg = None
#         if api_r and api_r.get("status") == "success":
#             ar = api_r.get("result", {})
#             if isinstance(ar, dict):
#                 api_msg = ar.get("message") or ar.get("text") or None
#         if api_msg:
#             merged_message = " ".join([api_msg] + [p for p in merged_message_parts if p != api_msg])
#         else:
#             merged_message = " ".join(merged_message_parts)

#         # build final_output string for backward compat
        
#         final_output = merged_message or json.dumps(merged_data) or ""

#         # Detect result type
#         if merged_data and merged_files:
#             result_type = "mixed"
#         elif merged_files:
#             result_type = "files"
#         elif merged_data:
#             result_type = "json"
#         elif merged_message:
#             result_type = "text"
#         else:
#             result_type = "error"

#         # Convert files into FileItem list
#         file_items = []
#         for f in merged_files:
#             if isinstance(f, dict):
#                 file_items.append(FileItem(
#                     file_name=f.get("file_name", "unknown"),
#                     file_type=f.get("file_type", "unknown"),
#                     size=f.get("size", 0),
#                     content=f.get("content"),
#                     url=f.get("url")
#                 ))

#         # Build ResponseModel-compatible fields
#         response_model = ResponseModel(
#             correlation_id=correlation_id,
#             user_id=user_id,
#             auth_token=None,

#             response_timestamp=datetime.utcnow(),

#             status="SUCCESS" if not merged_errors else "FAILURE",
#             result_type=result_type,
#             result=merged_data if merged_data else None,
#             message=merged_message or None,
#             files=file_items if file_items else None,
#             errors=merged_errors if merged_errors else None,
#             source_citations=merged_source_citations if merged_source_citations else None,

#             rbac=None,
#             processing_time_ms=int((time.time() - start_time) * 1000)
#         )

#         return response_model.model_dump()

# orchestration_router.py
import aiohttp
import yaml
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime
import os
import json
from model.response_model import ResponseModel, FileItem
from model.request_model import RequestModel  
from router import  RouterRequest as router_request
from model.flink_object import FlinkEvent, Metadata,Agents

ROOT_DIR = Path(os.getcwd())
CONFIG_PATH = ROOT_DIR / "config" / "api_config.yaml"


def load_config(path=CONFIG_PATH) -> Dict[str, Any]:
    with open(path, "r") as fh:
        return yaml.safe_load(fh)


class OrchestrationRouter:
    """
    Clean, fully dynamic routing layer.
    Routing is 100% config driven:
        routing:
          order status:
            route: ["api"]

          product complaint:
            route: ["rag", "api"]

          billing issue:
            route: ["api"]

          technical support:
            route: ["rag"]

          general inquiry:
            route: ["rag"]

          prediction_forecast:
            route: ["custom"]
    """

    def __init__(self, config_path=None):
        self.config = load_config(config_path or CONFIG_PATH)
        self.agents_cfg = self.config.get("agents", {})
        self.routing_cfg = self.config.get("routing", {})

        # map label → route list
        self.label_to_route = {
            label.lower(): conf.get("route", [])
            for label, conf in self.routing_cfg.items()
        }

    # -------------------------------
    # Dynamic label extraction
    # -------------------------------
    def _extract_labels(self, exec_params: Dict[str, Any]) -> List[str]:
        labels = []

        # 1) Preferred: primary topic
        topic = exec_params.get("topic", {})
        primary = topic.get("primary_topic")
        if primary:
            labels.append(primary.lower())

        # 2) Fallback: topic_model candidate labels
        agent_meta = exec_params.get("agent_metadata", {})
        topic_model = agent_meta.get("topic_model", {})
        candidate = topic_model.get("candidate_labels") or []

        for c in candidate:
            labels.append(str(c).lower())

        return labels

    # -------------------------------
    # Dynamic routing decision
    # -------------------------------
    def _detect_routes(self, labels: List[str]) -> List[str]:
        routes = set()
        for lab in labels:
            if lab in self.label_to_route:
                for r in self.label_to_route[lab]:
                    routes.add(r)
        return list(routes)

    # -------------------------------
    # Agent call
    # -------------------------------
    async def _call_agent(self, session, agent_name: str, request_payload: Dict[str, Any]):
        url = self.agents_cfg.get(agent_name)
        print(f"Calling agent '{agent_name}' at {url} with payload keys: {list(request_payload.keys())}")
        if not url:
            return {
                "status": "failed",
                "error": f"No endpoint configured for agent '{agent_name}'"
            }

        try:
            async with session.post(url, json=request_payload, timeout=8) as resp:
                resp.raise_for_status()
                try:
                    return await resp.json()
                except:
                    return {"status": "success", "result": {"raw": await resp.text()}}
        except Exception as e:
            return {"status": "failed", "error": str(e)}

    # -------------------------------
    # MAIN: Orchestration
    # -------------------------------
    async def process_message_async_orchestration(self, request: Any) -> Dict[str, Any]:

        # Always preserve original incoming RequestModel
        if isinstance(request, dict):
            full_req = request
            raw_query = request.get("raw_query", "")
            correlation_id = request.get("correlation_id")
            original_metadata = request.get("metadata", {})

            exec_params = request.get("metadata", {}).get("agents", {} ) or {}
            print("exec_params:", exec_params)

        # 1) Extract dynamic labels
        labels = self._extract_labels(exec_params)

        # 2) Map labels → routing targets (rag/api/custom)
        targets = self._detect_routes(labels)

        # 3) Call agents dynamically
        async with aiohttp.ClientSession() as session:
            results = {}
            for target in targets:
                result = await self._call_agent(session, target, full_req)
                results[target] = result

        # 4) Produce final merge (simple)
        merged_message = []
        merged_data = {}
        merged_errors = []

        for agent_name, res in results.items():
            if res.get("status") == "success":
                out = res.get("result", {})
                text = out.get("text")
                if text:
                    merged_message.append(f"[{agent_name.upper()}] {text}")

                # merge structured output
                merged_data[agent_name] = out

            else:
                merged_errors.append({"agent": agent_name, "error": res.get("error")})

        final_msg = " | ".join(merged_message) if merged_message else None

        metaobj=Metada
        response = router_request.RouterRequest.build(full_req)

        response = FlinkEvent  (
            correlation_id=correlation_id,
            raw_query=raw_query,
            metadata={  
                "final_answer": final_msg,
                "data": merged_data,
                "errors": merged_errors if merged_errors else None
            }
        )

        return response.model_dump()
