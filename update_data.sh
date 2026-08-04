#!/bin/bash
cd /home/travis/pi-dashboard || exit 1
source venv/bin/activate
python fetch_data.py
python render_dashboard.py
deactivate

# Tell the already-running fbi to reload the image (no flicker/restart)
sudo killall -USR1 fbi
