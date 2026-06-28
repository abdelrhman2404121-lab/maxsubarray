# Maximum Subarray Visualizer & Analyzer

An interactive, educational Python desktop application designed to visually analyze and compare the performance of different algorithmic approaches to the classic **Maximum Subarray Problem**.

## Features

* **Interactive Algorithm Comparison**: Compare the Brute Force ($O(n^2)$) and Divide & Conquer ($O(n \log n)$) approaches side-by-side.
* **Live Performance Graphing**: Dynamically plots operation growth rates using Matplotlib to visually prove the exact "crossover point" where Divide & Conquer overtakes Brute Force.
* **AI-Driven Feedback**: Analyzes the input size and provides theoretical feedback explaining the time/memory trade-offs based on academic research.
* **Step-by-Step Visual Debugger**: 
  * Renders the execution of the algorithms in real-time.
  * Maps the running C++ code directly to a visual recursion tree.
  * Shows the array splitting, the crossing-sum calculations, and the final merges.
  * Synchronized with real-time code highlighting to serve as an interactive debugger.

## Technology Stack

* **Python**: Core application logic.
* **Tkinter**: Modern, dark-mode graphical user interface.
* **Matplotlib**: Embedded live data visualization and growth rate plotting.

## How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/abdelrhman2404121-lab/maxsubarray.git
   ```
2. Install the required dependencies:
   ```bash
   pip install matplotlib
   ```
3. Run the application:
   ```bash
   python gui.py
   ```
