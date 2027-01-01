[Unit]
Description=Al Nawawi Centre WordPress backup
Documentation=file://__REPO_DIR__/docs/RUNBOOK.md
After=network-online.target mariadb.service
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=__REPO_DIR__/infra/backup.sh
Nice=10
IOSchedulingClass=idle
PrivateTmp=true
