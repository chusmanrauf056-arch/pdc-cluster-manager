# PDC Assignment 04 - REST Architecture
# Cluster Job Manager - Flask REST API + web client
# Group: Usman Rauf (BSCS-2Y012613001), Syed Fateh Ali (BSCS-2Y012613005), Hassan Sajid (BSCS-2Y012613006)

import json
import os
import threading
from datetime import datetime

from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
app.json.sort_keys = False   # keep JSON keys in the same order as written

DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")
lock = threading.Lock()   # only one request changes the data at a time

NODE_STATUS = ["active", "idle", "offline"]
JOB_STATUS = ["pending", "running", "completed", "failed"]

SEED = {
    "nodes": [
        {"id": 1, "name": "node-01", "ip": "192.168.10.11", "cpu_cores": 8, "status": "active"},
        {"id": 2, "name": "node-02", "ip": "192.168.10.12", "cpu_cores": 8, "status": "active"},
        {"id": 3, "name": "node-03", "ip": "192.168.10.13", "cpu_cores": 4, "status": "idle"},
    ],
    "jobs": [
        {"id": 1, "title": "Matrix multiplication 2000x2000", "node_id": 1, "status": "completed", "created_at": "2026-12-14 10:15"},
        {"id": 2, "title": "Word count on log files", "node_id": 2, "status": "running", "created_at": "2026-12-15 09:40"},
        {"id": 3, "title": "Image resize batch", "node_id": 3, "status": "pending", "created_at": "2026-12-15 11:05"},
    ],
}


# ---------------- data store (JSON file) ----------------
def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(SEED)
    with open(DATA_FILE) as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def next_id(items):
    return max([i["id"] for i in items], default=0) + 1


def find(items, item_id):
    return next((i for i in items if i["id"] == item_id), None)


def error(message, code):
    return jsonify({"error": message}), code


# ---------------- web pages (client side) ----------------
@app.route("/")
def page_dashboard():
    return render_template("index.html", page="home")


@app.route("/nodes")
def page_nodes():
    return render_template("nodes.html", page="nodes")


@app.route("/jobs")
def page_jobs():
    return render_template("jobs.html", page="jobs")


@app.route("/api-tester")
def page_tester():
    return render_template("api_tester.html", page="tester")


@app.route("/about")
def page_about():
    return render_template("about.html", page="about")


# ---------------- REST API: nodes ----------------
@app.route("/api/nodes", methods=["GET"])
def get_nodes():
    data = load_data()
    status = request.args.get("status")          # optional filter: /api/nodes?status=active
    nodes = [n for n in data["nodes"] if not status or n["status"] == status]
    return jsonify(nodes), 200


@app.route("/api/nodes/<int:node_id>", methods=["GET"])
def get_node(node_id):
    node = find(load_data()["nodes"], node_id)
    if not node:
        return error("Node not found", 404)
    return jsonify(node), 200


@app.route("/api/nodes", methods=["POST"])
def create_node():
    body = request.get_json(silent=True) or {}
    name = str(body.get("name", "")).strip()
    ip = str(body.get("ip", "")).strip()
    cores = body.get("cpu_cores")
    status = body.get("status", "idle")
    if not name or not ip:
        return error("name and ip are required", 400)
    if not isinstance(cores, int) or cores < 1:
        return error("cpu_cores must be a positive number", 400)
    if status not in NODE_STATUS:
        return error("status must be one of " + ", ".join(NODE_STATUS), 400)
    with lock:
        data = load_data()
        node = {"id": next_id(data["nodes"]), "name": name, "ip": ip, "cpu_cores": cores, "status": status}
        data["nodes"].append(node)
        save_data(data)
    return jsonify(node), 201


