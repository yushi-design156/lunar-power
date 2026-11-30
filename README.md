# Lunar Power Base Simulator v1 (月球电力基地模拟器)

## Objective
Design and simulate a lunar power base to support the first phase of lunar civilization development. This project evaluates three power supply strategies (Solar, Nuclear Reactor, Hybrid) under realistic lunar environmental constraints.

## Core Features
- **3D Visualization**: Real-time 3D rendering of the lunar south pole terrain with interactive components (Hab modules, Reactors, Solar arrays).
- **Physics Engine**: Hourly simulation for 30 days, calculating supply, load, battery SOC, and blackout hours.
- **Data-Driven**: All parameters derived from real sources (NASA, DOE, ESA).
- **Power Atlas Integration**: Connects to the "Power Atlas" data model to analyze chokepoints in power distribution.

## Project Structure
- `src/sim.js`: Simulation core (Node.js & Browser compatible).
- `data/parameters.json`: All input parameters with sources and confidence levels.
- `public/index.html`: UI for simulation and 3D visualization.
- `docs/sources.md`: Full bibliography of research sources.

## Status
- [x] Project initialized.
- [ ] Phase 1: Research & Parameters (Task A) in progress.
- [ ] Phase 2: Simulation Core (Task B).
- [ ] Phase 3: 3D Visualization (Task C).

## How to Run
1. Install dependencies: `npm install`
2. Run simulation tests: `npm test`
3. Open UI: `open public/index.html` (requires local server for some features) or just double-click if static.
