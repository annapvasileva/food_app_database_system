#!/bin/sh

host="$1"
user="$2"
password="$3"
db="$4"
shift 4
cmd="$@"

# -c      =command
#   \q    quit
until PGPASSWORD=$password psql -h "$host" -U "$user" -d "$db" -c '\q'; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 1
done

>&2 echo "Postgres is up - executing command"
exec $cmd