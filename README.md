# Feed My Fish — Phase 1 (Python Rebuild)

This is a modernized Phase 1 rebuild of the original Raspberry Pi fish feeder project.

## What Phase 1 includes

- FastAPI web app
- Manual feed button from browser
- JSON API endpoint for feeding
- Scheduled feeding with APScheduler
- Simulation mode for safe testing before real GPIO usage
- Raspberry Pi stepper motor control using `RPi.GPIO`
- Simple dashboard for recent feed events and status

## Recommended first steps

1. Create a folder on your Raspberry Pi:
   - `mkdir -p ~/feedmyfish_phase1`
2. Copy these files into that folder.
3. Create and activate a virtual environment:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
4. Install dependencies:
   - `pip install -r requirements.txt`
5. Copy `.env.example` to `.env`
6. Leave `GPIO_ENABLED=false` for initial testing.
7. Run the app:
   - `python run.py`
8. Open:
   - `http://<your-pi-ip>:8000`

## API

### Feed the fish

`POST /api/feed`

Example body:

```json
{
  "steps": 10240,
  "source": "dashboard"
}
```

## Notes on the motor

This starter code assumes a 28BYJ-48 style stepper with a 4-pin driver board using a half-step sequence.
If your motor/driver differs, update `app/hardware.py`.

## Before enabling real GPIO

- Confirm the wiring
- Confirm your motor driver voltage and current requirements
- Start with a very small step count
- Watch for heat or binding
