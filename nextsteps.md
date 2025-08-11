# Implementation Plan: Project Hours Calculator (Local Web App)

## 🎯 Project Overview
A single-page web application that runs locally in the browser for calculating project hours across phases, products, and disciplines with CSV export to Oracle.

## 🏗️ Tech Stack Options

### **Option 1: Python + Streamlit** (Recommended for simplicity)
- **Streamlit**: Create web apps with pure Python
- **Pandas**: Data manipulation and CSV handling
- **Python 3.8+**: Clean, readable code
- **No JavaScript needed**: Everything in Python
- **Built-in components**: Tables, forms, buttons
- **Auto-reload**: Changes reflect instantly

### **Option 2: React + TypeScript + Tailwind CSS**
- **React**: Component-based UI, widely supported
- **TypeScript**: Type safety, better development experience
- **Vite**: Lightning-fast development server
- **Tailwind CSS**: Rapid, consistent styling
- **No backend**: Everything runs client-side
- **No database**: Data stored in JSON/TypeScript files

---

# Python Implementation (Streamlit)

## 📁 Project Structure (Python)
```
thoproject/
├── app.py                  # Main Streamlit application
├── data/
│   ├── hour_rules.csv      # Hour rules data
│   └── config.py           # Configuration constants
├── utils/
│   ├── calculator.py       # Core calculation logic
│   └── csv_exporter.py     # CSV export functionality
├── requirements.txt        # Python dependencies
└── README.md              # Project documentation
```

## 🔧 Implementation Steps (Python)

### **Step 1: Project Setup (15 min)**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install streamlit pandas

# Create requirements.txt
echo "streamlit==1.28.0" > requirements.txt
echo "pandas==2.1.0" >> requirements.txt
```

### **Step 2: Data Structure Setup (45 min)**
```python
# data/config.py
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class HourRule:
    project_type: str
    project_size: str
    phase: str
    product: str
    discipline: str
    base_hours: float

@dataclass
class Adjustment:
    phase: str
    product: str
    discipline: str
    value: float
    note: str = ""

# Constants
PROJECT_TYPES = ['public_space', 'infrastructure']
PROJECT_SIZES = ['small', 'medium', 'large']
PHASES = ['exploration', 'preparation', 'execution']
PHASE_ORDER = {'exploration': 1, 'preparation': 2, 'execution': 3}

PRODUCTS_PER_PHASE = {
    'exploration': ['feasibility-analysis', 'VO-design'],
    'preparation': ['design-DO', 'specifications'],
    'execution': ['work-preparation', 'supervision', 'handover-documentation']
}

DISCIPLINES = ['civil', 'traffic']
```

### **Step 3: Hour Rules Data (30 min)**
```csv
# data/hour_rules.csv
project_type,project_size,phase,product,discipline,base_hours
public_space,small,exploration,feasibility-analysis,civil,6
public_space,small,exploration,feasibility-analysis,traffic,2
public_space,small,exploration,VO-design,civil,8
public_space,small,exploration,VO-design,traffic,3
public_space,small,preparation,design-DO,civil,12
public_space,small,preparation,design-DO,traffic,4
public_space,small,preparation,specifications,civil,10
public_space,small,preparation,specifications,traffic,2
public_space,small,execution,work-preparation,civil,8
public_space,small,execution,supervision,civil,20
public_space,small,execution,handover-documentation,civil,4
```

### **Step 4: Calculation Engine (1 hour)**
```python
# utils/calculator.py
import pandas as pd
from typing import Dict, List, Tuple
from data.config import PHASE_ORDER, HourRule, Adjustment

def load_hour_rules(filepath: str) -> pd.DataFrame:
    """Load hour rules from CSV file."""
    return pd.read_csv(filepath)

def filter_rules(df: pd.DataFrame, project_type: str, 
                 project_size: str, start_phase: str) -> pd.DataFrame:
    """Filter rules based on project config and phase order."""
    start_order = PHASE_ORDER[start_phase]
    
    filtered = df[
        (df['project_type'] == project_type) &
        (df['project_size'] == project_size)
    ]
    
    # Only include phases >= start_phase
    filtered['phase_order'] = filtered['phase'].map(PHASE_ORDER)
    filtered = filtered[filtered['phase_order'] >= start_order]
    
    return filtered.drop('phase_order', axis=1)

