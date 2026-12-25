#!/bin/sh
set -eu
if [ "$(id -u)" -ne 0 ]; then
    echo "Execute com sudo sh install.sh" >&2
    exit 1
fi
cd "$(dirname "$0")"
apt-get update
apt-get install -y python3 python3-venv ffmpeg
id dramabox >/dev/null 2>&1 || useradd --system --home-dir /srv/dramabox --shell /usr/sbin/nologin dramabox
install -d -m 755 /opt/dramabox /opt/dramabox/core
install -d -o dramabox -g dramabox -m 750 /srv/dramabox
install -m 644 main.py import_catalog.py schema.sql requirements.txt /opt/dramabox/
install -m 644 core/*.py /opt/dramabox/core/
install -d -m 755 /opt/dramabox/providers
install -m 644 providers/*.py /opt/dramabox/providers/
install -d -m 755 /opt/dramabox/migrations
install -m 644 migrations/*.sql /opt/dramabox/migrations/
for file in config.json catalog.json; do
    if [ ! -e "/opt/dramabox/$file" ]; then
        install -m 644 "$file" /opt/dramabox/
    fi
done
python3 -m venv /opt/dramabox/.venv
/opt/dramabox/.venv/bin/pip install -r /opt/dramabox/requirements.txt
install -m 644 systemd/dramabox.service systemd/dramabox.timer /etc/systemd/system/
if [ ! -e /etc/dramabox.env ]; then
    umask 077
    printf '%s\n' '# Configure DRAMABOX_DSN before enabling the timer.' > /etc/dramabox.env
fi
systemctl daemon-reload
echo "Configure /etc/dramabox.env e PostgreSQL antes de ativar dramabox.timer."
