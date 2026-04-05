# Lamport Mutual Exclusion Simulation

## Overview
This project simulates Lamport’s Distributed Mutual Exclusion Algorithm using SimPy and Streamlit.

It shows how multiple processes coordinate access to a Critical Section without a central coordinator.

---

## How it Works
Each process follows three phases:
- REQUEST → send request with timestamp  
- WAIT → wait for replies and turn  
- RELEASE → exit Critical Section  

---

## Safety Property
Only one process can enter the Critical Section at a time.

This is shown in the timeline (no overlapping bars).

---

## Lamport Clock Rule
C = max(local, received) + 1

---

## Message Complexity
3(N - 1)

---

## Run the Project
pip install streamlit simpy pandas plotly
python -m streamlit run app.py


---

## Output
- Timeline showing process execution  
- Safety verification  
- Summary information  