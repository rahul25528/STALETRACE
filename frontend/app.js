const refreshButton = document.getElementById("refresh-button");

const message = document.getElementById("dashboard-message");

// Reusable API request function
async function apiRequest(endpoint, method = "GET") {
  const response = await fetch(endpoint, {
    method: method,
    cache: "no-store",
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || `HTTP ${response.status}`);
  }

  return data;
}

// Update text safely
function setText(id, value) {
  document.getElementById(id).textContent = value;
}

// Check Flask server status
async function checkServerHealth() {
  const dot = document.getElementById("status-dot");

  try {
    const data = await apiRequest("/api/health");

    if (data.status !== "healthy") {
      throw new Error("Server is unhealthy");
    }

    setText("server-status", "Server Online");

    dot.className = "status-dot online";
  } catch (error) {
    setText("server-status", "Server Offline");

    dot.className = "status-dot offline";

    throw error;
  }
}

// Retrieve trace statistics
async function loadTraceStatistics() {
  const data = await apiRequest("/api/traces");

  const original = data.traces.find((trace) => trace.name === "original");

  const minimized = data.traces.find((trace) => trace.name === "minimized");

  const originalCount = original?.event_count;

  const minimizedCount = minimized?.event_count;

  let reduction = "--";

  if (originalCount > 0 && minimizedCount !== undefined) {
    reduction =
      (((originalCount - minimizedCount) / originalCount) * 100).toFixed(2) +
      "%";
  }

  setText("original-events", originalCount ?? "--");

  setText("minimized-events", minimizedCount ?? "--");

  setText("trace-reduction", reduction);

  setText("total-traces", data.total);
}

// Refresh dashboard
async function initializeDashboard() {
  overviewBusy = true;
  syncWorkflowControls();

  message.textContent = "Loading execution data...";

  try {
    await checkServerHealth();

    await loadTraceStatistics();

    message.textContent = "Dashboard synchronized successfully.";
  } catch (error) {
    [
      "original-events",
      "minimized-events",
      "trace-reduction",
      "total-traces",
    ].forEach((id) => setText(id, "--"));

    message.textContent = `Unable to load dashboard: ${error.message}`;
  } finally {
    overviewBusy = false;
    syncWorkflowControls();
  }
}

// Manual dashboard refresh
refreshButton.addEventListener("click", initializeDashboard);




// ==========================================
// EXECUTION TIMELINE
// ==========================================

const traceSelector = document.getElementById(
    "trace-selector"
);

const replayButton = document.getElementById(
    "replay-button"
);

const timelineContainer = document.getElementById(
    "timeline-events"
);

const bugDetails = document.getElementById(
    "bug-details"
);

let traceLoaded = false;


// Safely create event text elements
function createEventText(className, value) {

    const element = document.createElement("span");

    element.className = className;

    element.textContent = value;

    return element;
}


// Display recorded execution events
function renderTimeline(events) {

    timelineContainer.replaceChildren();

    events.forEach(event => {

        const item = document.createElement("details");

        item.className = "timeline-event";

        if (event.operation === "CACHE_WRITE" ||
            event.operation === "DB_UPDATE") {

            item.classList.add("write-event");
        }

        const summary = document.createElement("summary");

        summary.append(

            createEventText(
                "event-sequence",
                `#${event.sequence ?? "--"}`
            ),

            createEventText(
                "event-request",
                event.request_id ?? "--"
            ),

            createEventText(
                "event-operation",
                event.operation
            ),

            createEventText(
                "event-product",
                `Product ${event.product_id ?? "--"}`
            )
        );

        const payload = document.createElement("pre");

        payload.className = "event-payload";

        payload.textContent = JSON.stringify(
            event.payload ?? {},
            null,
            4
        );

        item.append(summary, payload);

        timelineContainer.appendChild(item);
    });
}


// Retrieve selected execution trace
async function loadExecutionTrace() {

    const traceName = traceSelector.value;

    traceLoaded = false;

    timelineBusy = true;
    syncWorkflowControls();

    bugDetails.hidden = true;

    timelineContainer.replaceChildren();

    setText(
        "timeline-status",
        "Loading execution trace..."
    );

    setText(
        "bug-status",
        "Replay the selected trace to detect violations."
    );

    try {

        const data = await apiRequest(
            `/api/traces/${traceName}`
        );

        const events = data.trace.events;

        renderTimeline(events);

        traceLoaded = true;

        setText(
            "timeline-status",
            `${events.length} execution events loaded. ` +
            "Click an event to inspect its payload."
        );

    } catch (error) {

        setText(
            "timeline-status",
            `Unable to load trace: ${error.message}`
        );

    } finally {

        timelineBusy = false;
        syncWorkflowControls();
    }
}


