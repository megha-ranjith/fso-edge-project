# FSO Edge Server Load Balancing Simulator

This project is a paper-inspired simulation prototype for:

**Edge Server Load Balancing using Steerable Free Space Optics for Partial Mesh Optical Access Networks**

## Features
- Partial-mesh FSO network simulation
- Weather-aware link capacity degradation
- Node degree / transceiver constraint (Tmax)
- Greedy-H routing
- Simplified DRESLB-inspired routing
- Server-capacity-aware allocation
- Throughput, fairness, transceivers used, hop count
- Interactive Streamlit GUI
- Network visualization using matplotlib + networkx

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Notes
This is not the exact research-paper implementation with MILP/OMNeT.
It is a student-friendly simulator that captures the core ideas:
dynamic routing, weather-sensitive links, degree constraints, and edge-server load balancing.