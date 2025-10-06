import os
import time
import grpc
import flask
from flask import Flask
from collections import OrderedDict

import properties_pb2
import properties_pb2_grpc

app = Flask("p2")

PROJECT = os.environ.get("PROJECT")
if not PROJECT:
    raise EnvironmentError("PROJECT environment variable not set.")

DATASET_SERVER_1 = f"{PROJECT}-dataset-1:5000"
DATASET_SERVER_2 = f"{PROJECT}-dataset-2:5000"

channels = {
    "1": grpc.insecure_channel(DATASET_SERVER_1),
    "2": grpc.insecure_channel(DATASET_SERVER_2),
}
stubs = {
    "1": properties_pb2_grpc.PropertyLookupStub(channels["1"]),
    "2": properties_pb2_grpc.PropertyLookupStub(channels["2"]),
}

server_toggle = 0 # 0 for server 1, 1 for server 2

# LRU cache configuration
CACHE_SIZE = 3
# cache stores {zipcode: list_of_8_addresses}. Ordered for LRU eviction.
lru_cache = OrderedDict()

@app.route("/lookup/<zipcode>")
def lookup(zipcode):
    global server_toggle, lru_cache
    zipcode = int(zipcode)
    limit = flask.request.args.get("limit", default=4, type=int)

    addresses = []
    error = None
    final_server_id = None
    source = None

    # 1. Try to fetch from cache first
    if zipcode in lru_cache:
        # Move to end of OrderedDict to mark as recently used
        cached_addresses = lru_cache.pop(zipcode)
        lru_cache[zipcode] = cached_addresses
        
        source = "cache"
        # Slice according to the requested limit
        addresses = cached_addresses[:limit]
        return flask.jsonify({"addrs": addresses, "source": source, "error": None})


    # 2. If not in cache, proceed with server lookup
    # Always request 8 addresses from the server for caching purposes
    request_limit_for_server = 8 

    for attempt in range(5): # Up to 5 attempts
        current_server_id = "1" if server_toggle == 0 else "2"
        stub = stubs[current_server_id]
        final_server_id = current_server_id # Keep track of the last server tried

        try:
            request = properties_pb2.LookupByZipRequest(zip_code=zipcode, result_limit=request_limit_for_server)
            response = stub.LookupByZip(request)
            
            addresses_from_server = list(response.addresses)
            error = None

            # Cache the fetched addresses (up to 8, as requested)
            lru_cache[zipcode] = addresses_from_server 

            # Maintain cache size: remove LRU item if cache exceeds limit
            if len(lru_cache) > CACHE_SIZE:
                lru_cache.popitem(last=False)

            source = final_server_id
            # Slice the fetched addresses according to the original requested limit
            addresses = addresses_from_server[:limit] 

            break # Success, exit loop
        except grpc.RpcError as e:
            error = str(e) # Store error
            # Toggle server for next attempt
            server_toggle = 1 - server_toggle
            if attempt < 4: # If not the last attempt, wait
                time.sleep(0.1) # 100 milliseconds
    
    # Handle cases where all attempts failed
    if error and not addresses:
        # If no addresses were found and an error occurred after all attempts
        # source will be the last attempted server.
        return flask.jsonify({"addrs": [], "source": final_server_id, "error": error})

    # Return addresses (possibly sliced), the source (cache or server ID), and any error
    return flask.jsonify({"addrs": addresses, "source": source, "error": error})

def main():
    app.run("0.0.0.0", port=8080, debug=False, threaded=False)

if __name__ == "__main__":
    main()
    # Close channels when the app shuts down, though Flask's development server
    # might not call this reliably on exit. In production, a proper
    # shutdown hook would be needed.
    for channel in channels.values():
        channel.close()
