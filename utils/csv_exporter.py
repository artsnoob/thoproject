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