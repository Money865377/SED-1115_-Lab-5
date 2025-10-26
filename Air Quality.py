import csv
import numpy as np
import matplotlib.pyplot as plt
import nltk

# Download the "punkt" tokenizer model for NLTK
# Needed for splitting text into words/sentences
# Without this, word_tokenize() will raise an error the first time you run the program
# quiet=True hides the download messages so the output stays clean
nltk.download("punkt", quiet=True)

# File map: This dictionary links a (city, pollutant) pair to the correct CSV file.
# The keys are tuples like ("toronto", "pm2.5") or ("ottawa", "o3").
# The values are the filenames where the data for that city and pollutant is stored.
city_pollutant_files_map = {
    ("ottawa", "no"): "ottawa_no.csv",
    ("ottawa", "o3"): "ottawa_o3.csv",
    ("toronto", "o3"): "toronto_o3.csv",
    ("toronto", "no"): "toronto_no.csv"
}

# Function to clean user input
def clean_user_input(user_input):
    try:
        # Convert input to lowercase and break it into tokens
        tokens = nltk.word_tokenize(user_input.lower())
        # Join tokens back into a continuous string without spaces
        return "".join(tokens)
    except:
        # If tokenization doesn't work, manually clean it.
        return user_input.lower().strip()

def load_air_quality_data(city_name, pollutant_name, date_input, hour_col):
    
    # Clean the user input
    city_key = clean_user_input(city_name)
    pollutant_key = clean_user_input(pollutant_name)
    # Combine city and pollutant into a tuple key for dictionary lookup
    lookup_key = (city_key, pollutant_key)
    
    # Check if the city+pollutant combination exists in the file map
    if lookup_key not in city_pollutant_files_map:
        print(f"No file found for {city_name} - {pollutant_name}.")
        return None
    
    # Get the CSV file path from the dictionary
    csv_file_path = city_pollutant_files_map[lookup_key]

    try:
        # Open the CSV file for reading with UTF-8 encoding
        with open(csv_file_path, newline="", encoding="utf-8") as csvfile:
            # Create a DictReader to read rows as dictionaries
            reader = csv.DictReader(csvfile, delimiter=',')  
            
            # Loop through each row in the CSV
            for row in reader:
                # Get the date from the current row, default to empty string if missing
                row_date = row.get("Date", "").strip()
                # Skip this row if the date does not match the user's input
                if row_date != date_input.strip():
                    continue 
                
                # Get the amount of pollutant for the specified hour column (e.g., "H12")
                pollutant_value = row.get(hour_col, "").strip()
                try:
                    # Convert it from string to float
                    pollutant_val = float(pollutant_value)
                    # If the value is 9999, it is considered invalid/missing
                    if pollutant_val == 9999:
                        print(f"No valid data for {date_input} {hour_col}")
                        return None
                    
                    # Return the valid pollutant value
                    return pollutant_val
                
                 # Handle non-numeric values
                except ValueError:
                    print(f"Invalid data for {date_input} {hour_col}")
                    return None
        
        # If the loop completes without finding the date
        print(f"Date {date_input} not found in file.")
        return None

    except FileNotFoundError:
        # Handle case when the CSV file does not exist
        print(f"CSV file not found: {csv_file_path}")
        return None
    except Exception as e:
        # Handle any other exceptions that occur during file reading
        print(f"Error reading CSV file: {e}")
        return None

# Displays a graph with a single point (time vs value) for the user's selection.
def display_single_point_graph(user_entry):
    # Extract the city name from the entry dictionary
    city = user_entry["city"]
    # Extract the pollutant name from the entry dictionary
    pollutant = user_entry["pollutant"]
    # Extract the user-selected time (e.g., "H12") from the entry
    time = user_entry["time"]
    # Extract the pollutant value returned by load_air_quality_data
    pollutant_val = user_entry["data"]  
    
    # Create a new figure for the plot with width=6 inches and height=4 inches
    plt.figure(figsize=(6, 4))
    # Plot a single point on the graph: X=time, Y=value
    # Color red, size 100 for visibility
    plt.scatter([time], [pollutant_val], color='red', s=100)
    # Set the plot title using city and pollutant
    plt.title(f"{city.title()} - {pollutant.upper()} at {time}")
    # Label the X-axis
    plt.xlabel("Time")
    # Label the Y-axis
    plt.ylabel("Pollutant Value")
    # Add a grid for easier visualization
    plt.grid(True)
    # Adjust layout to prevent overlapping labels or title
    plt.tight_layout()
    # Display the plot
    plt.show()

