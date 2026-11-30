# Banker's Algorithm Simulator
# PT 101 – Platform Technologies

# Project Description

The Banker's Algorithm Simulator is a Python-based desktop application developed to demonstrate how the Banker's Algorithm works in preventing deadlocks in an operating system.

The application uses the Safety Algorithm to determine whether a system is in a safe or unsafe state based on the available resources, resource allocation, and maximum resource requirements of each process.

It provides step-by-step calculations and results to help users understand how resources are evaluated and allocated.

# Features

- Problem Setup – Allows users to enter the number of processes, resource types, Total Resources, Allocation Matrix, and Max Matrix.
- Need Calculation – Automatically calculates the remaining resource requirements using `Need = Max - Allocation`.
- Available Resources Calculation – Computes Total Allocated and Available resources.
- Safety Check – Evaluates whether each process can safely finish using the condition `Need ≤ Work`.
- Work Computation – Displays how Work is updated using `Work = Work + Allocation` after a process successfully finishes.
- Safety Computation Summary – Displays the iteration results, Finish Flags, Safe Sequence, and Final System Status.
- Input Validation – Checks invalid inputs and resource constraints before performing calculations.

# Technologies Used

- Programming Language: Python
- GUI Library: Tkinter
- Interface Components: ttk (Themed Tkinter Widgets)
- Development Environment: Python-compatible IDE

# Requirements

- Python 3.x
- Tkinter (included with most standard Python installations)

No additional third-party Python libraries are required.

# How to Run

1. Download or clone this repository.
2. Make sure Python 3.x is installed on your computer.
3. Open a terminal or command prompt in the project folder.
4. Run the following command:

   ```bash
   python bankers_algorithm_simulator_final.py
   ```

5. The Banker's Algorithm Simulator window will open.
6. Enter the required system information and click COMPUTE BANKER'S ALGORITHM to view the calculations and results.

# Project Purpose

This project aims to provide a practical and interactive way to understand deadlock avoidance through the Banker's Algorithm. It demonstrates how an operating system evaluates resource requests and determines whether processes can complete without placing the system in an unsafe state.

# Project Information

- Course: PT 101 – Platform Technologies
- Project: Banker's Algorithm Simulator
- Topic: Deadlock Avoidance Using the Safety Algorithm
- Programming Language: Python
