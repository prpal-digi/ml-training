
from pyflink.datastream.connectors.kafka import KafkaSource, KafkaSink, KafkaOffsetsInitializer
from pyflink.common.serialization import SimpleStringSchema
from ..config.settings import KAFKA_BOOTSTRAP

def create_kafka_source(topic_name: str,
                        bootstrap_servers: str = None,
                        group_id: str = 'pyflink-routing-group',
                        starting_offsets: KafkaOffsetsInitializer = None) -> KafkaSource:
    if bootstrap_servers is None:
        bootstrap_servers = KAFKA_BOOTSTRAP
    if starting_offsets is None:
        starting_offsets = KafkaOffsetsInitializer.earliest()

    return (
        KafkaSource.builder()
        .set_bootstrap_servers(bootstrap_servers)
        .set_topics(topic_name)
        .set_group_id(group_id)
        .set_starting_offsets(starting_offsets)
        .set_value_only_deserializer(SimpleStringSchema())
        .build()
    )

def create_kafka_sink(topic_name: str, bootstrap_servers: str = None) -> KafkaSink:
    if bootstrap_servers is None:
        bootstrap_servers = KAFKA_BOOTSTRAP
    # minimal sink builder; user should customize serialization as needed
    return (
        KafkaSink.builder()
        .set_bootstrap_servers(bootstrap_servers)
        .set_record_serializer(
            # Use SimpleStringSchema for values (requires Java-side wrapper)
            # In real deployment, use KafkaRecordSerializationSchema builder with serializers.
            None
        )
        .build()
    )
