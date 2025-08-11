# Project Hours Calculator

A local web application for calculating project hours across phases, products, and disciplines with CSV export functionality for Oracle integration.

## Features

- **Project Configuration**: Select project type, size, and starting phase
- **Interactive Editing**: Adjust hours with notes directly in the web interface
- **Real-time Calculations**: Automatic updates as you make changes
- **Hierarchical Display**: Organized by phases → products → disciplines
- **CSV Export**: Oracle-compatible format with project metadata
- **Session Persistence**: Adjustments are saved during your session

## Quick Start

### Prerequisites

- Python 3.8+
- Virtual environment (recommended)

### Installation

1. **Clone or download** the project files
2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

#### Local Access
1. **Activate virtual environment** (if not already active):
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Start the application**:
   ```bash
   streamlit run app.py
   ```

3. **Open in browser**: The app will be available at `http://localhost:8501`

#### Remote Access (Tailscale/Network)
1. **Activate virtual environment**:
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Start the application** (binds to all interfaces):
   ```bash
   streamlit run app.py --server.address 0.0.0.0
   ```
   
   Or use the configuration file (already created):
   ```bash
   streamlit run app.py
   ```

3. **Access via Tailscale**: Use your server's Tailscale IP address:
   ```
   http://[your-tailscale-ip]:8501
   ```
   
   Find your Tailscale IP with: `tailscale ip`

## Usage

### 1. Project Configuration
- Select **Project Type**: public_space or infrastructure
- Select **Project Size**: small, medium, or large
- Select **Starting Phase**: exploration, preparation, or execution
  - Only phases >= starting phase will be included in calculations

### 2. Hour Adjustments
- Use the interactive tables to modify base hours
- Add **Adjustment** values (positive or negative)
- Add **Notes** to explain adjustments
- **Product totals** and **Phase totals** update automatically

### 3. Export Results
- Click **"Export CSV"** button
- Download the CSV file with Oracle-compatible format
- File includes project metadata and timestamp

### 4. Reset
- Click **"Reset Adjustments"** to clear all manual adjustments

## Data Structure

### Phases & Products
- **Exploration**: feasibility-analysis, VO-design
- **Preparation**: design-DO, specifications  
- **Execution**: work-preparation, supervision, handover-documentation

### Disciplines
- **Civil**: Civil engineering work
- **Traffic**: Traffic engineering work

## Example Calculation

**Project**: Public Space • Small • Starting from Exploration

| Phase | Product | Discipline | Base | Adjustment | Final | Note |
|-------|---------|------------|------|------------|-------|------|
| Exploration | feasibility-analysis | civil | 6 | 0 | 6 | |
| Exploration | feasibility-analysis | traffic | 2 | 0 | 2 | |
| Exploration | VO-design | civil | 8 | 0 | 8 | |
| Exploration | VO-design | traffic | 3 | +2 | 5 | extra coordination |

**Result**: 21 hours for Exploration phase

## File Structure

```
thoproject/
├── app.py                    # Main Streamlit application
├── data/
│   ├── hour_rules.csv        # Base hour rules data
│   └── config.py            # Configuration constants
├── utils/
│   ├── calculator.py        # Core calculation logic
│   └── csv_exporter.py      # CSV export functionality
├── requirements.txt         # Python dependencies
├── test_calculator.py       # Basic functionality tests
└── README.md               # This documentation
```

## Testing

Run the basic functionality test:

```bash
source venv/bin/activate
python test_calculator.py
```

## CSV Export Format

The exported CSV includes these columns:
- `project_id`: Unique identifier (PRJ-YYYYMMDDHHMMSS)
- `project_type`: Selected project type
- `project_size`: Selected project size  
- `start_phase`: Selected starting phase
- `phase`: Phase name
- `product`: Product name
- `discipline`: Discipline name
- `base_hours`: Original base hours
- `adjustment`: Manual adjustment value
- `final_hours`: Calculated final hours
- `note`: Adjustment notes
- `created_at`: Export timestamp (ISO format)

## Troubleshooting

### Application won't start
- Ensure virtual environment is activated
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

### No data showing
- Verify `data/hour_rules.csv` exists and has content
- Check console for error messages

### Adjustments not persisting
- Adjustments are session-based and reset when you refresh the browser
- Use "Export CSV" to save your work permanently

## Development

To modify hour rules:
1. Edit `data/hour_rules.csv` 
2. Follow the existing format: `project_type,project_size,phase,product,discipline,base_hours`
3. Restart the application to load new data

To add new project types, sizes, or phases:
1. Update `data/config.py` constants
2. Add corresponding rows to `data/hour_rules.csv`
3. Restart the application