def apply_adjustments(df: pd.DataFrame, 
                     adjustments: Dict[Tuple[str, str, str], Adjustment]) -> pd.DataFrame:
    """Apply manual adjustments to base hours."""
    df = df.copy()
    df['adjustment'] = 0
    df['note'] = ''
    
    for (phase, product, discipline), adjustment in adjustments.items():
        mask = (
            (df['phase'] == phase) & 
            (df['product'] == product) & 
            (df['discipline'] == discipline)
        )
        df.loc[mask, 'adjustment'] = adjustment.value
        df.loc[mask, 'note'] = adjustment.note
    
    df['final_hours'] = df['base_hours'] + df['adjustment']
    return df

def calculate_totals(df: pd.DataFrame) -> Dict:
    """Calculate all totals and aggregations."""
    results = {
        'details': df,
        'product_totals': df.groupby(['phase', 'product'])['final_hours'].sum(),
        'discipline_totals': df.groupby(['phase', 'discipline'])['final_hours'].sum(),
        'phase_totals': df.groupby('phase')['final_hours'].sum(),
        'project_total': df['final_hours'].sum()
    }
    return results
```

### **Step 5: Main Application (2 hours)**
```python
# app.py
import streamlit as st
import pandas as pd
from datetime import datetime
from utils.calculator import load_hour_rules, filter_rules, apply_adjustments, calculate_totals
from utils.csv_exporter import export_to_csv
from data.config import PROJECT_TYPES, PROJECT_SIZES, PHASES, PRODUCTS_PER_PHASE

st.set_page_config(
    page_title="Project Hours Calculator",
    page_icon="⏱️",
    layout="wide"
)

def main():
    st.title("⏱️ Project Hours Calculator")
    
    # Initialize session state
    if 'adjustments' not in st.session_state:
        st.session_state.adjustments = {}
    
    # Project Configuration
    st.header("Project Configuration")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        project_type = st.selectbox("Project Type", PROJECT_TYPES)
    with col2:
        project_size = st.selectbox("Project Size", PROJECT_SIZES)
    with col3:
        start_phase = st.selectbox("Starting Phase", PHASES)
    
    # Load and filter data
    df_rules = load_hour_rules('data/hour_rules.csv')
    df_filtered = filter_rules(df_rules, project_type, project_size, start_phase)
    
    # Apply adjustments
    df_calculated = apply_adjustments(df_filtered, st.session_state.adjustments)
    results = calculate_totals(df_calculated)
    
    # Display phases in expandable sections
    st.header("Hour Calculation by Phase")
    
    for phase in df_calculated['phase'].unique():
        with st.expander(f"📂 Phase: {phase.title()}", expanded=True):
            phase_data = df_calculated[df_calculated['phase'] == phase]
            
            # Display products in this phase
            for product in phase_data['product'].unique():
                st.subheader(f"Product: {product}")
                product_data = phase_data[phase_data['product'] == product]
                
                # Create editable table
                edited_df = st.data_editor(
                    product_data[['discipline', 'base_hours', 'adjustment', 'final_hours', 'note']],
                    column_config={
                        "discipline": st.column_config.TextColumn("Discipline", disabled=True),
                        "base_hours": st.column_config.NumberColumn("Base Hours", disabled=True),
                        "adjustment": st.column_config.NumberColumn("Adjustment", min_value=-100, max_value=100),
                        "final_hours": st.column_config.NumberColumn("Final Hours", disabled=True),
                        "note": st.column_config.TextColumn("Note")
                    },
                    hide_index=True,
                    key=f"{phase}_{product}"
                )
                
                # Update adjustments in session state
                for idx, row in edited_df.iterrows():
                    if row['adjustment'] != 0:
                        key = (phase, product, row['discipline'])
                        st.session_state.adjustments[key] = Adjustment(
                            phase=phase,
                            product=product,
                            discipline=row['discipline'],
                            value=row['adjustment'],
                            note=row['note']
                        )
                
                # Product total
                product_total = product_data['final_hours'].sum()
                st.metric(f"Product Total", f"{product_total:.0f} hours")
            
            # Phase totals
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Discipline Totals (Phase)")
                for disc in phase_data['discipline'].unique():
                    disc_total = phase_data[phase_data['discipline'] == disc]['final_hours'].sum()
                    st.write(f"{disc}: **{disc_total:.0f} hours**")
            with col2:
                phase_total = phase_data['final_hours'].sum()
                st.metric("Phase Total", f"{phase_total:.0f} hours")
    
    # Project Summary
    st.header("Project Summary")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🎯 Project Total", f"{results['project_total']:.0f} hours")
    
    with col2:
        if st.button("📥 Export CSV", type="primary"):
            csv_data = export_to_csv(
                project_type, project_size, start_phase,
                df_calculated
            )
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"project_hours_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    with col3:
        if st.button("🔄 Reset Adjustments"):
            st.session_state.adjustments = {}
            st.rerun()

