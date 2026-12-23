import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.colors import qualitative
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

st.set_page_config(page_title="CPU Scheduling Simulator", page_icon="⚙️", layout="wide")


def make_pdf_report(result_df, summary, timeline, algorithm):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=28, leftMargin=28, topMargin=28, bottomMargin=28)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("CPU Scheduling Simulation Report", styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"Algorithm: {algorithm}", styles["Heading2"]),
        Paragraph(
            f"Average Waiting Time: {summary['Average Waiting Time']:.2f} | "
            f"Average Turnaround Time: {summary['Average Turnaround Time']:.2f} | "
            f"Average Response Time: {summary['Average Response Time']:.2f}",
            styles["BodyText"]
        ),
        Paragraph(
            f"CPU Utilization: {summary['CPU Utilization (%)']:.1f}% | "
            f"Throughput: {summary['Throughput']:.3f} | "
            f"Context Switches: {summary['Context Switches']} | "
            f"Makespan: {summary['Makespan']}",
            styles["BodyText"]
        ),
        Spacer(1, 12),
        Paragraph("Process Results", styles["Heading2"]),
    ]
    table_data = [list(result_df.columns)] + result_df.astype(str).values.tolist()
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f6")]),
    ]))
    story.extend([table, Spacer(1, 12), Paragraph("Gantt Timeline Segments", styles["Heading2"])])
    timeline_df = pd.DataFrame(timeline)
    timeline_data = [list(timeline_df.columns)] + timeline_df.astype(str).values.tolist()
    timeline_table = Table(timeline_data, repeatRows=1)
    timeline_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(timeline_table)
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


st.markdown("""
<style>
    .stApp {background: #101522;}
    [data-testid="stMetric"] {
        background: #1b2435;
        border: 1px solid #2d3a50;
        padding: 14px;
        border-radius: 12px;
    }
    div[data-testid="stDataFrame"] {border: 1px solid #2d3a50; border-radius: 10px;}
    .hero {
        padding: 22px 24px;
        border-radius: 16px;
        background: linear-gradient(120deg, #1d3557, #253b53);
        border: 1px solid #3c5878;
        margin-bottom: 18px;
    }
    .hero h1 {margin: 0; color: white;}
    .hero p {color: #d7e5f5; margin: 8px 0 0 0;}
</style>
""", unsafe_allow_html=True)

ALGORITHMS = [
    "FCFS",
    "SJF (Non-preemptive)",
    "SRTF (Preemptive SJF)",
    "Round Robin",
    "Priority (Non-preemptive)",
]

def add_segment(timeline, pid, start, end):
    if end <= start:
        return
    if timeline and timeline[-1]["Process"] == pid and timeline[-1]["End"] == start:
        timeline[-1]["End"] = end
    else:
        timeline.append({"Process": pid, "Start": start, "End": end})

def validate_processes(df):
    required = ["Process", "Arrival Time", "Burst Time", "Priority"]
    if any(col not in df.columns for col in required):
        raise ValueError("The table must contain Process, Arrival Time, Burst Time, and Priority.")
    data = []
    names = set()
    for i, row in df.reset_index(drop=True).iterrows():
        pid = str(row["Process"]).strip()
        if not pid:
            raise ValueError(f"Row {i + 1}: Process ID cannot be empty.")
        if pid in names:
            raise ValueError(f"Duplicate Process ID: {pid}")
        names.add(pid)
        try:
            arrival = int(row["Arrival Time"])
            burst = int(row["Burst Time"])
            priority = int(row["Priority"])
        except (TypeError, ValueError):
            raise ValueError(f"Row {i + 1}: Arrival, Burst, and Priority must be integers.")
        if arrival < 0:
            raise ValueError(f"{pid}: Arrival Time cannot be negative.")
        if burst <= 0:
            raise ValueError(f"{pid}: Burst Time must be greater than zero.")
        data.append({
            "pid": pid,
            "arrival": arrival,
            "burst": burst,
            "priority": priority,
            "index": i,
        })
    if not data:
        raise ValueError("Add at least one process.")
    return data

