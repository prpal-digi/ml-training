# router/orchestration_router.py
import aiohttp
import asyncio  # ← CRITICAL: Must import asyncio!
import yaml
from typing import Dict, Any, List
from pathlib import Path
import os

ROOT_DIR = Path(os.getcwd())
CONFIG_PATH = ROOT_DIR / "config" / "api_config.yaml"


def load_config(path=CONFIG_PATH) -> Dict[str, Any]:
    """Load YAML configuration"""
    with open(path, "r") as fh:
        return yaml.safe_load(fh)


class OrchestrationRouter:
    """
    Dynamic routing layer that calls agents based on topic classification.
    """

    def __init__(self, config_path=None):
        self.config = load_config(config_path or CONFIG_PATH)
        self.agents_cfg = self.config.get("agents", {})
        self.routing_cfg = self.config.get("routing", {})

        # Build label → route mapping
        self.label_to_route = {
            label.lower(): conf.get("route", [])
            for label, conf in self.routing_cfg.items()
        }
        
        print(f"[ROUTER INIT] Loaded {len(self.label_to_route)} routing rules")
        print(f"[ROUTER INIT] Available agents: {list(self.agents_cfg.keys())}")

    def _extract_labels(self, metadata: Dict[str, Any]) -> List[str]:
        """Extract topic labels from metadata.agents.topic_model"""
        labels = []
        
        # Navigate to agents.topic_model
        agents = metadata.get("agents", {})
        topic_model = agents.get("topic_model", {})
        
        # 1) Primary topic (highest priority)
        primary = topic_model.get("primary_topic")
        if primary:
            labels.append(primary.lower())
            print(f"[ROUTER] ✓ Primary topic: {primary}")
        
        # 2) Candidate labels (fallback)
        candidates = topic_model.get("candidate_labels", [])
        for c in candidates:
            label = str(c).lower()
            if label not in labels:
                labels.append(label)
        
        print(f"[ROUTER] Extracted {len(labels)} label(s): {labels}")
        return labels

    def _detect_routes(self, labels: List[str]) -> List[str]:
        """Map labels to agent routes based on routing config"""
        routes = set()
        
        for label in labels:
            if label in self.label_to_route:
                agent_list = self.label_to_route[label]
                for agent in agent_list:
                    routes.add(agent)
                print(f"[ROUTER] '{label}' → {agent_list}")
        
        result = list(routes)
        print(f"[ROUTER] Final agents to call: {result}")
        return result

    async def _call_agent(
        self, 
        session: aiohttp.ClientSession, 
        agent_name: str, 
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call a single agent endpoint.
        
        Returns:
            dict with keys: status, agent, result/error
        """
        url = self.agents_cfg.get(agent_name)
        
        print(f"\n[ROUTER] → Calling '{agent_name}'")
        print(f"[ROUTER]   URL: {url}")
        
        if not url:
            error_msg = f"No endpoint configured for '{agent_name}'"
            print(f"[ROUTER]   ✗ {error_msg}")
            return {
                "status": "failed",
                "agent": agent_name,
                "error": error_msg
            }

        try:
            async with session.post(url, json=payload, timeout=30) as resp:
                print(f"[ROUTER]   Status: {resp.status}")
                
                resp.raise_for_status()
                
                # Try to parse JSON response
                try:
                    data = await resp.json()
                    print(f"[ROUTER]   ✓ Success (JSON)")
                    
                    # Standardize response format
                    return {
                        "status": "success",
                        "agent": agent_name,
                        "result": data.get("result", data)
                    }
                    
                except Exception:
                    # If JSON parsing fails, return raw text
                    text = await resp.text()
                    print(f"[ROUTER]   ✓ Success (text)")
                    return {
                        "status": "success",
                        "agent": agent_name,
                        "result": {"raw": text}
                    }
                    
        except aiohttp.ClientError as e:
            error_msg = f"HTTP error: {str(e)}"
            print(f"[ROUTER]   ✗ {error_msg}")
            return {
                "status": "failed",
                "agent": agent_name,
                "error": error_msg
            }
            
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"[ROUTER]   ✗ {error_msg}")
            return {
                "status": "failed",
                "agent": agent_name,
                "error": error_msg
            }

    async def process_message_async_orchestration(
        self, 
        request: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Main orchestration entry point.
        
        Expected request structure:
        {
            "correlation_id": "...",
            "raw_query": "...",
            "metadata": {
                "agents": {
                    "topic_model": {
                        "primary_topic": "...",
                        "candidate_labels": [...]
                    }
                }
            }
        }
        """
        print("\n" + "="*70)
        print("[[[[[[[[[[[[[[[[[ROUTER] ORCHESTRATION START")
        print("="*70)
        
        # Extract request fields
        correlation_id = request.get("correlation_id", "unknown")
        raw_query = request.get("raw_query", "")
        metadata = request.get("metadata", {})
        
        print(f"[ROUTER] Correlation ID: {correlation_id}")
        print(f"[ROUTER] Query: {raw_query[:100]}...")

        # Step 1: Extract topic labels
        labels = self._extract_labels(metadata)
        
        # Step 2: Determine which agents to call
        if not labels:
            print("[ROUTER] ⚠️  No labels found, defaulting to 'rag'")
            targets = ["rag"]
        else:
            targets = self._detect_routes(labels)
            
            if not targets:
                print("[ROUTER] ⚠️  No routes matched, defaulting to 'rag'")
                targets = ["rag"]

        # Step 3: Prepare payload for agents
        agent_payload = {
            "correlation_id": correlation_id,
            "raw_query": raw_query,
            "agent_metadata": metadata.get("agents", {})
        }

        # Step 4: Call agents in parallel
        print(f"\n[ROUTER] Calling {len(targets)} agent(s) in parallel...")
        
        async with aiohttp.ClientSession() as session:
            # Create coroutine tasks for each agent
            tasks = [
                self._call_agent(session, target, agent_payload)
                for target in targets
            ]
            
            # ✅ CRITICAL FIX: Use asyncio.gather, NOT session.gather!
            results_list = await asyncio.gather(*tasks, return_exceptions=True)

        # Step 5: Process results
        results = {}
        for i, target in enumerate(targets):
            result = results_list[i]
            
            # Handle exceptions from gather
            if isinstance(result, Exception):
                print(f"[ROUTER] ✗ Exception for '{target}': {result}")
                results[target] = {
                    "status": "failed",
                    "agent": target,
                    "error": str(result)
                }
            else:
                results[target] = result

        # Step 6: Merge results
        merged_messages = []
        merged_data = {}
        merged_errors = []

        for agent_name, res in results.items():
            if res.get("status") == "success":
                result_data = res.get("result", {})
                
                # Extract text if available
                if isinstance(result_data, dict):
                    text = result_data.get("text", "")
                    if text:
                        merged_messages.append(f"[{agent_name.upper()}] {text}")
                    
                    merged_data[agent_name] = result_data
                else:
                    # Non-dict result
                    merged_messages.append(f"[{agent_name.upper()}] {str(result_data)}")
                    merged_data[agent_name] = {"raw": str(result_data)}
                    
            else:
                # Failed agent
                error = res.get("error", "Unknown error")
                merged_errors.append({
                    "agent": agent_name,
                    "error": error
                })
                print(f"[ROUTER] Error from '{agent_name}': {error}")

        # Step 7: Build final response
        final_answer = " | ".join(merged_messages) if merged_messages else "No response from agents"
        
        response = {
            "correlation_id": correlation_id,
            "raw_query": raw_query,
            "metadata": {
                "final_answer": final_answer,
                "agents_called": targets,
                "agents_successful": [k for k, v in results.items() if v.get("status") == "success"],
                "data": merged_data,
                "errors": merged_errors if merged_errors else None,
                "original_labels": labels
            }
        }

        print("\n[ROUTER] ORCHESTRATION COMPLETE")
        print(f"[ROUTER] Agents called: {targets}")
        print(f"[ROUTER] Successful: {len(response['metadata']['agents_successful'])}/{len(targets)}")
        print(f"[ROUTER] Answer: {final_answer[:100]}...")
        print("="*70 + "\n")

        return response