// ==========================================
// CONSISTENCY BUG REPORT
// ==========================================

function formatPrice(value) {

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        minimumFractionDigits: 2
    }).format(Number(value));
}


// Display actual replay results
function renderBugReport(result) {

    const report = result.bug_report;

    if (!report) {

        bugDetails.hidden = true;

        setText(
            "bug-status",
            result.status === "NO_BUG"
                ? "No consistency violation detected."
                : `Replay result: ${result.status}`
        );

        return;
    }

    setText(
        "bug-status",
        `${result.status} | ` +
        `${result.events_processed} events processed | ` +
        `${result.violation_count} violation(s)`
    );

    setText(
        "bug-product",
        `Product #${report.product_id} — ` +
        report.product_name
    );

    setText("bug-type", report.bug_type);

    setText("bug-message", report.message);

    setText(
        "observed-price",
        formatPrice(report.observed.price)
    );

    setText(
        "expected-price",
        formatPrice(report.expected.price)
    );

    setText(
        "observed-version",
        `Version ${report.observed.version}`
    );

    setText(
        "expected-version",
        `Version ${report.expected.version}`
    );

    setText(
        "price-difference",
        formatPrice(report.price_difference)
    );

    setText(
        "version-lag",
        report.version_lag
    );

    setText(
        "consistency-rule",
        report.consistency_rule
    );

    bugDetails.hidden = false;
}


// Execute deterministic replay
async function replaySelectedTrace() {

    if (!traceLoaded) {
        return;
    }

    timelineBusy = true;
    syncWorkflowControls();

    replayButton.textContent = "Replaying...";

    bugDetails.hidden = true;

    setText(
        "bug-status",
        "Executing deterministic replay..."
    );

    try {

        const data = await apiRequest(
            `/api/replay/${traceSelector.value}`,
            "POST"
        );

        renderBugReport(data.result);

        document.getElementById("bug-report")
            .scrollIntoView({
                behavior: "smooth"
            });

    } catch (error) {

        setText(
            "bug-status",
            `Replay failed: ${error.message}`
        );

    } finally {

        timelineBusy = false;
        syncWorkflowControls();

        replayButton.textContent = "Replay Failure";
    }
}


// ==========================================
// EVENT LISTENERS
// ==========================================

traceSelector.addEventListener(
    "change",
    loadExecutionTrace
);

replayButton.addEventListener(
    "click",
    replaySelectedTrace
);


// Sidebar navigation
document.querySelectorAll(".nav-item")
    .forEach(item => {

        item.addEventListener("click", () => {

            document.querySelectorAll(".nav-item")
                .forEach(link => {

                    link.classList.remove("active");
                });

            item.classList.add("active");
        });
    });





// ==========================================
// TRACE MINIMIZATION AND COMPARISON
// ==========================================
const minimizeButton = document.getElementById("minimize-button");
const minimizationReport = document.getElementById("minimization-report");
let overviewBusy = false;
let timelineBusy = false;
let comparisonBusy = false;
let minimizationBusy = false;

// Prevent conflicting artifact actions during minimization.
function syncWorkflowControls() {

    refreshButton.disabled =
        overviewBusy ||
        minimizationBusy ||
        labBusy;

    traceSelector.disabled =
        timelineBusy ||
        minimizationBusy ||
        labBusy;

    replayButton.disabled =
        timelineBusy ||
        minimizationBusy ||
        labBusy ||
        !traceLoaded;

    minimizeButton.disabled =
        overviewBusy ||
        timelineBusy ||
        comparisonBusy ||
        minimizationBusy ||
        labBusy;

    syncLabControls();
}

function renderComparisonEvents(id, events, retainedSequences) {
    const list = document.getElementById(id);
    list.replaceChildren();

    for (const event of events) {
        const row = document.createElement("li");
        row.className = "comparison-event";
        if (retainedSequences === null) {
            row.classList.add("unclassified");
        } else if (!retainedSequences.has(event.sequence)) {
            row.classList.add("removed");
        }
        row.append(
            createEventText("event-sequence", `#${event.sequence}`),
            createEventText("event-request", event.request_id ?? "--"),
            createEventText("event-operation", event.operation)
        );
        if (row.classList.contains("removed")) {
            row.setAttribute("aria-label", `Removed event ${event.sequence}: ${event.operation}`);
        }
        list.appendChild(row);
    }
}

