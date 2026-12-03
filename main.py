import json
import math
from pathlib import Path

import matplotlib.pyplot as plt

# AmbuLink ING-01 technical test
# All coordinates and incidents below are fictional.
AVERAGE_SPEED_KMH = 40
ROAD_FACTOR = 1.25

AMBULANCES = [
    {"id": "AMB-01", "lat": 0.000, "lon": 0.000},
    {"id": "AMB-02", "lat": 0.015, "lon": 0.010},
    {"id": "AMB-03", "lat": 0.030, "lon": 0.005},
    {"id": "AMB-04", "lat": 0.010, "lon": 0.035},
    {"id": "AMB-05", "lat": 0.035, "lon": 0.035},
]

CALLS = [
    {"id": "CALL-01", "lat": 0.005, "lon": 0.008, "priority": 1, "duration": 25},
    {"id": "CALL-02", "lat": 0.012, "lon": 0.025, "priority": 2, "duration": 20},
    {"id": "CALL-03", "lat": 0.028, "lon": 0.010, "priority": 1, "duration": 30},
    {"id": "CALL-04", "lat": 0.020, "lon": 0.030, "priority": 3, "duration": 15},
    {"id": "CALL-05", "lat": 0.040, "lon": 0.020, "priority": 2, "duration": 20},
    {"id": "CALL-06", "lat": 0.008, "lon": 0.040, "priority": 1, "duration": 25},
    {"id": "CALL-07", "lat": 0.035, "lon": 0.045, "priority": 2, "duration": 20},
    {"id": "CALL-08", "lat": 0.025, "lon": 0.018, "priority": 3, "duration": 15},
    {"id": "CALL-09", "lat": 0.045, "lon": 0.005, "priority": 1, "duration": 30},
    {"id": "CALL-10", "lat": 0.015, "lon": 0.015, "priority": 2, "duration": 20},
]

PRIORITY_LABELS = {1: "Critical", 2: "High", 3: "Moderate"}
OUTPUT_DIR = Path("outputs")


def haversine_km(lat1, lon1, lat2, lon2):
    """Return great-circle distance in kilometers."""
    earth_radius_km = 6371.0
    lat1, lon1, lat2, lon2 = map(
        math.radians, (lat1, lon1, lat2, lon2)
    )
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * earth_radius_km * math.asin(math.sqrt(a))


def estimate_travel_time_min(distance_km):
    """Estimate travel time using a fixed speed and road detour factor."""
    estimated_road_distance = distance_km * ROAD_FACTOR
    return estimated_road_distance / AVERAGE_SPEED_KMH * 60


def dispatch_calls(ambulances, calls):
    """Assign calls in priority order to the ambulance with the earliest ETA."""
    fleet = []
    for original in ambulances:
        ambulance = dict(original)
        ambulance.update({
            "available_at": 0.0,
            "current_lat": original["lat"],
            "current_lon": original["lon"],
            "route": [(original["lon"], original["lat"])],
        })
        fleet.append(ambulance)

    # Lower priority number means greater urgency.
    ordered_calls = sorted(calls, key=lambda c: (c["priority"], c["id"]))
    assignments = []

    for call in ordered_calls:
        candidates = []

        for ambulance in fleet:
            distance = haversine_km(
                ambulance["current_lat"],
                ambulance["current_lon"],
                call["lat"],
                call["lon"],
            )
            travel_time = estimate_travel_time_min(distance)
            departure_time = ambulance["available_at"]
            arrival_time = departure_time + travel_time

            candidates.append((
                arrival_time,
                travel_time,
                distance,
                ambulance,
                departure_time,
            ))

        arrival_time, travel_time, distance, selected, departure_time = min(
            candidates, key=lambda item: (item[0], item[2], item[3]["id"])
        )

        selected["available_at"] = arrival_time + call["duration"]
        selected["current_lat"] = call["lat"]
        selected["current_lon"] = call["lon"]
        selected["route"].append((call["lon"], call["lat"]))

        assignments.append({
            "call_id": call["id"],
            "ambulance_id": selected["id"],
            "priority": call["priority"],
            "priority_label": PRIORITY_LABELS[call["priority"]],
            "distance_km": round(distance, 3),
            "travel_time_min": round(travel_time, 2),
            "departure_time_min": round(departure_time, 2),
            "estimated_arrival_min": round(arrival_time, 2),
            "service_duration_min": call["duration"],
            "ambulance_available_again_min": round(selected["available_at"], 2),
        })

    return fleet, assignments


