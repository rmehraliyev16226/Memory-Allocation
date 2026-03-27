# Memory Allocation and Management Simulator

## 📌 Overview
This project simulates **contiguous memory allocation** using a **linked list** data structure. It shows how an operating system manages physical memory, handles process requests, and deals with fragmentation.

The system simulates a fixed physical memory space (256 MB) and assigns free holes to incoming processes using different allocation strategies. It also handles the logic for process termination, where contiguous holes are merged into a single larger hole to reduce fragmentation.

The simulator supports the following allocation strategies:
* **First Fit**: Scans the list and allocates the first hole that is big enough.
* **Next Fit**: Similar to First Fit but starts searching from the last allocation point.
* **Best Fit**: Searches the entire list to find the smallest hole that is adequate.
* **Worst Fit**: Allocates the largest available hole to keep remaining holes useful.

---

## 📁 Files
* `memory_manager_simulator.py`: The main simulation program containing the Memory Manager logic.
* `workload.txt`: Input file containing allocation (`ALLOC`) and termination (`FREE`) commands.
* `output/`: Directory containing generated logs and comparison results.

---

## 🚀 How to Run

### 1. Run ALL algorithms (Recommended)
This will execute the simulation for all four strategies and create a comparison report.

```bash
python memory_manager_simulator.py --algorithm all --input workload.txt
```

👉 This single command will:
- run all four allocation algorithms
- generate individual log files
- create a comparison summary

---

### 2. Run a specific algorithm (Optional)

```bash
python memory_manager_simulator.py --algorithm first_fit --input workload.txt
```

You can replace `first_fit` with:
- `next_fit`
- `best_fit`
- `worst_fit`

---

## 📊 Output

After running the program, check the `output/` folder:

```
first_fit_log.txt
next_fit_log.txt
best_fit_log.txt
worst_fit_log.txt
comparison.txt
```

Each log file contains:
- allocation/deallocation steps
- memory state after each operation
- total free memory
- largest hole
- number of holes
- external fragmentation ratio

---

## 👤 Author

**Ravan Mehraliyev**  
Principles of Operating Systems  
Assignment 2: Memory Allocation and Management Simulator
