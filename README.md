# CPU Scheduling Simulator

An interactive **Operating Systems course project** developed as part of the academic coursework at **Beni-Suef University**. The project demonstrates how an operating system schedules processes for CPU execution using different scheduling algorithms.

> **Academic project:** This application was built for educational and demonstration purposes as a university course project. It is not intended to be a production operating-system scheduler.

## Project Description

The CPU Scheduling Simulator allows users to add and edit processes, choose a scheduling algorithm, and observe how the CPU executes the processes over time. It visualizes execution using a Gantt chart, calculates common scheduling performance metrics, and provides tools to compare algorithms.

The application also includes a step-by-step execution view and an educational demonstration of **Starvation and Aging**.

## Implemented Scheduling Algorithms

- **FCFS (First Come, First Served):** Executes processes in their arrival order.
- **SJF (Non-preemptive):** Selects the available process with the shortest burst time.
- **SRTF (Preemptive SJF):** Runs the process with the shortest remaining execution time; a newly arrived shorter process can preempt the current one.
- **Round Robin:** Gives each ready process a limited CPU time based on the configured time quantum.
- **Priority (Non-preemptive):** Selects the ready process with the highest priority. In this implementation, a smaller priority number means a higher priority.

## Main Features

- Add, edit, and validate process information:
  - Process ID
  - Arrival Time
  - Burst Time
  - Priority
- Select and run any of the five scheduling algorithms.
- Visualize CPU execution through an interactive **Gantt chart**.
- View process metrics:
  - Completion Time (CT)
  - Turnaround Time (TAT)
  - Waiting Time (WT)
  - Response Time (RT)
- Review average waiting, turnaround, and response times.
- Calculate CPU utilization, throughput, context switches, and makespan.
- Compare the performance of all implemented algorithms.
- Inspect the simulation step by step.
- Demonstrate the concepts of Starvation and Aging.
- Export process results and Gantt timeline as CSV files.
- Export a full simulation report as a PDF file.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Implements the scheduling algorithms and simulation logic. |
| Streamlit | Creates the interactive web application interface. |
| Pandas | Stores, validates, and displays process data and results. |
| Plotly | Creates the interactive Gantt chart. |
| ReportLab | Generates downloadable PDF reports. |

## Requirements

- Python 3.9 or later
- The Python libraries listed below

## Installation

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Install the required libraries:

```bash
pip install streamlit pandas plotly reportlab
```

## How to Run

Run the following command from the project folder:

```bash
streamlit run cpu_scheduling_simulator.py
```

Streamlit will start the application and provide a local URL to open in your web browser.

On Windows, you can also try running the included `Run Project.bat` file.

## How to Use

1. Open the **Simulator** page.
2. Add or edit the processes in the process table.
3. Enter each process's arrival time, burst time, and priority.
4. Choose a scheduling algorithm.
5. Set the Time Quantum if you are using Round Robin.
6. Click **Run Simulation** to view the Gantt chart and performance metrics.
7. Click **Compare All Algorithms** to compare the implemented algorithms.
8. Open **Step-by-Step & Export** to inspect execution segments and download CSV/PDF reports.
9. Open **Starvation & Aging** to experiment with the Aging concept.

## Project Structure

```text
project/
├── cpu_scheduling_simulator.py
├── CPU Scheduling Simulator - OS Project Presentation.pptx
├── Run Project.bat
└── README.md
```

## Academic Context

- **Course:** Operating Systems
- **Project:** CPU Scheduling Simulator
- **University:** Beni-Suef University
- **Project Type:** University course project

This project was created to apply and demonstrate CPU scheduling concepts studied in the Operating Systems course.

## Team

- Steven Wael Yacoub
- Ahmed Yasser Abdelghany
- Ahmed Zayed Hussien

---

*Developed for educational purposes as part of a university Operating Systems course project.*
