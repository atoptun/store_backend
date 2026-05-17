#!/bin/bash

docker compose up -d --build --scale celery_worker=4