if __name__ == "__main__":
    main()
```

### **Step 6: CSV Export (30 min)**
```python
# utils/csv_exporter.py
import pandas as pd
from datetime import datetime
import io

def export_to_csv(project_type: str, project_size: str, 
                  start_phase: str, df: pd.DataFrame) -> str:
    """Export calculation results to CSV format for Oracle."""
    
    # Add project metadata
    project_id = f"PRJ-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    timestamp = datetime.now().isoformat()
    
    # Prepare export dataframe
    export_df = df.copy()
    export_df['project_id'] = project_id
    export_df['project_type'] = project_type
    export_df['project_size'] = project_size
    export_df['start_phase'] = start_phase
    export_df['created_at'] = timestamp
    
    # Reorder columns for Oracle import
    columns_order = [
        'project_id', 'project_type', 'project_size', 'start_phase',
        'phase', 'product', 'discipline', 'base_hours', 
        'adjustment', 'final_hours', 'note', 'created_at'
    ]
    
    export_df = export_df[columns_order]
    
    # Convert to CSV string
    output = io.StringIO()
    export_df.to_csv(output, index=False)
    return output.getvalue()
```

## 🚀 Running the Application

```bash
# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run Streamlit app
streamlit run app.py

# App opens automatically at http://localhost:8501
```

## 🎨 Python UI Features
- **Interactive tables** with inline editing
- **Expandable sections** for each phase
- **Real-time calculations** update automatically
- **Clean metrics display** for totals
- **One-click CSV export** with download button
- **Session persistence** for adjustments
- **Professional styling** out of the box

## ✅ Python Advantages
- **Simpler codebase** - ~200 lines vs ~1000 for React
- **Faster development** - 3-4 hours vs 6-8 hours
- **No build process** - Just run the Python script
- **Built-in components** - Tables, forms, buttons ready to use
- **Pandas integration** - Powerful data manipulation
- **Easy deployment** - Can be hosted on Streamlit Cloud for free

---

# React Implementation (Original)

## 📁 Project Structure (React)
├── src/
│   ├── components/
│   │   ├── ProjectConfig.tsx      # Project type/size/phase selection
│   │   ├── PhasePanel.tsx         # Accordion panel for each phase
│   │   ├── ProductTable.tsx       # Hours table per product
│   │   ├── AdjustmentInput.tsx    # Manual adjustment with notes
│   │   └── SummarySection.tsx     # Totals display
│   ├── data/
│   │   └── hourRules.ts           # All hour rules data
│   ├── utils/
│   │   ├── calculator.ts          # Core calculation logic
│   │   └── csvExporter.ts         # CSV generation & download
│   ├── types/
│   │   └── index.ts               # TypeScript interfaces
│   ├── App.tsx
│   └── main.tsx
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🔧 Implementation Steps

### **Step 1: Project Setup (30 min)**
```bash
npm create vite@latest . -- --template react-ts
npm install -D tailwindcss postcss autoprefixer @types/node
npm install lucide-react  # For icons
```

### **Step 2: Data Structure Setup (1 hour)**
Create TypeScript types and hour rules data:
```typescript
// types/index.ts
interface HourRule {
  projectType: string;
  projectSize: string;
  phase: string;
  product: string;
  discipline: string;
  baseHours: number;
}

interface ProjectConfig {
  type: 'public_space' | 'infrastructure';
  size: 'small' | 'medium' | 'large';
  startPhase: 'exploration' | 'preparation' | 'execution';
}

interface Adjustment {
  productId: string;
  disciplineId: string;
  value: number;
  note?: string;
}

interface CalculationResult {
  phases: PhaseResult[];
  totalHours: number;
}

interface PhaseResult {
  name: string;
  products: ProductResult[];
  disciplineTotals: Map<string, number>;
  totalHours: number;
}

