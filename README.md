# WebGL Hitbox Generator

A lightweight, Dockerized Python tool using OpenCV to automatically generate normalized polygon hitboxes from transparent PNG images. Designed specifically for custom 2D WebGL game engines using the Separating Axis Theorem (SAT) for collision detection.

## Features
* **Resolution Independent:** Generates vertices normalized to a `[-0.5, 0.5]` range relative to the center of the image. This ensures hitboxes scale perfectly regardless of the runtime rendering size.
* **Alpha Channel Detection:** Automatically ignores fully transparent pixels and outlines the main opaque shape.
* **Tolerance Control:** Easily adjust the precision of the generated polygon (more vertices for complex shapes, fewer for better performance).
* **Dockerized:** Runs entirely via Docker (Headless OpenCV), keeping your host machine clean from Python virtual environments and dependencies.

## Prerequisites
* [Docker](https://docs.docker.com/get-docker/) installed and running.
* [Task](https://taskfile.dev/) installed for running commands.

## Setup

1. Open your terminal in the root directory of this repository.
2. Build the Docker image:
   ```bash
   task build