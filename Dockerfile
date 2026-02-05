FROM python:3.8.5

RUN pip install faker
RUN pip install psycopg

COPY . .

CMD [ "python", "./seeds/seed_data.py" ]
