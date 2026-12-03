# Route Planner (Graphhopper)

A command-line route planner. It asks for a vehicle profile (car, bike or foot), a starting
location and a destination, then uses the Graphhopper Geocoding and Routing APIs to show the
trip distance, duration and step-by-step directions.

It started as Cisco Networking Academy Lab 4.9.2 (kept in `archive/lab_4_9_2_original.py`)
and was extended by a team of four for Project Activity 3 - Social Coding. In Project Activity 4 it gained
trip history, multi-stop routes and estimated arrival time, plus automated tests and a CI/CD pipeline
on GitHub Actions.

## Features

- Vehicle profiles: car, bike, foot
- Input validation: the program re-asks for empty, symbol-only, too long, unknown or invalid input
- Clear error messages for a wrong API key, no internet, rate limits, no route and identical start and end
- Unit choice: miles or km (type `units` after any route to change it)
- Colored, table-style directions (long instructions wrap inside the table)
- Fuel cost estimate for car trips
- Multiple stops: add up to 3 stops between the start and the destination (one combined route)
- Estimated arrival time, shown next to the trip duration
- Trip history: every completed trip is saved to `history.json`; type `history` after a route to list past trips
- API key kept out of the code (environment variable), and never printed
- Automated tests and a CI pipeline that checks every push and pull request

## Requirements

- Python 3.8 or newer
- A free Graphhopper API key: sign up at https://www.graphhopper.com/ and create an API key

## Setup

```bash
git clone https://github.com/<owner>/<repo>.git
cd <repo>

python -m venv .venv
source .venv/bin/activate          # macOS / Linux
.venv\Scripts\Activate.ps1         # Windows PowerShell

pip install -r requirements.txt
```

Set your API key (never put it in the code or commit it):

```bash
export GRAPHHOPPER_KEY="your-key-here"       # macOS / Linux
$env:GRAPHHOPPER_KEY="your-key-here"         # Windows PowerShell (this window only)
```

## Run

```bash
python main.py
```

Type `q` or `quit` at any prompt to exit.

Example session:

```
Show distances in miles or km? (miles/km): miles
Enter a vehicle profile from the list above: car
Starting Location: Washington, D.C.
Found: Washington, District of Columbia, United States (Location Type: city)
Add a stop (press Enter to skip):
Destination: Baltimore, Maryland
Found: Baltimore, Maryland, United States (Location Type: city)
Estimate the fuel cost for this trip? (y/n): y
Fuel economy (miles per gallon): 25
Fuel price per gallon: 3.50

Distance        38.6 mi
Duration        00:51:29
Est. fuel cost  5.40
Estimated arrival: 02:15 PM on Dec 03, 2026
```

To add stops, type a place at the "Add a stop" prompt (up to 3), then press Enter when done.
At the last prompt of a route, type `history` to list saved trips.

## Project structure

| File | Purpose | Owner |
|------|---------|-------|
| `main.py` | Program flow: vehicle, location and stop prompts, arrival time, trip saving, main loop | Lauryan Amigo |
| `utils.py` | Shared helpers: `ask()`, quit handling, API key, colored messages | Lauryan Amigo |
| `api.py` | Graphhopper requests, location validation, geocoding, routing (including multi-stop routes), API error handling | Donjan Cagurangan |
| `display.py` | Units, calculations, fuel cost, colored table output | Guillana Domingo |
| `history.py` | Saves and loads completed trips in `history.json` | Guillana Domingo |
| `arrival.py` | Estimated arrival time | Lauryan Amigo |
| `tests/test_planner.py` | Automated tests (no network or key needed) | Mica Ong |
| `tests/test_history.py` | Tests for trip history | Guillana Domingo |
| `tests/test_arrival.py` | Tests for arrival time | Lauryan Amigo |
| `tests/test_multi_route.py` | Tests for multi-stop routing | Donjan Cagurangan |
| `.flake8`, `conftest.py` | Lint rules and pytest setup | Mica Ong |
| `.github/workflows/ci.yml` | The CI pipeline (GitHub Actions) | Mica Ong |
| `docs/QA_LOG.md` | Manual test log | Mica Ong |
| `archive/lab_4_9_2_original.py` | The original lab code, for reference | - |

## How the modules fit together

`utils.py` has no dependencies on the other modules. `api.py`, `display.py`, `history.py` and
`arrival.py` are independent of each other (`api.py` and `display.py` import only `utils.py`).
`main.py` imports all of them and runs the program. The list of public functions and
their inputs and outputs is at the top of `api.py` and `display.py`.

Data shapes passed between modules:

- **location**: a tuple `(lat, lng, name)`
- **path** (route): Graphhopper's `paths[0]`, using `distance` (meters), `time` (milliseconds) and `instructions`
- **points** (multi-stop route): a list of locations in order: start, any stops, destination (2 to 5 items)
- **trip** (saved in `history.json`): `{"vehicle", "start", "end", "stops", "distance_km", "duration", "saved_at"}`
- **fuel_info**: `{"unit": "miles" or "km", "efficiency": float, "price": float}`
  (miles: miles per gallon and price per gallon; km: liters per 100 km and price per liter)

## Tests

Install the tools once:

```bash
pip install pytest pytest-cov flake8
```

Run the tests and the style check from the project root:

```bash
pytest -v
flake8 .
```

To see test coverage:

```bash
pytest --cov=.
```

The tests mock the Graphhopper calls, so they need no internet connection or API key.
Manual test cases are listed in `docs/QA_LOG.md`.

## CI/CD pipeline

The pipeline uses GitHub Actions (`.github/workflows/ci.yml`). It runs on every push and on every
pull request into `main`. It:

1. Checks out the code and sets up Python 3.11
2. Installs the dependencies from `requirements.txt`, plus pytest, pytest-cov and flake8
3. Runs `flake8 .` (style check, rules in `.flake8`)
4. Runs `pytest --cov=. --cov-fail-under=60` (tests, failing if coverage drops below 60%)

If any step fails, the run turns red. Branch protection on `main` requires a pull request, 1 approval
from a teammate and a passing `test` check before merging, so broken code cannot reach `main`.

## Team workflow

- All changes go through a pull request that a different teammate reviews and approves.
- Branches: `feature/display-units-fuel`, `feature/api-validation`, `feature/main-flow`, `feature/tests-docs`.
- Pull the latest `main` before starting new work.
- Branches for Project Activity 4: `feature/ci-pipeline`, `feature/history`, `feature/waypoints`, `feature/eta`, `feature/main-wiring`.
- Branch protection is on for `main`: a pull request, 1 approval and a green CI check are required to merge.

## Backlog (future enhancements)

- Route options: avoid tolls and motorways
- Save directions to a text or JSON file
- Choose a departure time for the arrival estimate
- Clear or export the trip history
- Traffic information
- Compare alternative routes
- Currency choice for fuel cost
- GUI or web front end

## Continuing the project

1. Read the public function list at the top of `api.py` and `display.py`.
2. Add new features in the module that owns that kind of work and keep the signatures stable.
3. Add a test in the `tests/` folder and a row in `docs/QA_LOG.md`.
4. Run `pytest -v` and `flake8 .` locally before pushing.
5. Open a pull request and wait for the green CI check and a teammate's approval.
