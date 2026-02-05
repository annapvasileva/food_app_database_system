FROM ubuntu:latest

RUN apt-get update && apt-get install -y cron && apt-get install -y postgresql-client

ARG BACKUP_RETENTION_COUNT
ARG BACKUP_INTERVAL_CRON
ARG CREATOR_NAME
ARG CREATOR_PASSWORD
ARG DB
ARG HOST
ARG PORT

ENV BACKUP_RETENTION_COUNT $BACKUP_RETENTION_COUNT
ENV BACKUP_INTERVAL_CRON $BACKUP_INTERVAL_CRON
ENV CREATOR_NAME $POSTGRES_USER
ENV CREATOR_PASSWORD $POSTGRES_PASSWORD
ENV DB $POSTGRES_DB
ENV HOST $POSTGRES_CONTAINER_NAME
ENV PORT $POSTGRES_DB_PORT

COPY ./backups/create_backup.sh .
COPY ./backups/create_cron_task.sh .

RUN chmod 700 ./create_cron_task.sh
RUN chmod 700 ./create_backup.sh
RUN ./create_cron_task.sh

RUN touch /var/log/cron.log && chmod 666 /var/log/cron.log

CMD ["cron", "-f"]
