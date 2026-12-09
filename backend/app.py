from pathlib import Path
from threading import Lock
from backend.regression_runner import RegressionRunner
from flask import Flask, jsonify, abort
from werkzeug.exceptions import HTTPException
from backend.live_api import create_live_blueprint
from backend.trace_store import TraceStore
from backend.replay_engine import ReplayEngine
from backend.minimizer import TraceMinimizer
from backend.test_generator import RegressionTestGenerator


BASE_DIR = Path(__file__).resolve().parent.parent


def create_app(trace_dir=None, generated_dir=None):
    

    app = Flask(
        __name__,
        static_folder=str(BASE_DIR / "frontend"),
        static_url_path="/static"
    )

    @app.get("/")
    def dashboard():
        return app.send_static_file("index.html")

    trace_dir = Path(
        trace_dir or BASE_DIR / "datasets" / "traces"
    )

    generated_dir = Path(
        generated_dir or BASE_DIR / "generated_tests"
    )

    trace_paths = {
        "original": trace_dir / "stale_read.json",
        "minimized": trace_dir / "minimized_stale_read.json"
    }

    generated_test_path = (
        generated_dir / "test_stale_read_regression.py"
    )

    artifact_lock = Lock()

    # Validate trace names
    def get_trace_path(trace_name):

        if trace_name not in trace_paths:

            abort(404, description="Unknown trace name")

        path = trace_paths[trace_name]

        if not path.is_file():

            abort(404, description="Trace file not found")

        return path

    # API 1: Health check
    @app.get("/api/health")
    def health():

        return jsonify({
            "status": "healthy",
            "service": "STALETRACE",
            "version": "1.0.0"
        })

    # API 2: List available traces
    @app.get("/api/traces")
    def list_traces():

        traces = []

        with artifact_lock:

            for name, path in trace_paths.items():

                if not path.is_file():
                    continue

                trace = TraceStore.load_trace(path)

                traces.append({
                    "name": name,
                    "filename": path.name,
                    "event_count": len(trace["events"]),
                    "size_bytes": path.stat().st_size
                })

        return jsonify({
            "status": "success",
            "traces": traces,
            "total": len(traces)
        })

    # API 3: Retrieve an execution trace
    @app.get("/api/traces/<trace_name>")
    def retrieve_trace(trace_name):

        with artifact_lock:

            path = get_trace_path(trace_name)

            trace = TraceStore.load_trace(path)

        return jsonify({
            "status": "success",
            "trace_name": trace_name,
            "trace": trace
        })

    # API 4: Deterministic replay
    @app.post("/api/replay/<trace_name>")
    def replay_trace(trace_name):

        with artifact_lock:

            path = get_trace_path(trace_name)

            trace = TraceStore.load_trace(path)

        result = ReplayEngine().replay(trace)

        return jsonify({
            "status": "success",
            "trace_name": trace_name,
            "result": result
        })

    # API 5: Delta debugging
    @app.post("/api/minimize")
    def minimize_trace():

        with artifact_lock:

            input_path = get_trace_path("original")

            output_path = trace_paths["minimized"]

            report = TraceMinimizer().minimize_trace(
                input_path,
                output_path
            )

            # Avoid exposing absolute system paths
            report["original_trace"] = input_path.name

            report["minimized_trace"] = output_path.name

        return jsonify({
            "status": "success",
            "report": report
        })

    # API 6: Regression test generation
    @app.post("/api/generate-test")
    def generate_test():

        with artifact_lock:

            trace_path = get_trace_path("minimized")

            report = RegressionTestGenerator().generate(
                trace_path,
                generated_test_path
            )

            report["output_file"] = generated_test_path.name

        return jsonify({
            "status": "success",
            "report": report
        })

    # API 7: Retrieve generated Python source code
    @app.get("/api/generated-test")
    def retrieve_generated_test():

        with artifact_lock:

            if not generated_test_path.is_file():

                abort(
                    404,
                    description="Generated test not found"
                )

            source_code = generated_test_path.read_text(
                encoding="utf-8"
            )

        return jsonify({
            "status": "success",
            "filename": generated_test_path.name,
            "language": "python",
            "lines": len(source_code.splitlines()),
            "source_code": source_code
        })

        # API 8: Execute generated regression test
    @app.post("/api/run-regression/<mode>")
    def run_regression(mode):

        if mode not in RegressionRunner.SERVICE_MODULES:

            abort(
                404,
                description="Unknown regression mode"
            )

        with artifact_lock:

            trace_path = get_trace_path("minimized")

            if not generated_test_path.is_file():

                abort(
                    404,
                    description="Generated test not found"
                )

            result = RegressionRunner().run(
                trace_path,
                generated_test_path,
                mode
            )

        return jsonify({
            "status": "success",
            "result": result
        })

    # Handle HTTP errors
    @app.errorhandler(HTTPException)
    def handle_http_error(error):

        return jsonify({
            "status": "error",
            "message": error.description
        }), error.code

    # Handle invalid trace data
    @app.errorhandler(ValueError)
    def handle_validation_error(error):

        app.logger.warning(
            "Validation error: %s", error
        )

        return jsonify({
            "status": "error",
            "message": "Invalid or unsupported trace data"
        }), 422

    # Handle missing files
    @app.errorhandler(FileNotFoundError)
    def handle_missing_file(error):

        return jsonify({
            "status": "error",
            "message": "Required file not found"
        }), 404

    # Handle unexpected errors
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):

        app.logger.exception(
            "Unexpected STALETRACE error"
        )

        return jsonify({
            "status": "error",
            "message": "Internal server error"
        }), 500
    app.register_blueprint(create_live_blueprint())

    return app


app = create_app()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5050,
        debug=False
    )