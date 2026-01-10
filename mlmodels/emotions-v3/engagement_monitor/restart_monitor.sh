#!/bin/bash

# Quick restart script for webcam monitor
# Kills existing process and starts fresh

echo "🔄 Restarting Engagement Monitor..."

# Find and kill existing webcam_monitor.py process
pkill -f "webcam_monitor.py"
sleep 1

# Activate environment and start
cd /Users/avinashdevray/drishtikosh/DrishtiKosh/mlmodels/emotions-v3/engagement_monitor
source venv_engagement/bin/activate
python apps/webcam_monitor.py

echo "✅ Monitor restarted with updated detection rules"
