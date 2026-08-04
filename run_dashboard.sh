#!/bin/bash

cd /home/travis/pi-dashboard || exit 1

source venv/bin/activate

python fetch_data.py
python render_dashboard.py

deactivate

sudo fbi -T 1 -d /dev/fb0 -noverbose -a /home/travis/pi-dashboard/dashboard.png

