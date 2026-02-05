#! /bin/bash

BACKUP_RETENTION_COUNT="$1"
CREATOR_NAME="$2"
CREATOR_PASSWORD="$3"
DB="$4"
HOST="$5"
PORT="$6"

dirname="db_backups"
if [[ ! -d "/$dirname" ]]
then
    mkdir "/$dirname"
fi

now=$(date +"%Y_%m_%d__%H_%M_%S")

pg_dump --dbname="postgresql://postgres_user:postgres_password@postgres:5432/main_db" > /$dirname/$now.dump

files_cnt=$(ls /$dirname | wc -l)

if [[ "$files_cnt" > "$BACKUP_RETENTION_COUNT" ]]
then 
    cnt_to_remove=$(("$files_cnt" - "$BACKUP_RETENTION_COUNT")) 
    for name in $(ls /$dirname | head -n "$cnt_to_remove")
    do
        rm "/$dirname/$name"
    done
fi
