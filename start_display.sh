#!/bin/bash
cd /home/travis/pi-dashboard || exit 1
exec fbi -T 1 -d /dev/fb0 -noverbose -a /home/travis/pi-dashboard/dashboard.png