function clearTraceComparison() {
    document.getElementById("comparison-original").replaceChildren();
    document.getElementById("comparison-minimized").replaceChildren();
    setText("comparison-original-count", "--");
    setText("comparison-minimized-count", "--");
}

async function loadTraceComparison() {
    comparisonBusy = true;
    syncWorkflowControls();
    clearTraceComparison();
    setText("comparison-status", "Loading trace comparison...");

    try {
        const listing = await apiRequest("/api/traces");
        const names = new Set(listing.traces.map(trace => trace.name));
        if (!names.has("original")) {
            throw new Error("Original trace is unavailable.");
        }
        const original = (await apiRequest("/api/traces/original")).trace.events;
        setText("comparison-original-count", `${original.length} events`);

        if (!names.has("minimized")) {
            renderComparisonEvents("comparison-original", original, null);
            setText("comparison-status", "No minimized trace yet. Run delta debugging to create one.");
            return;
        }

        const minimized = (await apiRequest("/api/traces/minimized")).trace.events;
        const retainedSequences = new Set(minimized.map(event => event.sequence));
        renderComparisonEvents("comparison-original", original, retainedSequences);
        renderComparisonEvents("comparison-minimized", minimized, retainedSequences);
        setText("comparison-minimized-count", `${minimized.length} events`);
        const removed = original.filter(event => !retainedSequences.has(event.sequence)).length;
        setText("comparison-status", `${removed} original event(s) absent from the saved minimized trace. Sequence IDs are preserved.`);
    } catch (error) {
        clearTraceComparison();
        setText("comparison-status", `Unable to compare traces: ${error.message}`);
    } finally {
        comparisonBusy = false;
        syncWorkflowControls();
    }
}

function renderMinimizationReport(report) {
    setText("removed-count", report.removed_count);
    setText("minimize-reduction", `${Number(report.reduction_percent).toFixed(2)}%`);
    setText("minimize-attempts", report.attempts);
    setText("minimize-time", `${Number(report.execution_time_ms).toFixed(3)} ms`);
    setText("failure-preserved", report.failure_preserved ? "Yes" : "No");
    setText("one-minimal", report.one_minimal ? "Yes" : "No");
    setText("minimize-outcome", report.final_outcome);
    minimizationReport.hidden = false;
}

async function minimizeExecutionTrace() {
  if (
    minimizationBusy ||
    timelineBusy ||
    overviewBusy ||
    comparisonBusy ||
    labBusy
  ) {
    return;
  }

  minimizationBusy = true;

  invalidateRegressionLab(
    "Trace minimization started. Regenerate the test before running regressions.",
  );

  syncWorkflowControls();
  minimizeButton.textContent = "Minimizing...";
  minimizationReport.hidden = true;
  bugDetails.hidden = true;
  setText("bug-status", "Replay the selected trace to detect violations.");
  setText(
    "minimize-status",
    "Running delta debugging and verifying failure preservation...",
  );

  try {
    const data = await apiRequest("/api/minimize", "POST");
    const report = data.report;
    renderMinimizationReport(report);
    setText(
      "minimize-status",
      report.failure_preserved
        ? `Minimization successful: ${report.original_count} → ${report.minimized_count} events. Original failure preserved.`
        : "Minimization finished, but failure preservation was not confirmed.",
    );
    traceSelector.value = "minimized";
    await Promise.all([
      initializeDashboard(),
      loadTraceComparison(),
      loadExecutionTrace(),
    ]);
  } catch (error) {
    setText("minimize-status", `Minimization failed: ${error.message}`);
  } finally {
    minimizationBusy = false;
    minimizeButton.textContent = "Run Delta Debugging";
    syncWorkflowControls();
  }
}

minimizeButton.addEventListener("click", minimizeExecutionTrace);
// Refresh all read-only overview information on demand.
refreshButton.addEventListener("click", loadTraceComparison);
// ==========================================
// REGRESSION LAB
// ==========================================

const generateButton = document.getElementById(
    "generate-button"
);

const runBothButton = document.getElementById(
    "run-both"
);

const runBuggyButton = document.getElementById(
    "run-buggy"
);

const runFixedButton = document.getElementById(
    "run-fixed"
);

const copyTestButton = document.getElementById(
    "copy-test"
);

const downloadTestButton = document.getElementById(
    "download-test"
);


let labBusy = false;

let generatedSource = null;

let generatedFilename = "test_stale_read_regression.py";

const regressionResults = {
    buggy: null,
    fixed: null
};


