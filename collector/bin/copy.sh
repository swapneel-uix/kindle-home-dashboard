#!/bin/sh
set -e
BASE=/mnt/us/extensions/HomeFirmwareCopy
cp /usr/bin/mesquite "$BASE/mesquite-original.bin"
sync
eips 1 3 "Firmware copy saved. Reconnect USB."