def build_result(processes, timeline, first_start, completion, algorithm):
    rows = []
    for p in processes:
        pid = p["pid"]
        ct = completion[pid]
        tat = ct - p["arrival"]
        wt = tat - p["burst"]
        rt = first_start[pid] - p["arrival"]
        rows.append({
            "Process": pid,
            "Arrival Time": p["arrival"],
            "Burst Time": p["burst"],
            "Priority": p["priority"],
            "Completion Time": ct,
            "Turnaround Time": tat,
            "Waiting Time": wt,
            "Response Time": rt,
        })
    result_df = pd.DataFrame(rows)
    makespan = max((seg["End"] for seg in timeline), default=0)
    busy = sum(p["burst"] for p in processes)
    switches = 0
    last_process = None
    for seg in timeline:
        pid = seg["Process"]
        if pid != "IDLE":
            if last_process is not None and pid != last_process:
                switches += 1
            last_process = pid
    summary = {
        "Algorithm": algorithm,
        "Average Waiting Time": result_df["Waiting Time"].mean(),
        "Average Turnaround Time": result_df["Turnaround Time"].mean(),
        "Average Response Time": result_df["Response Time"].mean(),
        "CPU Utilization (%)": (busy / makespan * 100) if makespan else 0,
        "Throughput": (len(processes) / makespan) if makespan else 0,
        "Context Switches": switches,
        "Makespan": makespan,
    }
    return result_df, summary

def fcfs(processes):
    ordered = sorted(processes, key=lambda p: (p["arrival"], p["index"]))
    time = 0
    timeline, first_start, completion = [], {}, {}
    for p in ordered:
        if time < p["arrival"]:
            add_segment(timeline, "IDLE", time, p["arrival"])
            time = p["arrival"]
        first_start[p["pid"]] = time
        start = time
        time += p["burst"]
        add_segment(timeline, p["pid"], start, time)
        completion[p["pid"]] = time
    return build_result(processes, timeline, first_start, completion, "FCFS")

