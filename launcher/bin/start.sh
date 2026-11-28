#!/bin/sh
PATH=/usr/bin:/usr/sbin:/bin:/sbin
export PATH
BASE=/mnt/us/extensions/NativeHome
exec > "$BASE/launch.log" 2>&1
fail() { eips 1 3 "Home launch failed. Reconnect USB."; exit 1; }
eips 1 2 "Opening home dashboard..."
lipc-set-prop -i com.lab126.cmd wirelessEnable 1
sleep 3
/mnt/us/python3/bin/python3.9 /mnt/us/home-controller/manage.py || fail
/mnt/us/python3/bin/python3.9 "$BASE/bin/prepare.py" || fail
sqlite3 /var/local/appreg.db "INSERT INTO handlerIds (handlerId) SELECT 'com.swapneel.NativeHome' WHERE NOT EXISTS (SELECT 1 FROM handlerIds WHERE handlerId='com.swapneel.NativeHome');" || fail
sqlite3 /var/local/appreg.db "BEGIN; DELETE FROM properties WHERE handlerId='com.swapneel.NativeHome' AND name IN ('command','unloadPolicy'); INSERT INTO properties(handlerId,name,value) VALUES('com.swapneel.NativeHome','command','/bin/sh /mnt/us/extensions/NativeHome/bin/run.sh'); INSERT INTO properties(handlerId,name,value) VALUES('com.swapneel.NativeHome','unloadPolicy','unloadOnPause'); COMMIT;" || fail
lipc-set-prop com.lab126.appmgrd start app://com.swapneel.NativeHome || fail
(sleep 5; eips -f '') </dev/null >> "$BASE/launch.log" 2>&1 &
