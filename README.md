# gRPC Fault-Tolerant Address Lookup

A distributed, multi-container application that serves Madison, WI address lookups over HTTP with gRPC-backed storage, fault tolerance via replication and retries, and an LRU cache to reduce load on backend servers.

## Architecture

```
Client (HTTP)
     │
     ▼
┌─────────────┐     gRPC      ┌──────────────────┐
│  cache.py   │ ─────────────▶│  dataset-1:5000  │
│  (x3 HTTP   │               └──────────────────┘
│  replicas)  │     gRPC      ┌──────────────────┐
│             │ ─────────────▶│  dataset-2:5000  │
└─────────────┘               └──────────────────┘
```

- **Cache layer** — 3 replicas of an HTTP Flask server, each with an in-memory LRU cache
- **Dataset layer** — 2 replicas of a gRPC server, each holding the full address dataset
- Requests alternate between dataset servers for load balancing
- If one dataset server is down, the cache layer retries on the other automatically

## Features

- **gRPC communication** between cache and dataset layers via a `PropertyLookup` service
- **Fault tolerance** — retries up to 5 times across both dataset servers on failure, with 100ms backoff
- **LRU cache (size 3)** on each cache server — serves repeated queries without hitting the dataset layer
- **Load balancing** — requests alternate between dataset-1 and dataset-2
- **Dockerized** — fully containerized with Docker Compose, no local dependencies needed
- **Graceful degradation** — cache layer continues serving cached results even if all dataset servers are down

## Tech Stack

- Python, gRPC, Protocol Buffers
- Flask (HTTP layer)
- Docker, Docker Compose

## Getting Started

### Prerequisites
- Docker
- Docker Compose

### Run the app

```bash
# Set the project prefix (used for container naming)
export PROJECT=p2

# Build the images
docker build . -f Dockerfile.cache -t p2-cache
docker build . -f Dockerfile.dataset -t p2-dataset

# Start all containers
docker compose up -d
```

This starts 5 containers — 3 cache replicas and 2 dataset replicas.

### Query the API

```bash
# Look up addresses for a zipcode
curl "http://localhost:<port>/lookup/53703"

# Specify a limit
curl "http://localhost:<port>/lookup/53703?limit=2"
```

The response includes which dataset server handled the request (or `"cache"` if served from LRU cache):

```json
{
  "addrs": ["123 Main St", "456 Oak Ave"],
  "source": "1",
  "error": null
}
```

## API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/lookup/<zipcode>` | GET | Returns addresses for a given zipcode |
| `?limit=N` | query param | Number of addresses to return (default: 4) |

**Response fields:**
- `addrs` — list of matching addresses
- `source` — `"1"`, `"2"`, or `"cache"` indicating where the data came from
- `error` — error string if all dataset servers are unreachable, otherwise `null`

## Fault Tolerance

If a dataset server is unreachable, the cache layer:
1. Catches the `grpc.RpcError`
2. Sleeps 100ms
3. Retries on the other server
4. Keeps alternating up to 5 total attempts
5. Returns an error in the response if all attempts fail

Cached entries allow the HTTP layer to keep serving recent queries even with full dataset layer failure.

## Caching Behavior

- Cache size: 3 entries (LRU eviction)
- Each cache entry stores a zipcode and 8 addresses
- Requests with `limit < 8` slice from the cached entry — no gRPC call needed
- Requests with `limit > 8` bypass cache for the response but still populate the cache with the first 8 results

## License

MIT
