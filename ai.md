# Aider usage

### Q1. What ideas did Aider have for reading the addresses.csv.gz file, and why did you select the approach that you did?

```
Aider reply:
To read a gzip compressed CSV in Python, the gzip module is very effective when combined with the csv module or pandas.                           

 1 Using gzip and csv modules: This approach is suitable for basic CSV parsing.                                                                   
                                                                                                                                                  
   import gzip                                                                                                                                    
   import csv                                                                                                                                     
                                                                                                                                                  
   def read_gzipped_csv_basic(filepath):                                                                                                          
       with gzip.open(filepath, 'rt') as gf: # 'rt' for read text mode                                                                            
           reader = csv.reader(gf)                                                                                                                
           header = next(reader) # Read header row                                                                                                
           for row in reader:                                                                                                                     
               print(row) # Process each row                                                                                                      
                                                                                                                                                  
 2 Using pandas library: pandas is highly recommended for its data manipulation capabilities and can directly read gzipped CSV files.             
                                                                                                                                                  
   import pandas as pd                                                                                                                            
                                                                                                                                                  
   def read_gzipped_csv_pandas(filepath):                                                                                                         
       # pandas automatically detects gzip compression from the file extension or by inferring                                                    
       df = pd.read_csv(filepath, compression='gzip')                                                                                             
       print(df.head()) # Display the first few rows of the DataFrame                                                                             
       return df                                                                                                                                  
                                                                                              
I selected the approach 2 because it is more efficient. It handles gzip compression automatically and gives you powerful filtering and sorting methods.
```

### Q2. When you asked Aider to generate a test program to make sure your part 1 is correct, what exactly was the test program evaluating?

```
The test Program (test_dataset.py) connects to gRPC server on localhost:5000 and calls the LookupByZip method with zipcode 53703 requesting 5 addresses. It prints the returned addresses to verify the server correctly retrieves and returns sorted address data.
```

### Q3. What suggestions did Aider have for improving the efficiency of your code, and did you agree with them?

```
Following are the  improvements suggested by Aider for efficiency and cleanliness:                                                              

 1 Use OrderedDict.move_to_end() for LRU cache updates: This is a more direct and slightly cleaner way to mark an item as recently used in an     
   OrderedDict.                                                                                                                                   
 2 Define constants for "magic numbers": Using named constants for values like CACHE_SIZE, request_limit_for_server, and the number of attempts   
   improves readability and maintainability.

I agree that the two features do improve efficiency.
```


Agreeing doesn't mean you actually have to do them for this project (you just think they would be good ideas if this were a real project.


