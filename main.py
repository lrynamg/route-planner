"""Program flow: ties utils.py, api.py, display.py, arrival.py and history.py together.

Owner: Lauryan Amigo (Scrum Leader)

Run with:  python main.py     (after setting GRAPHHOPPER_KEY, see README.md)

Flow: choose units once, then loop { vehicle, start, optional stops,
destination -> route -> optional fuel estimate -> show directions ->
arrival time -> save trip -> next action }.
Typing q or quit at ANY prompt ends the program (see utils.ask).
At the next-action prompt, type 'history' to list saved trips.
"""
import sys
from datetime import datetime

from colorama import Fore

import api
import display
from arrival import format_eta
from history import DEFAULT_FILE as HISTORY_FILE
from history import format_history, load_trips, save_trip
from utils import QuitRequested, ask, get_api_key, print_error, print_info


def choose_vehicle():
    """Ask for a vehicle profile until a valid one is entered."""
    print("\n" + Fore.CYAN + "+" * 45)
    print(Fore.CYAN + "Vehicle profiles available on Graphhopper:")
    print(Fore.CYAN + "+" * 45)
    print(", ".join(api.PROFILES))
    print(Fore.CYAN + "+" * 45)
    while True:
        vehicle = ask("Enter a vehicle profile from the list above: ").lower()
        if vehicle in api.PROFILES:
            return vehicle
        print_error("'{0}' is not valid. Choose from: {1}.".format(
            vehicle, ", ".join(api.PROFILES)))


def get_location(prompt, key, optional=False):
    """Ask for a place until it is valid and found. Returns (lat, lng, name).

    If optional is True, pressing Enter on an empty answer returns None.
    """
    while True:
        answer = ask(prompt)
        if optional and not answer.strip():
            return None
        text, error = api.validate_location(answer)
        if error:
            print_error(error)
            continue

        json_status, lat, lng, new_loc = api.geocoding(text, key)
        if lat is not None:
            return lat, lng, new_loc

        if json_status in (401, 403):  # re-typing cannot fix a bad key
            sys.exit(1)
        if json_status is None:
            print_info("Check your internet connection, then try again "
                       "(or type q to quit).")


def get_stops(key):
    """Ask for optional stops between the start and the destination."""
    stops = []
    while len(stops) < api.MAX_POINTS - 2:
        if stops:
            prompt = "Add another stop (press Enter when done): "
        else:
            prompt = "Add a stop (press Enter to skip): "
        stop = get_location(prompt, key, optional=True)
        if stop is None:
            break
        stops.append(stop)
    return stops


def finish_trip(path, orig, stops, dest, vehicle):
    """Show the estimated arrival time and save the trip to the history file."""
    seconds = path["time"] / 1000  # Graphhopper reports time in milliseconds
    print_info("Estimated arrival: " + format_eta(datetime.now(), seconds))
    trip = {
        "vehicle": vehicle,
        "start": orig[2],
        "end": dest[2],
        "stops": [stop[2] for stop in stops],
        "distance_km": round(path["distance"] / 1000, 2),
        "duration": "{0} min".format(round(seconds / 60)),
    }
    try:
        save_trip(HISTORY_FILE, trip)
    except OSError as err:
        print_error("Could not save the trip history: " + str(err))


def next_action(unit):
    """After a route: Enter = another route, 'units' = change units,
    'history' = list saved trips, q = quit."""
    while True:
        answer = ask("\nPress Enter for another route, type 'units' to change "
                     "units, 'history' to view past trips, or q to quit: ").lower()
        if answer == "history":
            print(format_history(load_trips(HISTORY_FILE)))
            continue
        if answer == "units":
            return display.choose_unit()
        return unit


def main():
    key = get_api_key()
    print_info("Route Planner - type q or quit at any prompt to exit.")

    try:
        unit = display.choose_unit()

        while True:
            vehicle = choose_vehicle()
            orig = get_location("Starting Location: ", key)
            stops = get_stops(key)
            dest = get_location("Destination: ", key)

            path, error = api.get_multi_route([orig] + stops + [dest], vehicle, key)
            if error:
                print_error(error)
                print_info("Try a different pair of locations or vehicle.")
                continue

            if stops:
                names = [place[2] for place in [orig] + stops + [dest]]
                print_info("Route: " + " -> ".join(names))
            fuel_info = display.ask_fuel_info(unit, vehicle)
            display.display_route(path, orig, dest, vehicle, unit, fuel_info)
            finish_trip(path, orig, stops, dest, vehicle)
            unit = next_action(unit)
    except QuitRequested:
        print_info("Goodbye!")
    except KeyboardInterrupt:
        print_info("\nGoodbye!")


if __name__ == "__main__":
    main()
