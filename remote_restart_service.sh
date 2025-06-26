#!/bin/bash

USER="root"
HOST="119.59.124.56"
SERVICE="odg"  # เปลี่ยนเป็นชื่อ service ที่ต้องการ restart

ssh ${USER}@${HOST} "sudo systemctl restart ${SERVICE}"
