#! /bin/bash
crontab -l | { cat; echo "*/$BACKUP_INTERVAL_CRON * * * * /create_backup.sh $BACKUP_RETENTION_COUNT $CREATOR_NAME $CREATOR_PASSWORD $DB $HOST $PORT >> /var/log/cron.log 2>&1"; } | crontab -
