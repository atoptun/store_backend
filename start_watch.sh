#!/bin/bash

docker compose -f compose.yml up --build --watch --scale celery_worker=4