interface ProductResult {
  name: string;
  disciplines: DisciplineResult[];
  totalHours: number;
}

interface DisciplineResult {
  name: string;
  baseHours: number;
  adjustment: number;
  finalHours: number;
  note?: string;
}
```

### **Step 3: Core Components (2-3 hours)**

**A. ProjectConfig Component**
- Dropdowns for project type, size, starting phase
- Updates global calculation state
- Clean, professional styling with Tailwind

**B. PhasePanel Component**
- Collapsible accordion for each phase
- Only shows phases ≥ starting phase
- Contains ProductTable components
- Smooth expand/collapse animations

**C. ProductTable Component**
- Displays: Product | Discipline | Base | Adjustment | Final | Note
- Inline editing for adjustments
- Product subtotals after each product group
- Phase discipline totals at bottom

**D. SummarySection Component**
- Project total hours
- Export CSV button
- Reset button
- Clear visual hierarchy

### **Step 4: Calculation Engine (1-2 hours)**
```typescript
// utils/calculator.ts
function calculateHours(
  config: ProjectConfig,
  rules: HourRule[],
  adjustments: Map<string, Adjustment>,
  additions?: Addition[]
): CalculationResult {
  // 1. Filter rules by type, size, and phases >= startPhase
  const phaseOrder = { exploration: 1, preparation: 2, execution: 3 };
  const startOrder = phaseOrder[config.startPhase];
  
  const relevantRules = rules.filter(rule => 
    rule.projectType === config.type &&
    rule.projectSize === config.size &&
    phaseOrder[rule.phase] >= startOrder
  );
  
  // 2. Group by phase and product
  // 3. Apply adjustments and additions
  // 4. Calculate totals per product/discipline/phase
  // 5. Return structured result
}
```

### **Step 5: CSV Export (1 hour)**
```typescript
// utils/csvExporter.ts
function exportToCSV(
  config: ProjectConfig,
  result: CalculationResult
): void {
  const rows = [];
  const headers = [
    'project_id',
    'project_type',
    'project_size',
    'start_phase',
    'phase',
    'product',
    'discipline',
    'base_hours',
    'adjustment_hours',
    'final_hours',
    'notes',
    'created_at'
  ];
  
  // Generate unique project ID
  const projectId = `PRJ-${Date.now()}`;
  const timestamp = new Date().toISOString();
  
  // Build rows from calculation result
  result.phases.forEach(phase => {
    phase.products.forEach(product => {
      product.disciplines.forEach(discipline => {
        rows.push([
          projectId,
          config.type,
          config.size,
          config.startPhase,
          phase.name,
          product.name,
          discipline.name,
          discipline.baseHours,
          discipline.adjustment,
          discipline.finalHours,
          discipline.note || '',
          timestamp
        ]);
      });
    });
  });
  
  // Convert to CSV string
  const csvContent = [
    headers.join(','),
    ...rows.map(row => row.join(','))
  ].join('\n');
  
  // Trigger download
  const blob = new Blob([csvContent], { type: 'text/csv' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `project-hours-${projectId}.csv`;
  link.click();
}
```

### **Step 6: UI Polish (1 hour)**
- Add Tailwind styling for professional look
- Implement smooth accordion animations
- Add hover states and focus indicators
- Ensure responsive layout
- Add loading states and error handling

## 🎨 UI Layout

```
┌─────────────────────────────────────────┐
│  Project Hours Calculator                │
├─────────────────────────────────────────┤
│  Type: [Public Space ▼]                 │
│  Size: [Small ▼]                        │
│  Starting Phase: [Exploration ▼]        │
├─────────────────────────────────────────┤
│  ▼ Phase: Exploration                   │
│  ┌─────────────────────────────────┐    │
│  │ Product    | Disc | Base | Adj  │    │
│  │ Feasibility| Civil|  6   | [0]  │    │
│  │            | Traff|  2   | [0]  │    │
│  │ Product Total: 8 hours          │    │
│  └─────────────────────────────────┘    │
│  Phase Total: 21 hours                  │
├─────────────────────────────────────────┤
│  ▶ Phase: Preparation                   │
├─────────────────────────────────────────┤
│  PROJECT TOTAL: 49 hours                │
│  [Export CSV] [Reset]                   │
└─────────────────────────────────────────┘
```

## 📊 Sample Hour Rules Data
```typescript
// data/hourRules.ts
export const hourRules: HourRule[] = [
  // Public Space - Small
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'exploration', product: 'feasibility-analysis', 
    discipline: 'civil', baseHours: 6 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'exploration', product: 'feasibility-analysis', 
    discipline: 'traffic', baseHours: 2 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'exploration', product: 'VO-design', 
    discipline: 'civil', baseHours: 8 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'exploration', product: 'VO-design', 
    discipline: 'traffic', baseHours: 3 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'preparation', product: 'design-DO', 
    discipline: 'civil', baseHours: 12 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'preparation', product: 'design-DO', 
    discipline: 'traffic', baseHours: 4 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'preparation', product: 'specifications', 
    discipline: 'civil', baseHours: 10 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'preparation', product: 'specifications', 
    discipline: 'traffic', baseHours: 2 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'execution', product: 'work-preparation', 
    discipline: 'civil', baseHours: 8 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'execution', product: 'supervision', 
    discipline: 'civil', baseHours: 20 },
  { projectType: 'public_space', projectSize: 'small', 
    phase: 'execution', product: 'handover-documentation', 
    discipline: 'civil', baseHours: 4 },
  
  // Add more combinations for medium, large, and infrastructure type
];

export const phaseOrder = {
  exploration: 1,
  preparation: 2,
  execution: 3
};

export const productsPerPhase = {
  exploration: ['feasibility-analysis', 'VO-design'],
  preparation: ['design-DO', 'specifications'],
  execution: ['work-preparation', 'supervision', 'handover-documentation']
};
```

## 🚀 Development Timeline
- **Day 1**: Setup + Data structures + Calculation engine
- **Day 2**: UI Components + State management
- **Day 3**: CSV export + Testing + Polish

## 📝 File Creation Order
1. `package.json` - Dependencies and scripts
2. `tsconfig.json` - TypeScript configuration
3. `vite.config.ts` - Vite build configuration
4. `tailwind.config.js` - Tailwind CSS configuration
5. `src/types/index.ts` - Type definitions
6. `src/data/hourRules.ts` - Hour rules data
7. `src/utils/calculator.ts` - Core calculation logic
8. `src/components/ProjectConfig.tsx` - Project configuration UI
9. `src/components/PhasePanel.tsx` - Phase accordion component
10. `src/components/ProductTable.tsx` - Product hours table
11. `src/components/SummarySection.tsx` - Totals and export
12. `src/App.tsx` - Main application component
13. `src/main.tsx` - Application entry point
14. `src/utils/csvExporter.ts` - CSV export functionality
15. `src/index.css` - Tailwind imports

## ✅ Key Features
- **No authentication required** - Simple local tool
- **Client-side only** - No server needed
- **CSV export** - Direct download for Oracle import
- **Real-time calculations** - Updates as you type
- **Professional UI** - Clean, business-ready interface
- **Type-safe** - TypeScript prevents errors
- **Fast development** - Vite for instant updates
- **Maintainable** - Well-structured component architecture

## 🧪 Testing Checklist
- [ ] Project configuration changes update calculations
- [ ] Phase filtering works correctly (≥ starting phase)
- [ ] Manual adjustments apply correctly
- [ ] Product totals calculate accurately
- [ ] Discipline totals sum correctly per phase
- [ ] Phase totals aggregate all products
- [ ] Project total sums all relevant phases
- [ ] CSV export contains all required columns
- [ ] CSV format imports correctly into Oracle
- [ ] Reset button clears all adjustments
- [ ] UI is responsive and accessible

## 🔄 Future Enhancements (Optional)
- Save/load project configurations
- Bulk import hour rules from CSV
- Print-friendly view
- Undo/redo functionality
- Project templates
- Multi-language support
- Dark mode
- Keyboard shortcuts

## 📚 Resources
- [React Documentation](https://react.dev)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [Vite Guide](https://vitejs.dev/guide/)
- [Lucide Icons](https://lucide.dev/icons/)

## 🎯 Success Criteria
1. Application runs locally without server
2. Calculations match manual calculations exactly
3. CSV exports in Oracle-compatible format
4. User can adjust hours with notes
5. Clear visual hierarchy and professional appearance
6. ~6-8 hours total development time

---

Ready to start implementation? The first step will be setting up the React + TypeScript + Vite project structure.