// ==========================================
// CONTROL MANAGEMENT
// ==========================================

function syncLabControls() {

    const blocked =
        overviewBusy ||
        timelineBusy ||
        comparisonBusy ||
        minimizationBusy ||
        labBusy;

    generateButton.disabled = blocked;

    runBothButton.disabled =
        blocked || generatedSource === null;

    runBuggyButton.disabled =
        blocked || generatedSource === null;

    runFixedButton.disabled =
        blocked || generatedSource === null;

    copyTestButton.disabled =
        blocked || generatedSource === null;

    downloadTestButton.disabled =
        blocked || generatedSource === null;
}


// Reset previous regression result
function resetRegressionResult(mode) {

    regressionResults[mode] = null;

    document.getElementById(`${mode}-result`)
        .classList.remove("passed", "failed");

    setText(`${mode}-outcome`, "Not run");

    setText(`${mode}-meta`, "--");

    setText(`${mode}-message`, "");

    setText(`${mode}-output`, "No execution yet.");

    setText(`${mode}-hash`, "--");
}


// ==========================================
// SHA-256 INTEGRITY VERIFICATION
// ==========================================

function updateIntegrity() {

    const { buggy, fixed } = regressionResults;

    const status = document.getElementById(
        "hash-status"
    );

    status.className = "";

    if (!buggy || !fixed) {

        status.textContent =
            "Run both services to compare SHA-256 hashes.";

        return;
    }

    const same = Boolean(
        buggy.test_sha256 &&
        buggy.test_sha256 === fixed.test_sha256
    );

    const verified =
        same &&
        buggy.test_outcome === "FAILED" &&
        fixed.test_outcome === "PASSED" &&
        buggy.matches_expected === true &&
        fixed.matches_expected === true;

    status.className = verified
        ? "success-text"
        : "danger-text";

    if (verified) {

        status.textContent =
            "Verified: identical SHA-256 hashes. " +
            "Buggy service failed as expected; " +
            "corrected service passed.";

    } else if (same) {

        status.textContent =
            "Hashes match, but the expected " +
            "failure/pass comparison was not verified.";

    } else {

        status.textContent =
            "SHA-256 mismatch: these executions " +
            "did not use identical test source.";
    }
}


// Clear obsolete generated code and results
function invalidateRegressionLab(
    text = "Generate a test to begin."
) {

    generatedSource = null;

    document.getElementById(
        "source-panel"
    ).hidden = true;

    setText("generated-source", "");

    setText("export-status", "");

    resetRegressionResult("buggy");

    resetRegressionResult("fixed");

    updateIntegrity();

    setText("lab-status", text);

    syncWorkflowControls();
}


// ==========================================
// GENERATE REGRESSION TEST
// ==========================================

async function generateRegressionTest() {

    if (generateButton.disabled) {
        return;
    }

    labBusy = true;

    invalidateRegressionLab(
        "Generating regression test from minimized trace..."
    );

    generateButton.textContent = "Generating...";

    try {

        // Generate test through Flask
        const generation = await apiRequest(
            "/api/generate-test",
            "POST"
        );

        // Retrieve generated source
        const source = await apiRequest(
            "/api/generated-test"
        );

        if (
            generation.report?.status !== "GENERATED" ||
            typeof source.source_code !== "string" ||
            !source.source_code.length
        ) {

            throw new Error(
                "No valid generated source returned."
            );
        }

        generatedSource = source.source_code;

        generatedFilename =
            source.filename ||
            "test_stale_read_regression.py";

        setText(
            "source-filename",
            generatedFilename
        );

        setText(
            "source-meta",
            `${source.lines} lines · ` +
            `${generation.report.source_events} source events · ` +
            `${generation.report.bug_type}`
        );

        setText(
            "generated-source",
            generatedSource
        );

        document.getElementById(
            "source-panel"
        ).hidden = false;

        setText(
            "lab-status",
            "Regression test generated successfully. " +
            "Choose an implementation to execute."
        );

    } catch (error) {

        invalidateRegressionLab(
            `Generation failed: ${error.message}`
        );

    } finally {

        labBusy = false;

        generateButton.textContent =
            "Generate Regression Test";

        syncWorkflowControls();
    }
}


// ==========================================
// DISPLAY REGRESSION RESULTS
// ==========================================

