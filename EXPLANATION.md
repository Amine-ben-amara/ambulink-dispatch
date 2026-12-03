# Dispatch algorithm – technical explanation

1. The simulation starts with five ambulances and ten emergency calls, all using fictional coordinates.
2. Each call has a priority level: 1 (critical), 2 (high), or 3 (moderate).
3. Calls are processed in priority order so that critical calls are considered first.
4. The Haversine formula estimates the straight-line distance between an ambulance and a call.
5. A road-distance factor is applied to approximate additional distance caused by the road network.
6. Travel time is estimated using a fixed average speed of 40 km/h.
7. For each call, the algorithm selects the ambulance with the earliest estimated arrival time, taking its availability time into account.
8. After assignment, the ambulance's simulated position and next availability time are updated using the call's service duration.
9. The assignments are exported to JSON and displayed in a schematic plot.
10. The main limitation is that this greedy heuristic does not guarantee a globally optimal solution; real road routing, traffic, dynamic calls, and optimization methods could improve it.

## Key assumptions

- All calls are known at simulation start.
- Ambulances are interchangeable; equipment and crew qualifications are not modeled.
- Travel speed and road detour factor are fixed.
- Coordinates and incidents are entirely fictional.
