import streamlit as st
from simulation import run_simulation
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

st.title("Lamport Mutual Exclusion Simulator")

# Sidebar
st.sidebar.header("Controls")
n = st.sidebar.slider("Number of Processes", 2, 10, 4)
run_btn = st.sidebar.button("▶ Run Simulation")

# Intro
st.info("""
### What is this?
This simulator demonstrates how multiple processes coordinate access to a **Critical Section (CS)**.

✔ Only ONE process can enter at a time  
✔ Uses logical clocks  
✔ No central coordinator
""")

if run_btn:
    log = run_simulation(n)

    # ================= DATA EXTRACTION =================
    data = []
    active = {}

    for entry in log:
        if "ENTER CS" in entry:
            t = int(entry.split(":")[0])
            pid = int(entry.split("P")[1].split()[0])
            active[pid] = t

        elif "EXIT CS" in entry:
            t = int(entry.split(":")[0])
            pid = int(entry.split("P")[1].split()[0])
            start = active.pop(pid, None)

            if start is not None:
                data.append({
                    "Process": f"P{pid}",
                    "Start": start,
                    "Duration": t - start
                })

    df = pd.DataFrame(data)

    # Tabs
    tab1, tab2 = st.tabs(["Dashboard", "Explanation"])

    # ================= DASHBOARD =================
    with tab1:
        col1, col2 = st.columns([2, 1])

        # -------- TIMELINE --------
        with col1:
            st.subheader("Execution Timeline")
            st.caption("Each color represents a process. Bars show time spent in Critical Section.")

            if not df.empty:
                fig = px.bar(
                    df,
                    x="Duration",
                    y="Process",
                    base="Start",
                    color="Process",
                    orientation="h"
                )

                fig.update_layout(
                    height=350,
                    xaxis_title="Time",
                    yaxis_title="Process"
                )

                st.plotly_chart(fig, use_container_width=True)

                st.success("✔ No overlapping bars = Mutual Exclusion satisfied")
            else:
                st.warning("No activity detected")

        # -------- RIGHT PANEL --------
        with col2:

            # SAFETY
            st.subheader("Safety Check")
            st.caption("Ensures no two processes enter CS at the same time")

            active_count = 0
            violation = False

            for entry in log:
                if "ENTER CS" in entry:
                    active_count += 1
                elif "EXIT CS" in entry:
                    active_count -= 1

                if active_count > 1:
                    violation = True

            if violation:
                st.error("Safety Violated")
            else:
                st.success("Safe Execution")

            # CURRENT HOLDER
            st.subheader("👤 Current CS Holder")
            st.caption("Process inside CS at the end of simulation")

            current = None
            for entry in log:
                if "ENTER CS" in entry:
                    current = entry.split(":")[1].strip()
                elif "EXIT CS" in entry:
                    current = None

            if current:
                st.success(current)
            else:
                st.info("None")

            # SUMMARY
            st.subheader("Summary")
            st.caption("Key statistics of the simulation")

            enter_count = len([l for l in log if "ENTER CS" in l])

            st.metric("Processes", n)
            st.metric("CS Entries", enter_count)
            st.metric("Messages per Request", f"3({n}-1) = {3*(n-1)}")

    # ================= EXPLANATION =================
    with tab2:
        st.subheader("How Lamport Algorithm Works")

        st.markdown("""
### Phases

**REQUEST**  
Process sends request with timestamp  

**WAIT**  
Waits for replies and queue order  

**RELEASE**  
Exits CS and informs others  

---

### Logical Clock Rule
C = max(local, received) + 1  

---

### Message Complexity
- REQUEST → (N-1)  
- REPLY → (N-1)  
- RELEASE → (N-1)  

➡ Total = **3(N-1)** messages
""")

        with st.expander("View Full Logs"):
            for entry in log:
                st.text(entry)