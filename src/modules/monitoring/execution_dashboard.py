import json
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)


class ExecutionDashboard:
    def __init__(self, title: str = "Colab Training Dashboard"):
        """Initialize dashboard.

        Args:
            title: Dashboard title
        """
        self.title = title
        self.metrics: Dict = {}
        self.errors: Dict = {}
        self.phase_status: Dict = {}

    def update_metrics(self, metrics: Dict):
        """Update metrics display.

        Args:
            metrics: Metrics dictionary
        """
        self.metrics = metrics

    def update_errors(self, errors: Dict):
        """Update error display.

        Args:
            errors: Error report dictionary
        """
        self.errors = errors

    def update_phase_status(self, phase: int, status: str, details: Optional[Dict] = None):
        """Update phase status.

        Args:
            phase: Phase number
            status: Status string (running, complete, failed)
            details: Phase details
        """
        if details is None:
            details = {}
        # ensure an "updated" timestamp
        updated = details.get("updated", datetime.now().isoformat())
        entry = {
            "status": status,
            "details": details,
            "updated": updated,
        }
        self.phase_status[f"phase_{phase}"] = entry

    def generate_html(self) -> str:
        """Generate HTML dashboard.

        Returns:
            HTML string
        """
        loss_traj = self.metrics.get("loss_trajectory", {})

        initial_loss = loss_traj.get("initial_loss", 0)
        final_loss = loss_traj.get("final_loss", 0)
        improvement_pct = loss_traj.get("improvement_percent", 0)
        avg_batch_time = self.metrics.get("avg_batch_time", 0)

        # Format numeric values safely
        if isinstance(initial_loss, (int, float)):
            initial_loss_str = f"{initial_loss:.4f}"
        else:
            initial_loss_str = str(initial_loss)

        if isinstance(final_loss, (int, float)):
            final_loss_str = f"{final_loss:.4f}"
        else:
            final_loss_str = str(final_loss)

        try:
            improvement_display = f"{float(improvement_pct):.1f}%"
        except Exception:
            improvement_display = str(improvement_pct)

        try:
            avg_batch_time_display = f"{float(avg_batch_time):.2f}s"
        except Exception:
            avg_batch_time_display = str(avg_batch_time)

        # convergence / divergence
        convergence = self.metrics.get("convergence", {})
        converged = bool(convergence.get("converged"))
        improvement_rate = convergence.get("improvement_rate", 0)
        divergence_detected = bool(self.metrics.get("divergence_detected"))

        # Phase rows
        phase_rows = ""
        for phase_key, phase_data in sorted(self.phase_status.items()):
            status_class = f"status-{phase_data.get('status', '').lower()}"
            phase_name = phase_key.replace("_", " ").title()
            phase_status_text = str(phase_data.get("status", "")).upper()
            updated = phase_data.get("updated", "")
            phase_rows += (
                f"<tr>\n"
                f"  <td>{phase_name}</td>\n"
                f"  <td><span class=\"{status_class}\">{phase_status_text}</span></td>\n"
                f"  <td>{updated}</td>\n"
                f"</tr>\n"
            )

        # Build the HTML using placeholders to avoid accidental formatting of CSS braces
        template = """
<!DOCTYPE html>
<html>
<head>
    <title>%TITLE%</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
        .section {{ background: white; margin: 20px 0; padding: 20px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .metric {{ display: inline-block; margin: 10px 20px; }}
        .metric-label {{ color: #7f8c8d; font-size: 12px; }}
        .metric-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
        .status-running {{ color: #3498db; }}
        .status-complete {{ color: #27ae60; }}
        .status-failed {{ color: #e74c3c; }}
        .error-critical {{ background: #e74c3c; color: white; padding: 10px; margin: 5px 0; border-radius: 3px; }}
        .error-high {{ background: #e67e22; color: white; padding: 10px; margin: 5px 0; border-radius: 3px; }}
        .error-medium {{ background: #f39c12; color: white; padding: 10px; margin: 5px 0; border-radius: 3px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #ecf0f1; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>%TITLE%</h1>
            <p>Generated: %GENERATED%</p>
        </div>

        <div class="section">
            <h2>Training Metrics</h2>
            <div class="metric">
                <div class="metric-label">Total Iterations</div>
                <div class="metric-value">%NUM_ITER%</div>
                <div class="metric-label">Initial Loss</div>
                <div class="metric-value">%INITIAL_LOSS%</div>
                <div class="metric-label">Final Loss</div>
                <div class="metric-value">%FINAL_LOSS%</div>
                <div class="metric-label">Improvement</div>
                <div class="metric-value">%IMPROVEMENT%</div>
                <div class="metric-label">Avg Batch Time</div>
                <div class="metric-value">%AVG_BATCH_TIME%</div>
            </div>

            <h2>Convergence Status</h2>
            <table>
                <tr>
                    <th>Metric</th>
                    <th>Value</th>
                </tr>
                <tr>
                    <td>Converged</td>
                    <td class="status-%CONVERGED_CLASS%">%CONVERGED_TEXT%</td>
                </tr>
                <tr>
                    <td>Improvement Rate</td>
                    <td>%IMPROVEMENT_RATE%</td>
                </tr>
                <tr>
                    <td>Divergence Detected</td>
                    <td class="status-%DIVERGED_CLASS%">%DIVERGED_TEXT%</td>
                </tr>
            </table>

            <h2>Error Summary</h2>
            <p><strong>Total Errors:</strong> %TOTAL_ERRORS%</p>
            <p><strong>Critical Errors:</strong> <span class="error-critical">%CRITICAL_COUNT%</span></p>
            <p><strong>High Priority Errors:</strong> %HIGH_ERRORS%</p>

            <h2>Phase Status</h2>
            <table>
                <tr>
                    <th>Phase</th>
                    <th>Status</th>
                    <th>Updated</th>
                </tr>
%PHASE_ROWS%
            </table>

        </div>
    </div>
</body>
</html>
"""

        html = template.replace("%TITLE%", str(self.title))
        html = html.replace("%GENERATED%", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        html = html.replace("%NUM_ITER%", str(loss_traj.get("num_iterations", 0)))
        html = html.replace("%INITIAL_LOSS%", initial_loss_str)
        html = html.replace("%FINAL_LOSS%", final_loss_str)
        html = html.replace("%IMPROVEMENT%", improvement_display)
        html = html.replace("%AVG_BATCH_TIME%", avg_batch_time_display)

        html = html.replace("%CONVERGED_CLASS%", "complete" if converged else "running")
        html = html.replace("%CONVERGED_TEXT%", "Yes" if converged else "No")

        try:
            improvement_rate_str = f"{float(improvement_rate):.4f}"
        except Exception:
            improvement_rate_str = str(improvement_rate)
        html = html.replace("%IMPROVEMENT_RATE%", improvement_rate_str)

        html = html.replace("%DIVERGED_CLASS%", "failed" if divergence_detected else "complete")
        html = html.replace("%DIVERGED_TEXT%", "Yes" if divergence_detected else "No")

        html = html.replace("%TOTAL_ERRORS%", str(self.errors.get("total_errors", 0)))
        html = html.replace("%CRITICAL_COUNT%", str(self.errors.get("critical_count", 0)))
        html = html.replace("%HIGH_ERRORS%", str(self.errors.get("by_severity", {}).get("high", 0)))

        html = html.replace("%PHASE_ROWS%", phase_rows)

        return html

    def save_html(self, output_file: str):
        """Save dashboard as HTML file.

        Args:
            output_file: Output file path
        """
        try:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            html = self.generate_html()
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(html)
            logger.info(f"Dashboard saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save dashboard: {e}")

    def generate_json_status(self) -> Dict:
        """Generate JSON status report.

        Returns:
            Status dictionary
        """
        return {
            "timestamp": datetime.now().isoformat(),
            "title": self.title,
            "metrics": self.metrics,
            "errors": self.errors,
            "phase_status": self.phase_status,
        }

    def save_json_status(self, output_file: str):
        """Save status as JSON file.

        Args:
            output_file: Output file path
        """
        try:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            status = self.generate_json_status()
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(status, f, indent=2)
            logger.info(f"Status saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save status: {e}")
