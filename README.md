# Cluster Job Manager – REST API (PDC Assignment 04)

A small RESTful web application for the course **Parallel and Distributed Computing (2026F)**, Chenab University, Gujrat.
The browser (client) talks to a Flask REST API (server) using HTTP methods and JSON to manage the **nodes** of a computer cluster and the **jobs** running on them.

**Group:** Usman Rauf (BSCS-2Y012613001), Syed Fateh Ali (BSCS-2Y012613005), Hassan Sajid (BSCS-2Y012613006)
**Submitted to:** Dr. Nadeem Qaisar Mehmood

## Pages
| Page | URL | What it does |
|---|---|---|
| Dashboard | `/` | Live totals from `GET /api/stats` and recent jobs |
| Nodes | `/nodes` | Add, update and delete cluster nodes |
| Jobs | `/jobs` | Submit jobs, change status, filter, delete |
| API Tester | `/api-tester` | Send any request and see the raw JSON response |
| About | `/about` | Architecture, endpoints and group members |

## REST API
| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | `/api/nodes` | List nodes (`?status=active`) | 200 |
| GET | `/api/nodes/<id>` | One node | 200 |
| POST | `/api/nodes` | Add node | 201 |
| PUT | `/api/nodes/<id>` | Update node | 200 |
| DELETE | `/api/nodes/<id>` | Delete node | 200 |
| GET | `/api/jobs` | List jobs (`?status=pending`) | 200 |
| GET | `/api/jobs/<id>` | One job | 200 |
| POST | `/api/jobs` | Submit job | 201 |
| PUT | `/api/jobs/<id>` | Update job | 200 |
| DELETE | `/api/jobs/<id>` | Delete job | 200 |
| GET | `/api/stats` | Dashboard summary | 200 |

Errors are returned as JSON: `400` invalid data, `404` not found, `405` method not allowed.

## Run locally
```
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000

## Deploy (Render)
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

Data is kept in `data.json` (created automatically with sample data). On free hosting it goes back to the sample data whenever the server restarts.
