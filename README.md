Package Routing System

A package delivery routing simulator built in Python that models real-world logistics operations using custom data structures, route optimization, and time-based package tracking.

This project demonstrates core computer science concepts including hash tables, graph traversal, greedy algorithms, and simulation design while solving a realistic package delivery problem.

Overview

The application simulates a fleet of delivery trucks transporting packages from a central hub to multiple destinations. It loads package and distance data from CSV files, calculates delivery routes using a Nearest Neighbor routing algorithm, and allows users to query package status and truck mileage at any point during the delivery day.

The simulation accounts for real-world delivery constraints such as:

Delayed packages
Address corrections during the day
Multiple trucks with staggered departure times
Package deadlines
Mileage tracking
Time-based package status updates
Features
🚚 Simulates deliveries across three independent trucks
📦 Custom package management using a chaining hash table
🗺️ Fast address lookup through normalized address mapping
📍 Greedy route optimization using the Nearest Neighbor algorithm
⏰ Time-based delivery simulation with accurate departure and delivery timestamps
📊 Mileage tracking for each truck and the entire fleet
🔍 Interactive command-line interface for package lookups
🛠 Dynamic handling of delayed deliveries and corrected package addresses
Tech Stack
Language: Python 3
Libraries: csv, datetime
Data Structures:
Custom Chaining Hash Table
Lists
Dictionaries

Algorithms:
Nearest Neighbor (Greedy)
Address normalization
Time-based event simulation
Architecture
CSV Files
│
├── packages.csv
├── addresses.csv
└── distances.csv
        │
        ▼
Data Loading
        │
        ▼
Address Normalization
        │
        ▼
Custom Hash Table
        │
        ▼
Truck Simulation
        │
        ▼
Route Optimization
        │
        ▼
Delivery Status & Mileage Tracking
Core Components
Custom Hash Table

Instead of relying on Python's built-in dictionaries for package storage, this project implements a custom chaining hash table to provide efficient package insertion and retrieval.

Average lookup complexity:

O(1)
Address Normalization

One challenge of working with CSV datasets is inconsistent formatting.

To guarantee accurate distance lookups, every address is normalized by:

Removing business names
Removing city/state text
Standardizing directional abbreviations
Converting to lowercase

This ensures package addresses always match entries in the distance matrix.

Route Optimization

Each truck follows a Nearest Neighbor routing strategy.

For every stop the algorithm:

Finds the closest undelivered package
Travels to that destination
Updates truck mileage and time
Repeats until every package is delivered
Returns to the hub

While not mathematically optimal, this greedy approach provides an efficient solution with relatively low computational cost and performs well for the project's dataset.

Time-Based Simulation

Rather than simply marking packages as delivered, the application simulates the progression of an actual delivery day.

Users can request package information for any time, and the program dynamically determines whether each package is:

At Hub
En Route
Delivered
Delayed

The same simulation also calculates truck mileage at the selected time.

Example Output
Package ID: 15
Address: 4580 S 2300 E
Status: Delivered
Deadline: 9:00 AM
Departure Time: 08:00:00
Delivery Time: 08:41:20
Truck: 1
Performance
Operation	Time Complexity
Package Lookup	O(1) Average
Package Insert	O(1) Average
Address Lookup	O(1)
Distance Lookup	O(1)
Route Generation	O(n²)
Running the Project

Clone the repository:

git clone https://github.com/yourusername/wgups-routing-system.git

Navigate to the project directory:

cd wgups-routing-system

Run the application:

python main.py

Follow the prompts to:

Enter a time
View a single package
View all package statuses
Display truck mileage
What I Learned

This project strengthened my understanding of:

Building custom data structures from scratch
Algorithmic problem solving
Time complexity analysis
Greedy optimization techniques
Simulation design
Working with structured CSV datasets
Writing maintainable, modular Python code
Separating business logic from user interaction
Future Improvements

Some enhancements I'd like to implement include:

Smarter routing algorithms (2-opt, A*, or Dijkstra-based optimization)
Graphical interface using Tkinter or PyQt
Interactive route visualization with maps
Automatic truck loading optimization
Unit testing with pytest
Configurable routing strategies
Exportable delivery reports
Project Goals

This project was built to demonstrate practical software engineering skills by combining data structures, algorithms, and simulation into a complete Python application. It emphasizes clean organization, modular design, and efficient data processing while solving a realistic logistics problem.

Author

Joel Trimmer