def save_results(fleet, assignments):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "project": "AmbuLink ING-01 - fictional dispatch simulation",
        "algorithm": "Priority-ordered greedy earliest-arrival assignment",
        "assumptions": {
            "average_speed_kmh": AVERAGE_SPEED_KMH,
            "road_factor": ROAD_FACTOR,
            "coordinates": "Fictional",
            "call_arrival_model": "All 10 calls are known at simulation start",
        },
        "total_ambulances": len(fleet),
        "total_calls": len(assignments),
        "assignments": assignments,
    }
    output_file = OUTPUT_DIR / "dispatch_results.json"
    output_file.write_text(
        json.dumps(payload, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )
    return output_file


def create_map(fleet, calls):
    """Create a schematic plot (not a real street map)."""
    fig, ax = plt.subplots(figsize=(11, 8))

    for call in calls:
        ax.scatter(call["lon"], call["lat"], marker="*", s=170, zorder=3)
        ax.annotate(
            f'{call["id"]} (P{call["priority"]})',
            (call["lon"], call["lat"]),
            fontsize=8,
            xytext=(5, 5),
            textcoords="offset points",
        )

    for ambulance in fleet:
        ax.scatter(
            ambulance["lon"], ambulance["lat"],
            marker="^", s=125, label=ambulance["id"], zorder=4
        )
        ax.annotate(
            ambulance["id"],
            (ambulance["lon"], ambulance["lat"]),
            fontsize=8,
            xytext=(5, -12),
            textcoords="offset points",
        )

        route = ambulance["route"]
        if len(route) > 1:
            xs = [point[0] for point in route]
            ys = [point[1] for point in route]
            ax.plot(xs, ys, linestyle="--", linewidth=1.5, alpha=0.8)

    ax.set_title("AmbuLink – Emergency Dispatch Simulation")
    ax.set_xlabel("Longitude (fictional coordinates)")
    ax.set_ylabel("Latitude (fictional coordinates)")
    ax.text(
        0.01, 0.01,
        "Schematic visualization only – not a real road map",
        transform=ax.transAxes,
        fontsize=8,
    )
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(title="Ambulances")
    fig.tight_layout()

    output_file = OUTPUT_DIR / "dispatch_map.png"
    fig.savefig(output_file, dpi=200)
    plt.close(fig)
    return output_file


def main():
    fleet, assignments = dispatch_calls(AMBULANCES, CALLS)

    print("\n========== AMBULINK DISPATCH SIMULATION ==========\n")
    for item in assignments:
        print(
            f'{item["call_id"]} | {item["ambulance_id"]} | '
            f'{item["priority_label"]} | '
            f'{item["distance_km"]} km | '
            f'ETA: {item["estimated_arrival_min"]} min'
        )

    print("\n================ SUMMARY ================\n")
    print(f"Ambulances: {len(fleet)}")
    print(f"Emergency calls: {len(CALLS)}")
    print(f"Assigned calls: {len(assignments)}")
    for ambulance in fleet:
        count = sum(
            1 for item in assignments
            if item["ambulance_id"] == ambulance["id"]
        )
        print(f'{ambulance["id"]}: {count} assigned call(s)')

    json_path = save_results(fleet, assignments)
    map_path = create_map(fleet, CALLS)
    print(f"\nJSON results: {json_path}")
    print(f"Dispatch map: {map_path}")


if __name__ == "__main__":
    main()