def non_preemptive_choice(processes, mode):
    remaining = {p["pid"]: p["burst"] for p in processes}
    pending = {p["pid"] for p in processes}
    time = 0
    timeline, first_start, completion = [], {}, {}
    while pending:
        ready = [p for p in processes if p["pid"] in pending and p["arrival"] <= time]
        if not ready:
            next_arrival = min(p["arrival"] for p in processes if p["pid"] in pending)
            add_segment(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue
        if mode == "sjf":
            chosen = min(ready, key=lambda p: (p["burst"], p["arrival"], p["index"]))
            label = "SJF (Non-preemptive)"
        else:
            chosen = min(ready, key=lambda p: (p["priority"], p["arrival"], p["index"]))
            label = "Priority (Non-preemptive)"
        pid = chosen["pid"]
        first_start[pid] = time
        start = time
        time += chosen["burst"]
        add_segment(timeline, pid, start, time)
        completion[pid] = time
        pending.remove(pid)
    return build_result(processes, timeline, first_start, completion, label)

def srtf(processes):
    remaining = {p["pid"]: p["burst"] for p in processes}
    time = 0
    timeline, first_start, completion = [], {}, {}
    while len(completion) < len(processes):
        ready = [p for p in processes if p["arrival"] <= time and remaining[p["pid"]] > 0]
        if not ready:
            next_arrival = min(p["arrival"] for p in processes if remaining[p["pid"]] > 0)
            add_segment(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue
        chosen = min(ready, key=lambda p: (remaining[p["pid"]], p["arrival"], p["index"]))
        pid = chosen["pid"]
        if pid not in first_start:
            first_start[pid] = time
        add_segment(timeline, pid, time, time + 1)
        remaining[pid] -= 1
        time += 1
        if remaining[pid] == 0:
            completion[pid] = time
    return build_result(processes, timeline, first_start, completion, "SRTF (Preemptive SJF)")

def round_robin(processes, quantum):
    if quantum <= 0:
        raise ValueError("Time Quantum must be greater than zero.")
    ordered = sorted(processes, key=lambda p: (p["arrival"], p["index"]))
    remaining = {p["pid"]: p["burst"] for p in processes}
    time = 0
    next_process = 0
    ready = []
    timeline, first_start, completion = [], {}, {}

    while len(completion) < len(processes):
        while next_process < len(ordered) and ordered[next_process]["arrival"] <= time:
            ready.append(ordered[next_process])
            next_process += 1

        if not ready:
            next_arrival = ordered[next_process]["arrival"]
            add_segment(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue

        current = ready.pop(0)
        pid = current["pid"]
        if pid not in first_start:
            first_start[pid] = time

        run_for = min(quantum, remaining[pid])
        for _ in range(run_for):
            add_segment(timeline, pid, time, time + 1)
            time += 1
            remaining[pid] -= 1
            while next_process < len(ordered) and ordered[next_process]["arrival"] <= time:
                ready.append(ordered[next_process])
                next_process += 1

        if remaining[pid] == 0:
            completion[pid] = time
        else:
            ready.append(current)

    return build_result(processes, timeline, first_start, completion, "Round Robin")

def run_algorithm(processes, algorithm, quantum):
    if algorithm == "FCFS":
        return fcfs(processes)
    if algorithm == "SJF (Non-preemptive)":
        return non_preemptive_choice(processes, "sjf")
    if algorithm == "SRTF (Preemptive SJF)":
        return srtf(processes)
    if algorithm == "Round Robin":
        return round_robin(processes, quantum)
    if algorithm == "Priority (Non-preemptive)":
        return non_preemptive_choice(processes, "priority")
    raise ValueError("Unknown algorithm.")

def draw_gantt(timeline):
    palette = qualitative.Plotly
    pids = list(dict.fromkeys(seg["Process"] for seg in timeline))
    colors = {"IDLE": "#687386"}
    for i, pid in enumerate(p for p in pids if p != "IDLE"):
        colors[pid] = palette[i % len(palette)]

    fig = go.Figure()
    for seg in timeline:
        duration = seg["End"] - seg["Start"]
        fig.add_trace(go.Bar(
            x=[duration],
            base=[seg["Start"]],
            y=["CPU"],
            orientation="h",
            width=0.55,
            marker=dict(color=colors[seg["Process"]], line=dict(color="#101522", width=2)),
            name=seg["Process"],
            text=[seg["Process"]],
            textposition="inside",
            insidetextanchor="middle",
            hovertemplate=(
                f"<b>{seg['Process']}</b><br>"
                f"Start: {seg['Start']}<br>End: {seg['End']}<br>"
                f"Duration: {duration}<extra></extra>"
            ),
            showlegend=False,
        ))
    fig.update_layout(
        barmode="overlay",
        height=180,
        margin=dict(l=20, r=20, t=15, b=35),
        paper_bgcolor="#101522",
        plot_bgcolor="#101522",
        font=dict(color="#e8edf5"),
        xaxis=dict(title="Time", rangemode="tozero", showgrid=True, gridcolor="#2d3a50"),
        yaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
    )
    return fig

st.markdown("""
<div class="hero">
  <h1>⚙️ CPU Scheduling Simulator</h1>
  <p>Explore CPU scheduling algorithms, visualize process execution, and compare performance.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Project Menu")
    page = st.radio("Navigate", ["Simulator", "Step-by-Step & Export", "Starvation & Aging", "Algorithm Guide", "About"])
    st.divider()
    st.caption("Operating Systems Project")

if page == "About":
    st.title("About the Project")
    st.write(
        "This application simulates how an operating system selects processes "
        "for CPU execution. It calculates scheduling metrics and visualizes the "
        "execution order using a Gantt chart."
    )
    st.write("Implemented algorithms: FCFS, SJF, SRTF, Round Robin, and Non-preemptive Priority.")
    st.info("All times are entered as integer time units. A smaller Priority number means higher priority.")


elif page == "Step-by-Step & Export":
    st.title("Step-by-Step Simulation & Export")
    if "last_result" not in st.session_state:
        st.info("Run a simulation first from the Simulator page. Its timeline and results will appear here.")
    else:
        result_df, summary, timeline, selected_alg = st.session_state["last_result"]
        st.subheader(f"Execution walkthrough — {selected_alg}")
        st.caption("Move the slider to inspect each CPU time segment in execution order.")
        step_options = list(range(len(timeline)))
        selected_step = st.slider("Execution step", min_value=1, max_value=len(step_options), value=1) - 1
        segment = timeline[selected_step]
        duration = segment["End"] - segment["Start"]
        if segment["Process"] == "IDLE":
            st.warning(f"Step {selected_step + 1}: CPU is IDLE from time {segment['Start']} to {segment['End']}. No process has arrived yet.")
        else:
            st.success(
                f"Step {selected_step + 1}: {segment['Process']} uses the CPU "
                f"from time {segment['Start']} to {segment['End']} ({duration} time units)."
            )
        st.progress((selected_step + 1) / len(timeline))
        st.dataframe(pd.DataFrame(timeline).assign(
            Status=lambda frame: ["← Current step" if i == selected_step else "" for i in range(len(frame))]
        ), use_container_width=True, hide_index=True)
        st.subheader("Export your results")
        csv_col, pdf_col = st.columns(2)
        with csv_col:
            csv_bytes = result_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "⬇ Download Process Results (CSV)",
                data=csv_bytes,
                file_name=f"{selected_alg.lower().replace(' ', '_').replace('(', '').replace(')', '')}_results.csv",
                mime="text/csv",
                use_container_width=True,
            )
            timeline_csv = pd.DataFrame(timeline).to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "⬇ Download Gantt Timeline (CSV)",
                data=timeline_csv,
                file_name="gantt_timeline.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with pdf_col:
            pdf_bytes = make_pdf_report(result_df, summary, timeline, selected_alg)
            st.download_button(
                "⬇ Download Full Report (PDF)",
                data=pdf_bytes,
                file_name="cpu_scheduling_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

elif page == "Starvation & Aging":
    st.title("Starvation & Aging Demonstration")
    st.write(
        "Starvation happens when a process waits for a very long time because other "
        "processes keep getting selected first. Aging gradually improves the priority "
        "of a waiting process so it eventually gets CPU time."
    )
    st.subheader("Try the Aging rule")
    base_priority = st.number_input("Waiting process initial priority (smaller = higher)", min_value=1, max_value=20, value=8, step=1)
    waiting_time = st.slider("How long has it waited?", min_value=0, max_value=20, value=9)
    aging_interval = st.slider("Improve priority every (time units)", min_value=1, max_value=10, value=3)
    improved_priority = max(1, base_priority - (waiting_time // aging_interval))
    st.metric("Priority after Aging", improved_priority)
    st.caption(
        f"Rule used in this demo: every {aging_interval} waiting time units, "
        f"the priority number decreases by 1, until it reaches 1."
    )
    demo_rows = []
    for waited in range(0, 21):
        demo_rows.append({
            "Waiting Time": waited,
            "Priority without Aging": base_priority,
            "Priority with Aging": max(1, base_priority - (waited // aging_interval)),
        })
    st.line_chart(pd.DataFrame(demo_rows).set_index("Waiting Time"))
    st.info(
        "Without Aging, the waiting process keeps the same priority and may be postponed "
        "again and again. With Aging, its priority improves as it waits, reducing the risk of starvation."
    )

elif page == "Algorithm Guide":
    st.title("Algorithm Guide")
    guides = {
        "FCFS": "First Come, First Served: the process that arrives first gets the CPU first. It is non-preemptive.",
        "SJF": "Shortest Job First: among the arrived processes, the one with the smallest Burst Time runs first. It is non-preemptive.",
        "SRTF": "Shortest Remaining Time First: the process with the smallest remaining CPU time runs. A newly arrived shorter process can preempt the current one.",
        "Round Robin": "Each ready process gets the CPU for at most the Time Quantum. If it is not finished, it goes to the back of the ready queue.",
        "Priority": "The ready process with the smallest Priority number runs first. This implementation is non-preemptive.",
    }
    for title, description in guides.items():
        with st.expander(title):
            st.write(description)
    st.info("Tie-breaking: earlier Arrival Time, then the original row order. For Priority, a smaller number means higher priority.")

else:
    st.title("Process Manager")
    st.write("Edit the sample processes or add your own. Burst Time must be greater than zero.")

    sample = pd.DataFrame([
        {"Process": "P1", "Arrival Time": 0, "Burst Time": 5, "Priority": 2},
        {"Process": "P2", "Arrival Time": 1, "Burst Time": 3, "Priority": 1},
        {"Process": "P3", "Arrival Time": 2, "Burst Time": 2, "Priority": 3},
        {"Process": "P4", "Arrival Time": 4, "Burst Time": 4, "Priority": 2},
    ])

    edited = st.data_editor(
        sample,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Process": st.column_config.TextColumn("Process ID", required=True),
            "Arrival Time": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, required=True),
            "Burst Time": st.column_config.NumberColumn("Burst Time", min_value=1, step=1, required=True),
            "Priority": st.column_config.NumberColumn("Priority (smaller = higher)", step=1, required=True),
        },
    )

    col1, col2 = st.columns([2, 1])
    with col1:
        algorithm = st.selectbox("Choose Scheduling Algorithm", ALGORITHMS)
    with col2:
        quantum = st.number_input("Time Quantum (Round Robin)", min_value=1, value=2, step=1)

    run_col, compare_col = st.columns(2)
    run_clicked = run_col.button("▶ Run Simulation", type="primary", use_container_width=True)
    compare_clicked = compare_col.button("⇄ Compare All Algorithms", use_container_width=True)

    if run_clicked or compare_clicked:
        try:
            processes = validate_processes(edited)
            if run_clicked:
                result_df, summary = run_algorithm(processes, algorithm, int(quantum))
                timeline = None
                if algorithm == "FCFS":
                    _, _, timeline = None, None, None
                # Re-run the selected algorithm to obtain its timeline for visualization.
                if algorithm == "FCFS":
                    ordered = sorted(processes, key=lambda p: (p["arrival"], p["index"]))
                    time = 0
                    timeline = []
                    for p in ordered:
                        if time < p["arrival"]:
                            add_segment(timeline, "IDLE", time, p["arrival"])
                            time = p["arrival"]
                        add_segment(timeline, p["pid"], time, time + p["burst"])
                        time += p["burst"]
                elif algorithm in ("SJF (Non-preemptive)", "Priority (Non-preemptive)"):
                    mode = "sjf" if algorithm.startswith("SJF") else "priority"
                    pending = {p["pid"] for p in processes}
                    time = 0
                    timeline = []
                    while pending:
                        ready = [p for p in processes if p["pid"] in pending and p["arrival"] <= time]
                        if not ready:
                            nxt = min(p["arrival"] for p in processes if p["pid"] in pending)
                            add_segment(timeline, "IDLE", time, nxt)
                            time = nxt
                            continue
                        chosen = min(ready, key=(lambda p: (p["burst"], p["arrival"], p["index"])) if mode == "sjf" else (lambda p: (p["priority"], p["arrival"], p["index"])))
                        add_segment(timeline, chosen["pid"], time, time + chosen["burst"])
                        time += chosen["burst"]
                        pending.remove(chosen["pid"])
                elif algorithm == "SRTF (Preemptive SJF)":
                    remaining = {p["pid"]: p["burst"] for p in processes}
                    time = 0
                    timeline = []
                    while any(v > 0 for v in remaining.values()):
                        ready = [p for p in processes if p["arrival"] <= time and remaining[p["pid"]] > 0]
                        if not ready:
                            nxt = min(p["arrival"] for p in processes if remaining[p["pid"]] > 0)
                            add_segment(timeline, "IDLE", time, nxt)
                            time = nxt
                            continue
                        chosen = min(ready, key=lambda p: (remaining[p["pid"]], p["arrival"], p["index"]))
                        add_segment(timeline, chosen["pid"], time, time + 1)
                        remaining[chosen["pid"]] -= 1
                        time += 1
                else:
                    ordered = sorted(processes, key=lambda p: (p["arrival"], p["index"]))
                    remaining = {p["pid"]: p["burst"] for p in processes}
                    ready, next_process, time, timeline = [], 0, 0, []
                    while any(v > 0 for v in remaining.values()):
                        while next_process < len(ordered) and ordered[next_process]["arrival"] <= time:
                            ready.append(ordered[next_process])
                            next_process += 1
                        if not ready:
                            nxt = ordered[next_process]["arrival"]
                            add_segment(timeline, "IDLE", time, nxt)
                            time = nxt
                            continue
                        current = ready.pop(0)
                        pid = current["pid"]
                        for _ in range(min(int(quantum), remaining[pid])):
                            add_segment(timeline, pid, time, time + 1)
                            time += 1
                            remaining[pid] -= 1
                            while next_process < len(ordered) and ordered[next_process]["arrival"] <= time:
                                ready.append(ordered[next_process])
                                next_process += 1
                        if remaining[pid] > 0:
                            ready.append(current)

                st.session_state["last_result"] = (result_df, summary, timeline, algorithm)
            if compare_clicked:
                comparison = []
                for alg in ALGORITHMS:
                    _, summary = run_algorithm(processes, alg, int(quantum))
                    comparison.append(summary)
                st.session_state["comparison"] = pd.DataFrame(comparison)
        except Exception as exc:
            st.error(str(exc))

    if "last_result" in st.session_state:
        result_df, summary, timeline, selected_alg = st.session_state["last_result"]
        st.divider()
        st.subheader(f"Simulation Results — {selected_alg}")
        st.plotly_chart(draw_gantt(timeline), use_container_width=True)
        st.subheader("Performance Metrics")
        metric_cols = st.columns(4)
        metric_cols[0].metric("Avg Waiting Time", f"{summary['Average Waiting Time']:.2f}")
        metric_cols[1].metric("Avg Turnaround Time", f"{summary['Average Turnaround Time']:.2f}")
        metric_cols[2].metric("CPU Utilization", f"{summary['CPU Utilization (%)']:.1f}%")
        metric_cols[3].metric("Context Switches", summary["Context Switches"])
        st.subheader("Process Details")
        st.dataframe(result_df, use_container_width=True, hide_index=True)
        st.caption(
            f"Average Response Time: {summary['Average Response Time']:.2f} | "
            f"Throughput: {summary['Throughput']:.3f} processes/time unit | "
            f"Makespan: {summary['Makespan']}"
        )
        with st.expander("Execution order (segments)"):
            st.dataframe(pd.DataFrame(timeline), use_container_width=True, hide_index=True)

    if "comparison" in st.session_state:
        st.divider()
        st.subheader("Algorithm Comparison")
        comparison_df = st.session_state["comparison"]
        st.dataframe(comparison_df.round(2), use_container_width=True, hide_index=True)
        chart_df = comparison_df.set_index("Algorithm")[[
            "Average Waiting Time", "Average Turnaround Time", "Average Response Time"
        ]]
        st.bar_chart(chart_df)
        st.caption("The best algorithm depends on the workload and the metric being optimized.")