# Calculate and display average, min, max for each city/pollutants.
def display_additional_info(all_user_entries):
    # Check if there are any user entries to process
    if not all_user_entries:
        print("No data to calculate additional information.")
        return

    # Initialize a dictionary to group all pollutant values by city and pollutant type
    city_pollutant_map = {}

    # Loop through each user-provided entry
    for entry in all_user_entries:
        # Create a tuple key using the city and pollutant name for this entry
        key = (entry["city"], entry["pollutant"])
        
        # If this city-pollutant combination does not yet exist in the dictionary,
        # initialize it with an empty list to hold pollutant values
        if key not in city_pollutant_map:
            city_pollutant_map[key] = []
        
        # Append the pollutant value from this entry to the list for this city-pollutant
        # entry['data'] is the single value returned by load_air_quality_data
        city_pollutant_map[key].append(entry["data"])

    # Loop through each city/pollutant pair and calculate statistics
    for key, pollutant_val in city_pollutant_map.items():
        # Unpack the key into city and pollutant
        city, pollutant = key
        # Convert the list of values to a NumPy array for easy calculations
        pollutant_array = np.array(pollutant_val)
        # Get average, max, and min for pollutant values
        avg_val_pollutant = np.mean(pollutant_array)
        min_val_pollutant = np.min(pollutant_array)
        max_val_pollutant = np.max(pollutant_array)
        # Display average, max, and min for pollutant values
        print(f"\ Additional Information for {city.title()} - {pollutant.upper()}:")
        print(f"   Average: {avg_val_pollutant:.2f}")
        print(f"   Minimum: {min_val_pollutant:.2f}")
        print(f"   Maximum: {max_val_pollutant:.2f}")
    
def get_valid_data():
    while True:
        try:
            # Prompt user for city and remove extra spaces
            user_city = input("Enter city: ").strip()
            # Prompt user for pollutant and remove extra spaces
            user_pollutant = input("Enter pollutant: ").strip()
            # Prompt user for date in YYYY-MM-DD format
            user_date = input("Enter date (YYYY,MM,DD): ").strip()
            # Prompt user for time in HH:MM format
            user_time = input("Enter time (H--): ").strip()
        except:
            # Handle unexpected input errors
            print(" Invalid input, try again.")
            # Restart the loop if an exception occurs
            continue

        # Attempt to load pollutant data for the entered city and pollutant
        loaded_data = load_air_quality_data(user_city, user_pollutant, user_date, user_time)
        
        # If data is found, return a dictionary containing all user inputs and loaded data
        if loaded_data:
            return {
                "city": user_city,
                "pollutant": user_pollutant,
                "date": user_date,
                "time": user_time,
                "data": loaded_data
            }
        else:
            # Warn the user if no data was found and loop again
            print(" Data not found. Please try again.")
        


# Initialize an empty list to store all user entries
all_user_entries = []

while True:
    # Prompt the user to enter valid data and load the pollutant value
    user_entry = get_valid_data()
    # Add the entry to the list of all user entries
    all_user_entries.append(user_entry)

    # Ask if they want to add more data for comparison
    add_more_input = input("Do you want to add data for comparison? (yes/no): ").strip().lower()
    # Stop the loop if they don't
    if add_more_input != "yes":
        break

# Ask if they want any other information
more_info_input = input("Do you want any other information? (yes/no): ").strip().lower()
# Use display_additional_info function to display additional info
if more_info_input == "yes":
    display_additional_info(all_user_entries)

# Ask if they want graphs
graph_input = input("Do you want graphs for the data? (yes/no): ").strip().lower()
# Use display_single_point_graph function to display graph
if graph_input == "yes":
    for entry in all_user_entries:
        display_single_point_graph(entry)
else:
    # Display loaded data to the user
    for entry in all_user_entries:
        print(f"\n {entry['city'].title()} - {entry['pollutant'].upper()} on {entry['date']} at {entry['time']}:")
        print(f"   Pollutant level: {entry['data']}")

 