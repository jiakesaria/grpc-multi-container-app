import os
import grpc
import flask
from flask import Flask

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

@app.route("/lookup/<zipcode>")
def lookup(zipcode):
    global server_toggle
    zipcode = int(zipcode)
    limit = flask.request.args.get("limit", default=4, type=int)

    current_server_id = "1" if server_toggle == 0 else "2"
    stub = stubs[current_server_id]

    try:
        request = properties_pb2.LookupByZipRequest(zip_code=zipcode, result_limit=limit)
        response = stub.LookupByZip(request)
        addresses = list(response.addresses)
        error = None
    except grpc.RpcError as e:
        addresses = []
        error = str(e)

    server_toggle = 1 - server_toggle # Toggle for next request

    return flask.jsonify({"addrs": addresses, "source": current_server_id, "error": error})

def main():
    app.run("0.0.0.0", port=8080, debug=False, threaded=False)

if __name__ == "__main__":
    main()
    # Close channels when the app shuts down, though Flask's development server
    # might not call this reliably on exit. In production, a proper
    # shutdown hook would be needed.
    for channel in channels.values():
        channel.close()
