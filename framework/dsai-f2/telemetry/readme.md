## kubectl create namespace otel-demo
## kubectl config set-context --current --namespace=otel-demo
## kubectl get svc

## To run in local, port setting to MS
    kubectl port-forward svc/otel-collector  8080:8080

## Elasticsearch
    http://localhost:9200/otel-logs*/_search?pretty
    http://localhost:9200/otel-logs/_search

    curl http://localhost:9200/_cat/indices?v


## Jaeger
    http://localhost:16686/search

## Prometheus
    http://localhost:9090/

## Docker
    docker-compose up --build
    docker-compose down
