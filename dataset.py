import grpc
import pandas as pd
from concurrent import futures

import properties_pb2
import properties_pb2_grpc

class PropertyLookupServicer(properties_pb2_grpc.PropertyLookupServicer):
    """
    Implements the gRPC servicer for the PropertyService.
    Loads address data from addresses.csv.gz and serves address lookups.
    """
    def __init__(self):
        # Load the dataset at startup
        try:
            self.addresses_df = pd.read_csv('addresses.csv.gz', compression='gzip')
            self.grouped_addresses = self.addresses_df.groupby('ZipCode')['Address'].apply(list)
            print("Addresses data loaded and grouped successfully.")
        except FileNotFoundError:
            print("Error: addresses.csv.gz not found. Please ensure the file is in the current directory.")
            self.grouped_addresses = pd.Series() # Initialize an empty series to prevent errors
        except Exception as e:
            print(f"Error loading addresses.csv.gz: {e}")
            self.grouped_addresses = pd.Series()

    def LookupByZip(self, request, context):
        """
        Method to get a list of addresses based on zip code and limit.
        """
        zip_code = request.zip_code
        result_limit = request.result_limit

        addresses_for_zip = self.grouped_addresses.get(zip_code, [])
        
        # Sort addresses and apply limit
        sorted_addresses = sorted(addresses_for_zip)[:result_limit]
        
        return properties_pb2.LookupByZipResponse(addresses=sorted_addresses)

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1), options=[("grpc.so_reuseport", 0)])
    properties_pb2_grpc.add_PropertyLookupServicer_to_server(PropertyLookupServicer(), server)
    server.add_insecure_port('0.0.0.0:5000')
    server.start()
    print("gRPC server started on port 5000.")
    server.wait_for_termination()

if __name__ == '__main__':
    # For initial testing, you might want to create a dummy addresses.csv.gz
    # Example:
    # data = {'ZipCode': [10001, 10001, 10002, 10002], 
    #         'Address': ['123 Main St', '456 Elm St', '789 Oak Ave', '101 Pine Ln']}
    # dummy_df = pd.DataFrame(data)
    # dummy_df.to_csv('addresses.csv.gz', index=False, compression='gzip')
    # print("Dummy addresses.csv.gz created for testing.")
    serve()
