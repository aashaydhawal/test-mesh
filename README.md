# test-mesh

**A Python-based test execution platform, evolving from a local test runner into an observable, distributed execution system.**

## Overview

test-mesh is an engineering project focused on designing and implementing reliable test execution infrastructure.

The project begins with a local Python test runner and progressively introduces asynchronous execution, API-based control, observability, and distributed worker coordination.

The primary objective is to explore practical software engineering challenges involving execution life cycle management, concurrency, fault tolerance, system reliability, and distributed systems.

## Project Objectives

- Discover and collect Python test functions.
- Execute tests and classify their outcomes.
- Capture structured execution results and timing.
- Support concurrent execution with controlled resource usage.
- Manage test runs through HTTP APIs.
- Instrument the system for operational visibility.
- Extend execution across distributed workers.

## Architecture

The architecture evolves incrementally across five milestones.

Version	Scope	                                                                         Window

v0.1	Local test discovery, collection, execution, reporting and CLI	                  Done
v0.2	Asynchronous execution, bounded concurrency, timeouts and cancellation	          IN progress
v0.3	FastAPI control plane, Postgres persistent run lifecycle, idempotency, 
        cancel, Docker Compose, Jenkins pipeline	                                     Dec 7-20
tmctl	Go CLI client for the API	                                                     Dec 14-20
v0.4	OpenTelemetry, Prometheus, Grafana, structured logs, Locust, 
injected-failure investigation, AI triage module 
(optional: sharding, flaky detection)	                                               Dec 21 - Jan 3
v0.5	Distributed execution, scheduling, retries and recovery: 
heartbeats, leases, dedup, Kubernetes, Go worker agent, kill-a-worker demo

## Current Development Status

**Active milestone: v0.1 — Local Runner**

The local runner is under development. Feature completeness and automated qualification are being established.

## Repository Structure

```text
docs/       Architecture and engineering decisions
src/        test-mesh implementation
tests/      Automated qualification tests
```

## Getting Started

Setup instructions, required Python version, dependencies and execution commands will be documented as the repository implementation is verified.

## Testing

Pytest is used to validate framework correctness, edge cases and failure behavior.

## Engineering Documentation

Architecture decisions, implementation trade-offs, failure investigations and known limitations are maintained under `docs/`.

## Known Limitations

Current limitations will be documented as features are implemented and qualified.

## Project Status

This project is under active development. Features will be marked complete only after implementation and qualification tests have passed.
