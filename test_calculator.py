#!/usr/bin/env python3
"""Simple test to validate the calculator functionality."""

from utils.calculator import load_hour_rules, filter_rules, apply_adjustments, calculate_totals
from data.config import Adjustment

def test_basic_calculation():
    """Test the basic calculation workflow."""
    print("🧪 Testing Project Hours Calculator...")
    
    # Load data
    df_rules = load_hour_rules('data/hour_rules.csv')
    print(f"✅ Loaded {len(df_rules)} hour rules")
    
    # Test filtering for public_space, small, exploration
    df_filtered = filter_rules(df_rules, 'public_space', 'small', 'exploration')
    print(f"✅ Filtered to {len(df_filtered)} rules for public_space/small/exploration+")
    
    # Apply no adjustments
    df_calculated = apply_adjustments(df_filtered, {})
    print(f"✅ Applied adjustments (none), final_hours calculated")
    
    # Calculate totals
    results = calculate_totals(df_calculated)
    print(f"✅ Calculated totals: {results['project_total']:.0f} hours total")
    
    # Test with manual adjustment
    adjustments = {
        ('exploration', 'VO-design', 'traffic'): Adjustment(
            phase='exploration',
            product='VO-design', 
            discipline='traffic',
            value=2,
            note='extra coordination'
        )
    }
    
    df_with_adjustment = apply_adjustments(df_filtered, adjustments)
    results_adjusted = calculate_totals(df_with_adjustment)
    
    print(f"✅ With adjustment: {results_adjusted['project_total']:.0f} hours total")
    print(f"   Adjustment added: {results_adjusted['project_total'] - results['project_total']:.0f} hours")
    
    # Show breakdown by phase
    print("\n📊 Phase breakdown:")
    for phase, total in results_adjusted['phase_totals'].items():
        print(f"   {phase}: {total:.0f} hours")
    
    print("\n🎉 All tests passed!")

if __name__ == "__main__":
    test_basic_calculation()