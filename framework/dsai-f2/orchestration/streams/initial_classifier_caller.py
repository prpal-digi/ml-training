from .base_async_caller import BaseAsyncCaller
from  config.settings import TOPIC_MODEL_URL, SENTIMENT_URL, NER_URL

class InitialClassifierCaller(BaseAsyncCaller):
    async def process(self, event):
        text = event.raw_query or ""
        results = await asyncio.gather(
            self._call_api(TOPIC_MODEL_URL, {"text": text, "correlation_id": event.correlation_id}),
            self._call_api(SENTIMENT_URL, {"text": text, "correlation_id": event.correlation_id}),
            self._call_api(NER_URL, {"text": text, "correlation_id": event.correlation_id}),
        )
        topic_result, sentiment_result, ner_result = results

        if isinstance(topic_result, dict) and not topic_result.get('error'):
            event.metadata['intent'] = topic_result.get('primary_topic') or topic_result.get('labels', [None])[0]

        event.add_analysis('TopicModel', topic_result)
        event.add_analysis('Sentiment', sentiment_result)
        event.add_analysis('NER', ner_result)

        return event
