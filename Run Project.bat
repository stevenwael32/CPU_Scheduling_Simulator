@echo off
cd /d "%~dp0"
py -m streamlit run cpu_scheduling_simulator.py
pause