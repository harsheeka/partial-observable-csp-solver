# Colour Me If You Can — CSP Tournament Agent

A constraint-satisfaction (CSP) based intelligent agent designed to solve a partially observable **graph coloring problem**.
The project is built for a competitive environment where the agent must minimize **moves** and **reassignments** while producing a fully valid coloring.

---

## Problem Overview

The assignment environment models a graph coloring CSP with the following properties:

### **Partial Observability**

* The agent can only see nodes **within visibility radius = 1** of its current position.
* Remaining graph structure is revealed gradually as the agent moves.

### **Actions**

* Move to a visible, uncolored node (each move costs points).
* Assign a color to the current node.
* Reassignment/backtracking is allowed but penalized.

### **Goal**

Produce a **complete and valid coloring** such that:

* No adjacent nodes share a color.
* Reassignments are minimized (ideally zero).
* Moves are minimized to maximize score.

---

## Solution Summary

The agent implements a **backtracking-based CSP solver** adapted for dynamic, partially observable graphs.

### Core Components

1. **Backtracking CSP Solver**
   Incrementally assigns colors consistent with local constraints.

2. **Domain Filtering / Forward Checking**
   When a node is colored, neighbor domains are pruned immediately to avoid contradictions.

3. **Heuristics**

   * **MRV (Minimum Remaining Values)** to choose the next node to color.
   * **Degree Heuristic** to break ties by prioritizing high-constraint nodes.
   * **LCV (Least Constraining Value)** to choose colors that preserve future flexibility.

4. **Movement Strategy**

   * Selects the nearest uncolored node.
   * Minimizes unnecessary travel.
   * Ensures new visibility is exploited efficiently.

5. **Zero-Reassignment Design**

   * The solver is structured to avoid recoloring.
   * This enables achieving the “perfection bonus”.

---

## Architecture

```
[Game Engine (given)]
     ├── Validates moves
     ├── Enforces constraints
     ├── Reveals visible subgraph
     └── Scores agent

[Agent (this repo’s implementation)]
     ├── Maintains internal model of revealed graph
     ├── Performs CSP reasoning on partially known nodes
     ├── Decides next node movement
     ├── Selects next color using heuristics
     └── Uses backtracking when required
```

The agent interacts strictly via the API provided by the engine.
No engine modifications are used.

---

## Repository Structure

```
.
├── game_engine.py       # framework
├── game_runner.py       # runner
├── level1.json          # Sample test level
└── B22CS023.py          # Agent implementation
```

---

## Running the Simulation

```bash
python game_runner.py
```

The runner will:

* Load the graph
* Initialize the agent
* Step through movement + coloring
* Produce a final score summary

Example output:

```
--- Tournament Complete! ---
{
  "is_correct": true,
  "nodes_colored": 5,
  "moves_made": 8,
  "reassignments": 0,
  "final_score": 102
}
```

---

## Scoring Model

| Component | Description                      |
| --------- | -------------------------------- |
| **+100**  | Correct & complete coloring      |
| **-1**    | Per move                         |
| **-1**    | Per reassignment (backtrack)     |
| **+10**   | Bonus for zero reassignments     |
| **-∞**    | Incorrect or incomplete coloring |

The agent prioritizes:

1. Correctness
2. Zero reassignments
3. Low movement cost

---

## Key Features of the Agent

* Works entirely under **partial visibility**
* Performs **CSP reasoning in a dynamic environment**
* Integrates **MRV + Degree + LCV** heuristics
* Avoids unnecessary backtracking
* Produces stable coloring with minimal overhead
* Interacts cleanly with the provided engine API

---

## Example Level (level1.json)

* 5-node cycle with diagonal (A-B-C-D-E-A + A-C)
* 3-color problem
* Visibility radius: 1
* Start node: A

This structure forces a non-trivial 3-color solution due to the triangle (A-B-C).

---