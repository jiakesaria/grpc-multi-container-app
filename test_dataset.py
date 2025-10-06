import grpc

import properties_pb2
import properties_pb2_grpc

def run():
    with grpc.insecure_channel('localhost:5000') as channel:
        stub = properties_pb2_grpc.PropertyLookupStub(channel)
        request = properties_pb2.ZipLookupRequest(zip_code="53703", limit=5)
        print(f"Calling LookupByZip with zip_code=53703, limit=5...")
        try:
            response = stub.LookupByZip(request)
            for address in response.addresses:
                print(f"  {address.street_address}, {address.city}, {address.state} {address.zip_code}")
        except grpc.RpcError as e:
            print(f"Error during gRPC call: {e.details()}")

if __name__ == '__main__':
    run()
