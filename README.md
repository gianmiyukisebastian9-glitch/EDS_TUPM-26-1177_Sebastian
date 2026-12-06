# AUT-04: Relationship Between Steering Angle and Speed in Simulated Autonomous Driving Data

**Topic ID:** AUT-04 (Autonomous Systems and Robotics, Steering Angle versus Velocity)
**Course:** Computer Programming 1, Final Project

A Flask web application that continues Laboratory Activity 10. Users sign up, sign in, and view a
protected dashboard with statistics, three static graphs and two playable animations.

## Dataset
- **Name:** Self Driving Car, by Aslan Ahmedov
- **URL:** https://www.kaggle.com/datasets/aslanahmedov/self-driving-carbehavioural-cloning
- **Source repository:** https://github.com/asikpalysik/self-driving-car
- **Type:** simulated data recorded in the Udacity car simulator (not a real vehicle)
- **License:** Kaggle lists "Other (specified in description)". No specific terms were found, so the
  dataset is NOT included in this repository.
- **Variables used:** `steering` (0 = straight, negative = left, positive = right), `speed`
  (unit not stated by the dataset), and a timestamp taken from the image file names.
- **Unique filter:** keep only the drive between 20 s and 220 s after the start (removes start-up).
- **Comparison groups:** left turns (steering < 0) and right turns (steering > 0).

### Getting the data
1. Download the dataset from the Kaggle link above.
2. Extract it and copy `driving_log.csv` into the `data/` folder.
3. The file has no header row. The code names the columns itself.

The saved results, graphs and animations are already in `outputs/`, so the dashboard can be viewed
without the data file. The data file is only needed to run the analysis again.

## Kept from Activity 10
Flask, Jinja2 templates, Flask-WTF forms, Flask-SQLAlchemy with SQLite, Flask-Login, password
hashing, `app.py`, `models.py`, `forms.py`, `base.html`, and the protected-page pattern.

## New features
- Animated Sign In, Sign Up and Sign Out pages
- Password confirmation, duplicate-account check, readable error messages
- Sign Out through POST with a CSRF token
- Protected dashboard, with graphs and animations served only to signed-in users
- Analysis pipeline in `analysis/` (load, standardize, filter, clean, analyze, visualize, export)
- Run Analysis button
- About / Methodology page

## Setup (Windows)