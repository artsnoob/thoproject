import pandas as pd
from typing import Dict, Tuple
from data.config import PHASE_ORDER, Adjustment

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
    ].copy()
    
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