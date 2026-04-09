FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY protos/ ./protos/

# Generate gRPC files
RUN mkdir -p app/proto && \
    python -m grpc_tools.protoc \
        -I./protos \
        --python_out=./app/proto \
        --grpc_python_out=./app/proto \
        ./protos/sentiment.proto && \
    sed -i 's/^import sentiment_pb2 as sentiment__pb2/from . import sentiment_pb2 as sentiment__pb2/' \
        app/proto/sentiment_pb2_grpc.py && \
    touch ./app/proto/__init__.py && \
    echo "✅ Sentiment proto generated"

COPY app/ ./app/
COPY otel.py .

# Create __init__.py files
RUN touch app/__init__.py && \
    echo "from . import sentiment_pb2" > app/proto/__init__.py && \
    echo "from . import sentiment_pb2_grpc" >> app/proto/__init__.py && \
    echo "" >> app/proto/__init__.py && \
    echo "__all__ = ['sentiment_pb2', 'sentiment_pb2_grpc']" >> app/proto/__init__.py

EXPOSE 50053

CMD ["python", "-m", "app.grpc_server"]