function renderRegressionResult(mode, result) {

    regressionResults[mode] = result;

    const card = document.getElementById(
        `${mode}-result`
    );

    card.classList.remove("passed", "failed");

    if (result.test_outcome === "PASSED") {

        card.classList.add("passed");
    }

    if (result.test_outcome === "FAILED") {

        card.classList.add("failed");
    }

    setText(
        `${mode}-outcome`,
        result.test_outcome
    );

    const executionTime = Number(
        result.execution_time_ms
    ).toFixed(3);

    const outcomeMessage = result.matches_expected
        ? "Expected outcome matched"
        : "Unexpected outcome";

    setText(
        `${mode}-meta`,
        `Exit code ${result.exit_code} · ` +
        `${executionTime} ms · ` +
        outcomeMessage
    );

    setText(
        `${mode}-message`,
        result.message
    );

    setText(
        `${mode}-output`,
        result.output ||
        "No execution output returned."
    );

    setText(
        `${mode}-hash`,
        result.test_sha256 || "--"
    );

    updateIntegrity();
}


// ==========================================
// EXECUTE REGRESSION TEST
// ==========================================

async function executeRegression(mode) {

    resetRegressionResult(mode);

    updateIntegrity();

    setText(
        `${mode}-outcome`,
        "Running..."
    );

    try {

        const data = await apiRequest(
            `/api/run-regression/${mode}`,
            "POST"
        );

        const result = data.result;

        if (
            !result ||
            result.mode !== mode ||
            !["PASSED", "FAILED"].includes(
                result.test_outcome
            )
        ) {

            throw new Error(
                "Invalid execution response."
            );
        }

        renderRegressionResult(mode, result);

        return true;

    } catch (error) {

        setText(
            `${mode}-outcome`,
            "ERROR"
        );

        setText(
            `${mode}-message`,
            error.message
        );

        setText(
            `${mode}-output`,
            "Execution could not be verified."
        );

        updateIntegrity();

        return false;
    }
}


// Run one or both implementations
async function runRegressionModes(modes) {

    if (
        labBusy ||
        minimizationBusy ||
        timelineBusy ||
        overviewBusy ||
        comparisonBusy ||
        generatedSource === null
    ) {

        return;
    }

    labBusy = true;

    modes.forEach(resetRegressionResult);

    updateIntegrity();

    syncWorkflowControls();

    setText(
        "lab-status",
        "Executing regression test in an isolated Pytest subprocess..."
    );

    let success = true;

    try {

        for (const mode of modes) {

            setText(
                "lab-status",
                `Executing against ${mode} service...`
            );

            const completed = await executeRegression(
                mode
            );

            success = success && completed;
        }

        setText(
            "lab-status",
            success
                ? "Execution complete. Inspect the outcomes and SHA-256 verification below."
                : "Execution completed with an error. Inspect the service result and retry if needed."
        );

    } finally {

        labBusy = false;

        syncWorkflowControls();
    }
}


// ==========================================
// EVENT LISTENERS
// ==========================================

generateButton.addEventListener(
    "click",
    generateRegressionTest
);


runBothButton.addEventListener(
    "click",
    () => runRegressionModes(
        ["buggy", "fixed"]
    )
);


runBuggyButton.addEventListener(
    "click",
    () => runRegressionModes(
        ["buggy"]
    )
);


runFixedButton.addEventListener(
    "click",
    () => runRegressionModes(
        ["fixed"]
    )
);


// ==========================================
// COPY GENERATED SOURCE CODE
// ==========================================

copyTestButton.addEventListener(
    "click",
    async () => {

        if (generatedSource === null) {

            return;
        }

        try {

            await navigator.clipboard.writeText(
                generatedSource
            );

            setText(
                "export-status",
                "Python source copied."
            );

        } catch (error) {

            setText(
                "export-status",
                "Clipboard unavailable. Select the source manually or download it."
            );
        }
    }
);


// ==========================================
// DOWNLOAD GENERATED PYTHON FILE
// ==========================================

downloadTestButton.addEventListener(
    "click",
    () => {

        if (generatedSource === null) {

            return;
        }

        const blob = new Blob(
            [generatedSource],
            {
                type: "text/x-python;charset=utf-8"
            }
        );

        const url = URL.createObjectURL(blob);

        const anchor = document.createElement("a");

        anchor.href = url;

        anchor.download = generatedFilename;

        document.body.appendChild(anchor);

        anchor.click();

        anchor.remove();

        setTimeout(
            () => URL.revokeObjectURL(url),
            1000
        );

        setText(
            "export-status",
            "Python source download requested."
        );
    }
);


// ==========================================
// INITIALIZE DASHBOARD
// ==========================================

initializeDashboard();

loadExecutionTrace();

loadTraceComparison();
