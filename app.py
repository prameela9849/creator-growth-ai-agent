from flask import Flask, request, jsonify
from agent import manager_agent

app = Flask(__name__)

@app.route("/run-agent", methods=["POST"])
def run_agent():
    try:
        data = request.get_json(force=True)  # FIX 1 (important)
        
        goal = data.get("goal", "Grow my YouTube channel")

        result = manager_agent(goal)

        return jsonify({
            "status": "success",
            "data": result
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })

if __name__ == "__main__":
    app.run(port=5000, debug=True)