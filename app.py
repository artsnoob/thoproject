import streamlit as st
import pandas as pd
from datetime import datetime
from utils.calculator import load_hour_rules, filter_rules, apply_adjustments, calculate_totals
from utils.csv_exporter import export_to_csv
from data.config import PROJECT_TYPES, PROJECT_SIZES, PHASES, Adjustment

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
    if 'refresh_counter' not in st.session_state:
        st.session_state.refresh_counter = 0
    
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
    
    # Store all edited data for recalculating totals
    all_edited_data = []
    
    for phase in df_calculated['phase'].unique():
        with st.expander(f"📂 Phase: {phase.title()}", expanded=True):
            phase_data = df_calculated[df_calculated['phase'] == phase]
            phase_edited_data = []
            
            # Display products in this phase
            for product in phase_data['product'].unique():
                st.subheader(f"Product: {product}")
                product_data = phase_data[phase_data['product'] == product]
                
                # Prepare data for editing with recalculated final hours
                display_data = product_data.copy()
                # Always recalculate final_hours based on current values
                display_data['final_hours'] = display_data['base_hours'] + display_data['adjustment']
                
                # Create editable table with all columns
                edited_df = st.data_editor(
                    display_data[['discipline', 'base_hours', 'adjustment', 'final_hours', 'note']],
                    column_config={
                        "discipline": st.column_config.TextColumn("Discipline", disabled=True),
                        "base_hours": st.column_config.NumberColumn("Base Hours", disabled=True, format="%d"),
                        "adjustment": st.column_config.NumberColumn("Adjustment", min_value=-100, max_value=100, default=0, format="%d"),
                        "final_hours": st.column_config.NumberColumn("Final Hours", disabled=True, format="%d"),
                        "note": st.column_config.TextColumn("Note", default="")
                    },
                    hide_index=True,
                    key=f"{phase}_{product}",
                    use_container_width=True
                )
                
                # Update adjustments in session state
                adjustment_changed = False
                for _, row in edited_df.iterrows():
                    key = (phase, product, row['discipline'])
                    current_adj = row['adjustment']
                    
                    # Check if adjustment has changed
                    if key in st.session_state.adjustments:
                        if st.session_state.adjustments[key].value != current_adj:
                            adjustment_changed = True
                    elif current_adj != 0:
                        adjustment_changed = True
                    
                    if current_adj != 0 or row.get('note', ''):
                        st.session_state.adjustments[key] = Adjustment(
                            phase=phase,
                            product=product,
                            discipline=row['discipline'],
                            value=current_adj,
                            note=row.get('note', '')
                        )
                    elif key in st.session_state.adjustments and current_adj == 0:
                        # Remove adjustment if set back to 0
                        del st.session_state.adjustments[key]
                
                # Force refresh if adjustment changed
                if adjustment_changed:
                    st.session_state.refresh_counter += 1
                    st.rerun()
                
                # Recalculate final hours based on edited values
                edited_df['final_hours'] = edited_df['base_hours'] + edited_df['adjustment']
                
                # Add phase and product info for totals calculation
                edited_df['phase'] = phase
                edited_df['product'] = product
                phase_edited_data.append(edited_df)
                
                # Product total (recalculated)
                product_total = edited_df['final_hours'].sum()
                st.metric(f"Product Total", f"{product_total:.0f} hours")
            
            # Combine all edited data for this phase
            if phase_edited_data:
                phase_combined = pd.concat(phase_edited_data, ignore_index=True)
                all_edited_data.append(phase_combined)
                
                # Phase totals (recalculated)
                st.divider()
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Discipline Totals (Phase)")
                    for disc in phase_combined['discipline'].unique():
                        disc_total = phase_combined[phase_combined['discipline'] == disc]['final_hours'].sum()
                        st.write(f"{disc}: **{disc_total:.0f} hours**")
                with col2:
                    phase_total = phase_combined['final_hours'].sum()
                    st.metric("Phase Total", f"{phase_total:.0f} hours")
    
    # Project Summary
    st.header("Project Summary")
    col1, col2, col3 = st.columns(3)
    
    # Calculate project total from all edited data
    if all_edited_data:
        all_combined = pd.concat(all_edited_data, ignore_index=True)
        project_total = all_combined['final_hours'].sum()
    else:
        project_total = results['project_total']
    
    with col1:
        st.metric("🎯 Project Total", f"{project_total:.0f} hours")
    
    with col2:
        if st.button("📥 Export CSV", type="primary"):
            # Use recalculated data for export if available
            export_data = all_combined if all_edited_data else df_calculated
            csv_data = export_to_csv(
                project_type, project_size, start_phase,
                export_data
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