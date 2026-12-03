# AmbuLink – Intelligent Emergency Dispatch Simulation (ING-01)

## Project overview

This project is a small Python simulation for the AmbuLink ING-01 technical test.
It assigns 10 emergency calls to 5 ambulances using fictional coordinates.

The objective is to demonstrate a clear dispatch approach that considers:
- emergency priority;
- geographic distance;
- estimated travel time;
- ambulance availability after each assignment.

**Important:** this is an educational simulation, not a real emergency dispatch tool.
The plotted figure is a schematic coordinate plot, not a street map.

## Algorithm

1. Calls are ordered by priority (1 = critical, 2 = high, 3 = moderate).
2. For each call, the Haversine formula estimates the distance from every ambulance's current simulated position.
3. A road detour factor approximates the difference between straight-line and road distance.
4. Travel time is estimated using a fixed average speed of 40 km/h.
5. The ambulance with the earliest estimated arrival is selected.
6. Its availability time and simulated location are updated using the call's service duration.

This is a priority-ordered greedy heuristic. It is easy to understand and explain, but it does not guarantee a globally optimal allocation.

## Project structure

```text
ambulink-dispatch/
├── main.py
├── requirements.txt
├── README.md
├── EXPLANATION.md
├── .gitignore
└── outputs/
    ├── dispatch_results.json
    └── dispatch_map.png
```

## Requirements

- Python 3.10 or newer
- pip

## Installation (Windows CMD)

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bat
python main.py
```

The program prints the assignments and creates:
- `outputs/dispatch_results.json`
- `outputs/dispatch_map.png`

## Assumptions and limitations

- All ambulance and emergency coordinates are fictional.
- All 10 calls are assumed to be known at the start of the simulation.
- Average speed is fixed at 40 km/h.
- The road factor is a simple approximation, not a routing engine.
- The model does not yet account for traffic, road closures, ambulance equipment,
  crew capabilities, hospital capacity, or live call arrivals.
- The service duration is a simplified estimate used to model ambulance availability.

## Possible improvements

- Use OSRM or GraphHopper for actual road-network travel times.
- Integrate traffic and road-closure information.
- Handle calls as they arrive rather than as a preloaded batch.
- Add ambulance equipment and medical capability constraints.
- Compare the greedy heuristic with an optimization model (for example, Google OR-Tools).

## Disclaimer

Fictional data only. This project must not be used to make real-world emergency
response decisions.