@app.route("/api/nodes/<int:node_id>", methods=["PUT"])
def update_node(node_id):
    body = request.get_json(silent=True) or {}
    with lock:
        data = load_data()
        node = find(data["nodes"], node_id)
        if not node:
            return error("Node not found", 404)
        if "status" in body and body["status"] not in NODE_STATUS:
            return error("status must be one of " + ", ".join(NODE_STATUS), 400)
        if "cpu_cores" in body and (not isinstance(body["cpu_cores"], int) or body["cpu_cores"] < 1):
            return error("cpu_cores must be a positive number", 400)
        for key in ["name", "ip", "cpu_cores", "status"]:
            if key in body:
                node[key] = body[key]
        save_data(data)
    return jsonify(node), 200


@app.route("/api/nodes/<int:node_id>", methods=["DELETE"])
def delete_node(node_id):
    with lock:
        data = load_data()
        node = find(data["nodes"], node_id)
        if not node:
            return error("Node not found", 404)
        data["nodes"].remove(node)
        for job in data["jobs"]:              # jobs of a removed node become unassigned
            if job["node_id"] == node_id:
                job["node_id"] = None
        save_data(data)
    return jsonify({"message": "Node " + str(node_id) + " deleted"}), 200


# ---------------- REST API: jobs ----------------
@app.route("/api/jobs", methods=["GET"])
def get_jobs():
    data = load_data()
    status = request.args.get("status")
    jobs = [j for j in data["jobs"] if not status or j["status"] == status]
    return jsonify(jobs), 200


@app.route("/api/jobs/<int:job_id>", methods=["GET"])
def get_job(job_id):
    job = find(load_data()["jobs"], job_id)
    if not job:
        return error("Job not found", 404)
    return jsonify(job), 200


@app.route("/api/jobs", methods=["POST"])
def create_job():
    body = request.get_json(silent=True) or {}
    title = str(body.get("title", "")).strip()
    node_id = body.get("node_id")
    if not title:
        return error("title is required", 400)
    with lock:
        data = load_data()
        if node_id is not None and not find(data["nodes"], node_id):
            return error("node_id does not exist", 400)
        job = {"id": next_id(data["jobs"]), "title": title, "node_id": node_id,
               "status": "pending", "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")}
        data["jobs"].append(job)
        save_data(data)
    return jsonify(job), 201


@app.route("/api/jobs/<int:job_id>", methods=["PUT"])
def update_job(job_id):
    body = request.get_json(silent=True) or {}
    with lock:
        data = load_data()
        job = find(data["jobs"], job_id)
        if not job:
            return error("Job not found", 404)
        if "status" in body and body["status"] not in JOB_STATUS:
            return error("status must be one of " + ", ".join(JOB_STATUS), 400)
        if "node_id" in body and body["node_id"] is not None and not find(data["nodes"], body["node_id"]):
            return error("node_id does not exist", 400)
        for key in ["title", "node_id", "status"]:
            if key in body:
                job[key] = body[key]
        save_data(data)
    return jsonify(job), 200


@app.route("/api/jobs/<int:job_id>", methods=["DELETE"])
def delete_job(job_id):
    with lock:
        data = load_data()
        job = find(data["jobs"], job_id)
        if not job:
            return error("Job not found", 404)
        data["jobs"].remove(job)
        save_data(data)
    return jsonify({"message": "Job " + str(job_id) + " deleted"}), 200


# ---------------- REST API: summary ----------------
@app.route("/api/stats", methods=["GET"])
def get_stats():
    data = load_data()
    count = lambda items, s: len([i for i in items if i["status"] == s])
    return jsonify({
        "total_nodes": len(data["nodes"]),
        "active_nodes": count(data["nodes"], "active"),
        "total_cpu_cores": sum(n["cpu_cores"] for n in data["nodes"]),
        "total_jobs": len(data["jobs"]),
        "pending_jobs": count(data["jobs"], "pending"),
        "running_jobs": count(data["jobs"], "running"),
        "completed_jobs": count(data["jobs"], "completed"),
    }), 200


@app.errorhandler(404)
def not_found(e):
    if request.path.startswith("/api/"):
        return error("Endpoint not found", 404)
    return render_template("index.html", page="home"), 404


@app.errorhandler(405)
def not_allowed(e):
    return error("Method not allowed", 405)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
